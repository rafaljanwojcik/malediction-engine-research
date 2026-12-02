"""Learned policy, iteration 5: a small neural-net position value V (PyTorch), beside study5.py's trees.

    python scripts/policy/study5_nn.py --out DIR --batches B010 B011 B012 [--threads 2]

The same rule as study5.py: only what the deciding seat may see (study5.PublicView; its selftest guards the
forbidden fields), the same holdouts (the last 100 games of the first batch, the last 60 of each other) and the
same targets: `remain` (final mastery difference minus the current one) and `won`.

Inputs. Per unit on the table (a set, padded to MAX_UNITS with a mask): its side (own / enemy of the deciding
seat), its stats (acc, def, max hp, the two power numbers, range, speed), health and health fraction, worth,
exhausted, engaged, relic carrier, Seeker, the deciding unit, and where it stands: along and across the axis from
the own group's centre to the enemy's, its distance to the nearest open husk and to the nearest enemy unit; plus
its card as a learned 4-number embedding. The unit encoder (one layer, 16 wide) is pooled per side (mean and max);
the pooled 64 numbers join the global scalars the trees use (study5.v_feats, standardised, a missing one 0 and
flagged) in a two-output head (16 wide): remain and the won logit.

Training: Adam, weight decay, early stopping on a validation split BY GAME inside the training games (10%); the
holdouts are never seen. The learning curve trains on 250 / 500 / all training games.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import study5  # noqa: E402
import train as T  # noqa: E402

MAX_UNITS = 24
UNIT_DIM = 20
EMB = 4
HID = 16
EPOCHS = 60
PATIENCE = 5
BATCH = 512
LR = 3e-3
WD = 1e-4


def _pow(s) -> tuple[float, float]:
    try:
        a, b = str(s).split("/")
        return float(a), float(b)
    except (ValueError, AttributeError):
        return 0.0, 0.0


def unit_rows(view: study5.PublicView, worth: dict, active: str) -> tuple[np.ndarray, list[str]]:
    seat = view.seat
    us = [u for u in view.units()]
    own = [u for u in us if u["owner"] == seat]
    opp = [u for u in us if u["owner"] != seat]

    def centre(g):
        return (np.mean([u["x"] or 0 for u in g]), np.mean([u["z"] or 0 for u in g])) if g else (0.0, 0.0)

    oc, ec = centre(own), centre(opp)
    ax = np.array([ec[0] - oc[0], ec[1] - oc[1]])
    n = np.linalg.norm(ax)
    ax = ax / n if n > 1e-6 else np.array([1.0, 0.0])
    husks = [h for h in view.husks() if h["active"]]
    rows, cards = [], []
    for u in us[:MAX_UNITS]:
        st = u.get("stats") or {}
        pa, pb = _pow(st.get("pow"))
        mh = float(u["max_hp"] or st.get("hp") or 1)
        hp = float(u["hp"] or 0)
        x, z = float(u["x"] or 0), float(u["z"] or 0)
        rel = np.array([x - oc[0], z - oc[1]])
        foes = opp if u["owner"] == seat else own
        dh = min((math.hypot(x - h["x"], z - h["z"]) for h in husks), default=40.0)
        de = min((math.hypot(x - (f["x"] or 0), z - (f["z"] or 0)) for f in foes), default=40.0)
        rows.append(
            [
                1.0 if u["owner"] == seat else 0.0,
                float(st.get("acc") or 0),
                float(st.get("def") or 0),
                mh,
                pa,
                pb,
                float(st.get("rng") or 0),
                float(st.get("spd") or 0),
                hp,
                hp / mh,
                float(worth.get(u["id"], study5.COSTS.get(u["card"], 0.0))),
                1.0 if u["exhausted"] else 0.0,
                1.0 if u["engaged"] else 0.0,
                1.0 if any(a in study5.RELICS for a in (u["attachments"] or [])) else 0.0,
                1.0 if u["seeker"] else 0.0,
                1.0 if u["id"] == active else 0.0,
                float(rel @ ax),
                float(abs(rel[0] * ax[1] - rel[1] * ax[0])),
                dh,
                de,
            ]
        )
        cards.append(str(u["card"]))
    return np.array(rows, np.float32).reshape(-1, UNIT_DIM), cards


def load(batches: list[Path]):
    """Per decision: the tree table's row (study5.game_rows) and its unit set, in the same order."""
    tabs, units, cards = [], [], []
    for i, b in enumerate(batches):
        paths = build_table.find_games(b)
        nums = sorted(int(p.name.split("_")[1].split(".")[0]) for p in paths)
        hold = set(nums[-(100 if i == 0 else 60) :])
        for p in paths:
            rows = build_table.read_game(p)
            g = study5.game_rows(rows)
            if not g:
                continue
            uacts = [r for r in rows if r.get("kind") == "uact"]
            worth = {r["unit"]: float(r["worth"]) for r in uacts if r.get("worth") is not None}
            k = 0
            for d in (r for r in rows if r.get("kind") == "decision"):
                u, c = unit_rows(study5.PublicView(d.get("position") or {}, d["seat"]), worth, d.get("unit"))
                units.append(u)
                cards.append(c)
                k += 1
            f = pd.DataFrame(g)
            assert len(f) == k
            f["batch"] = b.name
            f["game_no"] = int(p.name.split("_")[1].split(".")[0])
            f["hold"] = f["game_no"].isin(hold)
            tabs.append(f)
    df = pd.concat(tabs, ignore_index=True)
    df["game_key"] = df["batch"] + "/" + df["game"]
    for c in [c for c in df.columns if c.startswith("d_role_")]:
        df[c] = df[c].fillna(0)
    for c in [c for c in df.columns if c.startswith(("d_", "v_"))]:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(np.float32)
    df["remain"] = df["final_diff"] - df["v_mastery_diff"]
    return df, units, cards


