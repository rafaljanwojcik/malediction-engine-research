"""Learned policy, task B: a streamed loader and the small net for V (before the decision) and V_after.

    python scripts/policy/study8.py --out DIR --batches B.. --target before|after [--sizes 500,780,ALL]
        [--pilots G..] [--threads 1]

Lean by construction (MEM_LIMIT resident, checked after every game and stage): per game the rows are built
(study6.base_features: the public position aggregates, the decision's features and, for an afterstate, the
candidate's recorded features and kind) and appended as float32 blocks (globals) and float16 blocks (the unit
sets, study5_nn.unit_rows, 24 x 20 per row) with int16 card ids; the blocks are joined once at the end. The
Seeker one-hots and the deck profiles (study6.extra_block) join at fit time. Training draws float32 minibatches
import os
from the float16 store. Candidate sets (Q, the separation test, the pilots) are built only at prediction time,
game by game, and never kept.

The net is study5_nn's shape (a 4-number card embedding, a 16-wide unit encoder pooled per side by mean and max,
a 16-wide head on the pool and the global inputs; two outputs: remain and the won logit), trained by Adam with
weight decay and early stopping on 10% of the training games, by game; the holdouts (the last 100 games of the
first batch, the last 60 of each other) are never seen.
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import study5  # noqa: E402
import study6  # noqa: E402
import train as T  # noqa: E402

MEM_LIMIT = 1.5e9
MAX_UNITS = 24
UNIT_DIM = 20
EMB, HID = 4, 16
EPOCHS, PATIENCE, BATCH, LR, WD = 40, 4, 512, 3e-3, 1e-4


def mem(stage: str) -> None:
    m = study6.rss()
    if m > MEM_LIMIT:
        print(f"STOP: resident memory {m / 1e9:.2f} GB above {MEM_LIMIT / 1e9:.1f} GB at {stage}", flush=True)
        sys.exit(3)


class Store:
    """Rows streamed in: globals (float32, a growing column registry), unit sets (float16), card ids (int16)."""

    def __init__(self, cols: list[str] | None = None):
        self.fixed = cols is not None
        self.cols = list(cols or [])
        self.index = {c: i for i, c in enumerate(self.cols)}
        self.g, self.u, self.c, self.n, self.meta = [], [], [], [], []
        self.vocab: dict[str, int] = {}

    def add(self, rows: list[dict], units: list[tuple], metas: list[dict]) -> None:
        if not rows:
            return
        if not self.fixed:
            for r in rows:
                for k in r:
                    if k not in self.index:
                        self.index[k] = len(self.cols)
                        self.cols.append(k)
        g = np.full((len(rows), len(self.cols)), np.nan, np.float32)
        for i, r in enumerate(rows):
            for k, v in r.items():
                j = self.index.get(k)
                if j is not None:
                    g[i, j] = np.nan if v is None else v
        u = np.zeros((len(rows), MAX_UNITS, UNIT_DIM), np.float16)
        c = np.zeros((len(rows), MAX_UNITS), np.int16)
        n = np.zeros(len(rows), np.int8)
        for i, (ur, cr) in enumerate(units):
            k = min(len(ur), MAX_UNITS)
            u[i, :k] = ur[:k]
            n[i] = k
            for j, name in enumerate(cr[:k]):
                c[i, j] = self.vocab.setdefault(name, len(self.vocab) + 1)
        self.g.append(g)
        self.u.append(u)
        self.c.append(c)
        self.n.append(n)
        self.meta.append(pd.DataFrame(metas))

    def done(self):
        w = len(self.cols)
        G = np.vstack([np.pad(b, ((0, 0), (0, w - b.shape[1])), constant_values=np.nan) for b in self.g])
        self.g = []
        U = np.concatenate(self.u)
        self.u = []
        C = np.concatenate(self.c)
        self.c = []
        N = np.concatenate(self.n)
        self.n = []
        meta = pd.concat(self.meta, ignore_index=True)
        self.meta = []
        for j, col in enumerate(self.cols):
            if col.startswith(("d_role_", "k_")):
                x = G[:, j]
                x[np.isnan(x)] = 0
        return G, U, C, N, meta


def game_rows(rows: list[dict], target: str, cands: bool):
    """One game: per decision the BEFORE or played AFTERSTATE row (or, with cands, one row per move / charge /
    end candidate), its unit set and its meta."""
    import study5_nn

    game = next((r for r in rows if r.get("kind") == "game"), {}) or {}
    zero = list(game.get("zero_default") or [])
    seekers = study6.seat_seekers(game)
    result = next((r for r in rows if r.get("kind") == "result"), None)
    final = {pk: float((v or {}).get("mastery") or 0) for pk, v in (result or {}).get("seats", {}).items()}
    winner = result.get("winner") if result and result.get("outcome") == "win" else None
    worth = {r["unit"]: float(r["worth"]) for r in rows if r.get("kind") == "uact" and r.get("worth") is not None}
    claims = [r for r in rows if r.get("kind") == "claim"]
    out_r, out_u, out_m = [], [], []
    for d in (r for r in rows if r.get("kind") == "decision"):
        seat, s, uid = d["seat"], d.get("menu_seq", d["seq"]), d.get("unit")
        cl = {
            "own": sum(1 for c in claims if c["seq"] < s and c.get("owner") == seat),
            "opp": sum(1 for c in claims if c["seq"] < s and c.get("owner") != seat),
        }
        pos = d.get("position") or {}
        dfe = d.get("dfeat") or {}
        diff_now = float(dfe.get("mastery_own") or 0) - float(dfe.get("mastery_opp") or 0)
        meta = {
            "decision_id": f"{d.get('run')}/{d.get('game')}/{d.get('n')}",
            "game": str(d.get("game")),
            "seat": seat,
            "own_seeker": seekers.get(seat),
            "opp_seeker": seekers.get(build_table.other(seat)),
            "remain": (final[seat] - final[build_table.other(seat)] - diff_now) if final else np.nan,
            "won": (1.0 if winner == seat else 0.0) if winner else np.nan,
            "diff_now": diff_now,
            "round": float(d.get("round") or 0),
            "chosen": d.get("chosen"),
            "explored": bool(d.get("explored")) and not d.get("post_refused"),
            "pilot": d.get("pilot"),
        }
        cs = d.get("candidates") or []
        todo = []
        if target == "before":
            todo.append((pos, {}, False, None))
        elif cands:
            for c in cs:
                if c.get("kind") in study6.MCE and not build_table.is_dead_cand(c):
                    p2 = study6.moved(pos, uid, c["x"], c["z"]) if c.get("kind") in study6.MOVEISH else pos
                    todo.append((p2, c, True, c))
        else:
            ch = next((c for c in cs if c.get("i") == d.get("chosen")), None)
            if ch is not None and not build_table.is_dead_cand(ch):
                p2 = pos
                if ch.get("kind") in study6.MOVEISH:
                    x, z = d.get("post_landed_x", ch.get("x")), d.get("post_landed_z", ch.get("z"))
                    if x is not None and z is not None:
                        p2 = study6.moved(pos, uid, x, z)
                todo.append((p2, ch, True, ch))
        for p2, c, after, cand in todo:
            out_r.append(study6.base_features(d, p2, c, worth, cl, zero, after))
            out_u.append(study5_nn.unit_rows(study5.PublicView(p2, seat), worth, uid))
            out_m.append(dict(meta, cand_i=cand.get("i") if cand else None, kind=cand.get("kind") if cand else None))
    return out_r, out_u, out_m


def load(batches: list[Path], target: str) -> tuple:
    st = Store()
    for i, b in enumerate(batches):
        hold = study6.holdout_nums(b, i == 0)
        for p in build_table.find_games(b):
            no = int(p.name.split("_")[1].split(".")[0])
            r, u, m = game_rows(build_table.read_game(p), target, False)
            for x in m:
                x.update(batch=b.name, game_no=no, hold=no in hold)
            st.add(r, u, m)
            mem(f"{b.name}/{no}")
        print("loaded", b.name, flush=True)
    G, U, C, N, meta = st.done()
    meta["game_key"] = meta["batch"] + "/" + meta["game"]
    gc.collect()
    mem("loaded")
    return st, G, U, C, N, meta


# ---------------------------------------------------------------------------
# The net.
# ---------------------------------------------------------------------------


def make_net(n_cards: int, n_glob: int):
    import torch
    from torch import nn

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.emb = nn.Embedding(n_cards, EMB)
            self.enc = nn.Linear(UNIT_DIM + EMB, HID)
            self.head1 = nn.Linear(4 * HID + n_glob, HID)
            self.head2 = nn.Linear(HID, 2)

        def forward(self, u, c, mask, side, g):
            h = torch.relu(self.enc(torch.cat([u, self.emb(c)], -1)))
            pooled = []
            for s in (1.0, 0.0):
                m = (mask * (side == s)).unsqueeze(-1)
                pooled.append((h * m).sum(1) / m.sum(1).clamp(min=1.0))
                pooled.append(torch.where(m > 0, h, torch.full_like(h, -1e4)).max(1).values.clamp(min=0.0))
            return self.head2(torch.relu(self.head1(torch.cat([*pooled, g], -1))))

    return Net()


class Model:
    """The fitted net with its scalers and card remap."""

    def __init__(self, net, gmean, gstd, umean, ustd, remap, rsd):
        self.net, self.gmean, self.gstd, self.umean, self.ustd, self.remap, self.rsd = (
            net,
            gmean,
            gstd,
            umean,
            ustd,
            remap,
            rsd,
        )

    def tensors(self, G, U, C, N):
        import torch

        g = G.astype(np.float32)
        miss = np.isnan(g).astype(np.float32)
        g = np.nan_to_num((g - self.gmean) / self.gstd)
        u = U.astype(np.float32)
        side = u[..., 0].copy()
        u = (u - self.umean) / self.ustd
        ci = C.astype(np.int64)
        # a card first seen after training (a holdout or pilot game) reads as unknown (0)
        c = np.where(ci < len(self.remap), self.remap[np.clip(ci, 0, len(self.remap) - 1)], 0)
        mask = (np.arange(MAX_UNITS)[None, :] < N[:, None]).astype(np.float32)
        return (
            torch.from_numpy(u),
            torch.from_numpy(c),
            torch.from_numpy(mask),
            torch.from_numpy(side),
            torch.from_numpy(np.concatenate([g, miss], 1)),
        )

    def predict(self, G, U, C, N, chunk: int = 4096):
        import torch

        rem, won = [], []
        self.net.eval()
        with torch.no_grad():
            for s in range(0, len(G), chunk):
                out = self.net(*self.tensors(G[s : s + chunk], U[s : s + chunk], C[s : s + chunk], N[s : s + chunk]))
                rem.append(out[:, 0].numpy() * self.rsd)
                won.append(torch.sigmoid(out[:, 1]).numpy())
        return np.concatenate(rem), np.concatenate(won)


def fit(G, U, C, N, meta, idx, n_vocab, seed=T.SEED) -> Model:
    import torch
    from torch import nn

    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    games = np.array(sorted(set(meta.loc[idx, "game_key"])))
    rng.shuffle(games)
    val_g = set(games[: max(1, len(games) // 10)])
    vm = meta.loc[idx, "game_key"].isin(val_g).to_numpy()
    tr_i, va_i = idx[~vm], idx[vm]
    gm = np.nan_to_num(np.nanmean(G[tr_i], 0))
    gs = np.nan_to_num(np.nanstd(G[tr_i], 0), nan=1.0) + 1e-6
    samp = tr_i[rng.choice(len(tr_i), size=min(20000, len(tr_i)), replace=False)]
    us = U[samp].astype(np.float32)
    mk = (np.arange(MAX_UNITS)[None, :] < N[samp][:, None]).reshape(-1)
    flat = us.reshape(-1, UNIT_DIM)[mk]
    um, ustd = flat.mean(0), flat.std(0) + 1e-6
    seen = np.unique(C[tr_i])
    remap = np.zeros(n_vocab + 1, np.int64)
    for k, v in enumerate(sorted(int(x) for x in seen if x > 0)):
        remap[v] = k + 1
    yr = meta["remain"].to_numpy(np.float32)
    yw = meta["won"].to_numpy(np.float32)
    rsd = float(np.nanstd(yr[tr_i]))
    net = make_net(int(remap.max()) + 1, 2 * G.shape[1])
    model = Model(net, gm, gs, um, ustd, remap, rsd)
    opt = torch.optim.Adam(net.parameters(), lr=LR, weight_decay=WD)

    def loss(ix):
        out = net(*model.tensors(G[ix], U[ix], C[ix], N[ix]))
        r = torch.from_numpy(yr[ix] / rsd)
        w = torch.from_numpy(yw[ix])
        okr, okw = ~torch.isnan(r), ~torch.isnan(w)
        return ((out[okr, 0] - r[okr]) ** 2).mean() + nn.functional.binary_cross_entropy_with_logits(
            out[okw, 1], w[okw]
        )

    best, best_state, bad, epochs = math.inf, None, 0, 0
    for _ep in range(EPOCHS):
        epochs += 1
        net.train()
        perm = rng.permutation(tr_i)
        for s in range(0, len(perm), BATCH):
            opt.zero_grad()
            loss(perm[s : s + BATCH]).backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            vl = float(np.mean([float(loss(va_i[s : s + 8192])) for s in range(0, len(va_i), 8192)]))
        mem(f"epoch {epochs}")
        if vl < best - 1e-4:
            best, bad = vl, 0
            best_state = {k: v.clone() for k, v in net.state_dict().items()}
        else:
            bad += 1
            if bad >= PATIENCE:
                break
    net.load_state_dict(best_state)
    model.epochs, model.val = epochs, best
    return model


# ---------------------------------------------------------------------------
# Judges.
# ---------------------------------------------------------------------------


def value_report(meta, rem, pw, hold) -> dict:
    h = meta[hold].assign(_p=rem + meta.loc[hold, "diff_now"].to_numpy(), _w=pw)
    ok = h["remain"].notna()
    fin = h["remain"] + h["diff_now"]
    out = {
        "rmse_final": round(T.rmse(h.loc[ok, "_p"].to_numpy(), fin[ok].to_numpy()), 3),
        "rmse_baseline": round(T.rmse(h.loc[ok, "diff_now"].to_numpy(), fin[ok].to_numpy()), 3),
        "rmse_remain": round(T.rmse(rem[ok.to_numpy()], h.loc[ok, "remain"].to_numpy()), 3),
        "spearman_final": round(T.spearman(h.loc[ok, "_p"].to_numpy(), fin[ok].to_numpy()), 4),
    }
    by = {}
    for rd, g in h[ok].groupby(np.minimum(h.loc[ok, "round"], 8)):
        f = g["remain"] + g["diff_now"]
        by[int(rd)] = {
            "rmse": round(T.rmse(g["_p"].to_numpy(), f.to_numpy()), 3),
            "baseline": round(T.rmse(g["diff_now"].to_numpy(), f.to_numpy()), 3),
            "spearman": round(T.spearman(g["_p"].to_numpy(), f.to_numpy()), 4),
        }
    out["by_round"] = by
    hw = h[h["won"].notna()]
    w = hw["won"].to_numpy()
    out["won_auc"] = round(study5._auc(w.astype(int), hw["_w"].to_numpy()), 4)
    out["won_brier"] = round(float(np.mean((hw["_w"].to_numpy() - w) ** 2)), 4)
    return out


def design(G, cols, meta):
    blocks, names = [G], list(cols)
    for e in ("ids", "profiles"):
        b, c = study6.extra_block(meta, e)
        blocks.append(b)
        names += c
    return np.concatenate(blocks, 1), names


def candidates_q(model, st, names, paths_hold: list[Path], pilot: bool = False):
    """Q for every move / charge / end candidate of the given games, built game by game."""
    metas, qs = [], []
    for p in paths_hold:
        r, u, m = game_rows(build_table.read_game(p), "after", True)
        if not r:
            continue
        s2 = Store(st.cols)
        s2.vocab = st.vocab
        s2.add(r, u, m)
        G, U, C, N, meta = s2.done()
        X, _ = design(G, st.cols, meta)
        q, _ = model.predict(X, U, C, N)
        meta["batch"] = p.parent.parent.name if not pilot else p.parent.parent.name
        metas.append(meta)
        qs.append(q)
        mem(f"cands {p.name}")
    meta = pd.concat(metas, ignore_index=True)
    meta["game_key"] = meta["batch"] + "/" + meta["game"]
    return meta, np.concatenate(qs)


def pilot_test(model, st, names, pilots: list[Path]) -> dict:
    out = {"games": {}}
    for d in pilots:
        path = build_table.find_games(d)[0]
        meta, q = candidates_q(model, st, names, [path], pilot=True)
        meta = meta.assign(q=q)
        rows = {
            f"{r.get('run')}/{r.get('game')}/{r.get('n')}": r
            for r in build_table.read_game(path)
            if r.get("kind") == "decision"
        }
        dif = []
        for did, g in meta[meta["pilot"].notna()].groupby("decision_id"):
            raw = rows.get(did)
            cands = [c for c in raw.get("candidates") or [] if not build_table.is_dead_cand(c)]
            ranked = sorted(
                (c for c in cands if c.get("bot_rank") is not None and c.get("source") != "pilot"),
                key=lambda c: (c["bot_rank"], c["i"]),
            )
            if not ranked or ranked[0].get("kind") not in study6.MCE:
                continue
            qb = g.loc[g["cand_i"] == ranked[0]["i"], "q"]
            qp = g.loc[g["cand_i"] == raw.get("chosen"), "q"]
            if len(qb) and len(qp):
                dif.append(float(qp.iloc[0] - qb.iloc[0]))
        out["games"][d.name] = {
            "won": study6.PILOT_WON.get(d.name, d.name == "g20"),
            "decisions": len(dif),
            "mean_q_pilot_minus_bot": round(float(np.mean(dif)), 4) if dif else None,
        }
    t = pd.DataFrame(out["games"]).T
    t = t[t["mean_q_pilot_minus_bot"].notna()]
    v = t["mean_q_pilot_minus_bot"].astype(float)
    for name, sel in (("winners", t["won"] == True), ("losers", t["won"] == False)):  # noqa: E712
        out[name] = {"games": int(sel.sum()), "mean": round(float(v[sel].mean()), 4)}
    out["games_pilot_above_bot"] = int((v > 0).sum())
    return out


def main(argv=None) -> int:
    import torch

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--batches", nargs="+", type=Path, required=True)
    ap.add_argument("--target", required=True, choices=("before", "after"))
    ap.add_argument("--sizes", default="ALL")
    ap.add_argument("--pilots", nargs="*", type=Path, default=[])
    ap.add_argument("--threads", type=int, default=1)
    args = ap.parse_args(argv)
    torch.set_num_threads(args.threads)
    args.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    st, G, U, C, N, meta = load(args.batches, args.target)
    X, names = design(G, st.cols, meta)
    del G
    gc.collect()
    mem("design")
    print(f"rows {len(X)}, globals {X.shape[1]}, units {U.nbytes / 1e6:.0f} MB, vocab {len(st.vocab)}", flush=True)
    hold = meta["hold"].to_numpy()
    tr_games = meta.loc[~hold].drop_duplicates("game_key")["game_key"].tolist()
    order = list(np.random.default_rng(T.SEED).permutation(tr_games))
    res = {"target": args.target, "rows": int(len(X)), "globals": int(X.shape[1]), "curve": {}}
    sizes = [len(order) if s == "ALL" else int(s) for s in args.sizes.split(",")]
    hidx = np.where(hold)[0]
    for n in sizes:
        idx = np.where(meta["game_key"].isin(set(order[:n])).to_numpy())[0]
        model = fit(X, U, C, N, meta, idx, len(st.vocab))
        rem, pw = model.predict(X[hidx], U[hidx], C[hidx], N[hidx])
        rep = value_report(meta, rem, pw, hold)
        rep.update(train_games=n, epochs=model.epochs, weights=int(sum(p.numel() for p in model.net.parameters())))
        res["curve"][n] = rep
        print(n, {k: v for k, v in rep.items() if k != "by_round"}, flush=True)
        mem(f"fit {n}")
        if args.target == "after":
            paths = []
            for i, b in enumerate(args.batches):
                hn = study6.holdout_nums(b, i == 0)
                paths += [p for p in build_table.find_games(b) if int(p.name.split("_")[1].split(".")[0]) in hn]
            cm, q = candidates_q(model, st, names, paths)
            res["curve"][n]["separation"] = study6.separation(cm, q)
            print("separation", n, res["curve"][n]["separation"]["explored"], flush=True)
            if args.pilots and n == sizes[-1]:
                res["pilots"] = pilot_test(model, st, names, args.pilots)
            del cm, q
            gc.collect()
        torch.save(model.net.state_dict(), args.out / f"v_{args.target}_{n}.pt")
    res["wall_s"] = round(time.time() - t0)
    res["peak_gb"] = round(study6.rss() / 1e9, 2)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"net_{args.target}.json").write_text(json.dumps(res, indent=2, default=str))
    print("wall", res["wall_s"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