class Net(nn.Module):
    def __init__(self, n_cards: int, n_glob: int):
        super().__init__()
        self.emb = nn.Embedding(n_cards, EMB)
        self.enc = nn.Linear(UNIT_DIM + EMB, HID)
        self.head1 = nn.Linear(4 * HID + n_glob, HID)
        self.head2 = nn.Linear(HID, 2)

    def forward(self, u, c, mask, side, g):
        h = torch.relu(self.enc(torch.cat([u, self.emb(c)], -1)))  # B x U x H
        pooled = []
        for s in (1.0, 0.0):
            m = (mask * (side == s)).unsqueeze(-1)  # B x U x 1
            cnt = m.sum(1).clamp(min=1.0)
            pooled.append((h * m).sum(1) / cnt)
            pooled.append(torch.where(m > 0, h, torch.full_like(h, -1e4)).max(1).values.clamp(min=0.0))
        z = torch.relu(self.head1(torch.cat([*pooled, g], -1)))
        return self.head2(z)


def tensors(df, units, cards, vocab, gmean, gstd, gcols):
    n = len(df)
    U = np.zeros((n, MAX_UNITS, UNIT_DIM), np.float32)
    C = np.zeros((n, MAX_UNITS), np.int64)
    M = np.zeros((n, MAX_UNITS), np.float32)
    for i, (u, c) in enumerate(zip(units, cards, strict=True)):
        k = min(len(u), MAX_UNITS)
        U[i, :k] = u[:k]
        C[i, :k] = [vocab.get(x, 0) for x in c[:k]]
        M[i, :k] = 1.0
    g = df[gcols].to_numpy(np.float32)
    miss = np.isnan(g).astype(np.float32)
    g = np.nan_to_num((g - gmean) / gstd)
    G = np.concatenate([g, miss], 1)
    return U, C, M, G


class Scaler:
    def __init__(self, U, M):
        sel = M.reshape(-1) > 0
        flat = U.reshape(-1, UNIT_DIM)[sel]
        self.mean = flat.mean(0)
        self.std = flat.std(0) + 1e-6

    def __call__(self, U):
        return (U - self.mean) / self.std


def fit(df, units, cards, gcols, train_idx, seed=T.SEED):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    games = np.array(sorted(set(df.loc[train_idx, "game_key"])))
    rng.shuffle(games)
    val_games = set(games[: max(1, len(games) // 10)])
    vmask = df.loc[train_idx, "game_key"].isin(val_games).to_numpy()
    tr_i, va_i = np.asarray(train_idx)[~vmask], np.asarray(train_idx)[vmask]
    vocab = {}
    for i in tr_i:
        for c in cards[i]:
            vocab.setdefault(c, len(vocab) + 1)
    gm = np.nanmean(df.loc[tr_i, gcols].to_numpy(np.float32), 0)
    gs = np.nanstd(df.loc[tr_i, gcols].to_numpy(np.float32), 0) + 1e-6
    gm, gs = np.nan_to_num(gm), np.nan_to_num(gs, nan=1.0)

    def make(idx):
        sub = df.loc[idx]
        U, C, M, G = tensors(sub, [units[i] for i in idx], [cards[i] for i in idx], vocab, gm, gs, gcols)
        return U, C, M, G, sub["remain"].to_numpy(np.float32), sub["won"].to_numpy(np.float32)

    tr = make(tr_i)
    sc = Scaler(tr[0], tr[2])
    tr = (sc(tr[0]), *tr[1:])
    va = make(va_i)
    va = (sc(va[0]), *va[1:])
    rsd = float(np.nanstd(tr[4]))
    net = Net(len(vocab) + 1, tr[3].shape[1])
    opt = torch.optim.Adam(net.parameters(), lr=LR, weight_decay=WD)

    def loss_of(batch):
        U, C, M, G, yr, yw = (torch.from_numpy(np.ascontiguousarray(x)) for x in batch)
        out = net(U, C, M, torch.round(U[..., 0] * float(sc.std[0]) + float(sc.mean[0])), G)
        lr_ = ((out[:, 0] - yr / rsd) ** 2)[~torch.isnan(yr)].mean()
        ok = ~torch.isnan(yw)
        lw = nn.functional.binary_cross_entropy_with_logits(out[ok, 1], yw[ok])
        return lr_ + lw

    best, best_state, bad = math.inf, None, 0
    n = len(tr[0])
    epochs = 0
    for _ep in range(EPOCHS):
        epochs += 1
        net.train()
        perm = rng.permutation(n)
        for s in range(0, n, BATCH):
            b = perm[s : s + BATCH]
            opt.zero_grad()
            loss = loss_of(tuple(x[b] for x in tr))
            loss.backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            vl = float(loss_of(va))
        if vl < best - 1e-4:
            best, bad = vl, 0
            best_state = {k: v.clone() for k, v in net.state_dict().items()}
        else:
            bad += 1
            if bad >= PATIENCE:
                break
    net.load_state_dict(best_state)
    return {"net": net, "vocab": vocab, "gm": gm, "gs": gs, "scaler": sc, "rsd": rsd, "epochs": epochs, "val": best}


def predict(model, df, units, cards, gcols, idx):
    sub = df.loc[idx]
    U, C, M, G = tensors(
        sub, [units[i] for i in idx], [cards[i] for i in idx], model["vocab"], model["gm"], model["gs"], gcols
    )
    side = torch.from_numpy(U[..., 0].copy())
    U = model["scaler"](U)
    with torch.no_grad():
        out = model["net"](torch.from_numpy(U), torch.from_numpy(C), torch.from_numpy(M), side, torch.from_numpy(G))
    return out[:, 0].numpy() * model["rsd"], torch.sigmoid(out[:, 1]).numpy()


def judge(df, idx, rem, pw) -> dict:
    ho = df.loc[idx].assign(_p=rem + df.loc[idx, "v_mastery_diff"].to_numpy(float), _w=pw)
    ok = ho["final_diff"].notna()
    out = {
        "rmse_final": round(T.rmse(ho.loc[ok, "_p"].to_numpy(), ho.loc[ok, "final_diff"].to_numpy(float)), 3),
        "rmse_baseline": round(
            T.rmse(ho.loc[ok, "v_mastery_diff"].to_numpy(float), ho.loc[ok, "final_diff"].to_numpy(float)), 3
        ),
        "spearman_final": round(T.spearman(ho.loc[ok, "_p"].to_numpy(), ho.loc[ok, "final_diff"].to_numpy(float)), 4),
    }
    by = {}
    for rd, g in ho[ok].groupby(np.minimum(ho.loc[ok, "d_round"].fillna(0), 8)):
        by[int(rd)] = {
            "rmse": round(T.rmse(g["_p"].to_numpy(), g["final_diff"].to_numpy(float)), 3),
            "spearman": round(T.spearman(g["_p"].to_numpy(), g["final_diff"].to_numpy(float)), 4),
        }
    out["by_round"] = by
    hw = ho[ho["won"].notna()]
    w = hw["won"].to_numpy()
    out["won_brier"] = round(float(np.mean((hw["_w"].to_numpy() - w) ** 2)), 4)
    out["won_auc"] = round(study5._auc(w.astype(int), hw["_w"].to_numpy()), 4)
    cal = []
    for lo in np.arange(0, 1.0, 0.2):
        sel = (hw["_w"] >= lo) & (hw["_w"] < lo + 0.2)
        if sel.sum():
            cal.append(
                {
                    "bin": f"{lo:.1f}-{lo + 0.2:.1f}",
                    "n": int(sel.sum()),
                    "pred": round(float(hw.loc[sel, "_w"].mean()), 3),
                    "won": round(float(hw.loc[sel, "won"].mean()), 3),
                }
            )
    out["won_calibration"] = cal
    return out


def oof_label(df, units, cards, gcols, out: Path) -> int:
    """study5's label with the net's V: out of fold by game (5 folds over the training games; the holdout games
    by the net on all training games)."""
    vrem = np.full(len(df), np.nan)
    trm = ~df["hold"].to_numpy()
    parts = T.folds_by_game(df.loc[trm, "game_key"].to_numpy(), 5, T.SEED)
    for vg in parts:
        va = (df["game_key"].isin(vg).to_numpy()) & trm
        m = fit(df, units, cards, gcols, df.index[trm & ~va].to_numpy())
        vrem[va], _ = predict(m, df, units, cards, gcols, df.index[va].to_numpy())
        print("fold", int(va.sum()), flush=True)
    m = fit(df, units, cards, gcols, df.index[trm].to_numpy())
    vrem[~trm], _ = predict(m, df, units, cards, gcols, df.index[~trm].to_numpy())
    lab = study5.add_label(df, vrem)
    keep = [
        "decision_id",
        "game_key",
        "seat",
        "hold",
        "y",
        "y_mastery",
        "y3",
        "vrem",
        "after_id",
        "final_diff",
        "v_mastery_diff",
        "d_round",
    ]
    out.mkdir(parents=True, exist_ok=True)
    lab[keep].to_csv(out / "labels.csv", index=False)
    ok = lab["y"].notna()
    print(
        json.dumps(
            {
                "labelled": int(ok.sum()),
                "y_sd": round(float(lab.loc[ok, "y"].std()), 3),
                "vrem_sd": round(float(lab.loc[ok, "vrem"].std()), 3),
            }
        ),
        flush=True,
    )
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--batches", nargs="+", type=Path, required=True)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--oof-label", action="store_true", help="write labels_nn.csv: y built on the net's V, out of fold")
    args = ap.parse_args(argv)
    torch.set_num_threads(args.threads)
    t0 = time.time()
    df, units, cards = load(args.batches)
    gcols = study5.v_feats(df)
    if args.oof_label:
        return oof_label(df, units, cards, gcols, args.out)
    print(
        f"rows {len(df)}, units mean {np.mean([len(u) for u in units]):.1f} max {max(len(u) for u in units)}",
        flush=True,
    )
    hold_idx = df.index[df["hold"]].to_numpy()
    tr_games = df.loc[~df["hold"]].drop_duplicates("game_key")["game_key"].tolist()
    order = list(np.random.default_rng(T.SEED).permutation(tr_games))
    res = {"weights": None, "curve": {}}
    for n in (250, 500, len(order)):
        idx = df.index[df["game_key"].isin(set(order[:n]))].to_numpy()
        m = fit(df, units, cards, gcols, idx)
        rem, pw = predict(m, df, units, cards, gcols, hold_idx)
        res["curve"][n] = {"epochs": m["epochs"], "val_loss": round(m["val"], 4), **judge(df, hold_idx, rem, pw)}
        res["weights"] = int(sum(p.numel() for p in m["net"].parameters()))
        print(n, {k: v for k, v in res["curve"][n].items() if k != "by_round"}, flush=True)
        if n == len(order):
            args.out.mkdir(parents=True, exist_ok=True)
            torch.save(m["net"].state_dict(), args.out / "value_nn.pt")
            res["vocab"] = len(m["vocab"])
            res["global_inputs"] = len(gcols) * 2
    res["wall_s"] = round(time.time() - t0)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "value_nn.json").write_text(json.dumps(res, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
