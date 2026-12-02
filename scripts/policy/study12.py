"""Learned policy, study 12: an automatic INTENT labeler for recorded activations, run on agent and bot games.

    python scripts/policy/study12.py [--bot-games 300] [--out scripts/cache/policy/study12] [--steps label,logo]

Why: the mechanical kind of an answer (move / attack / charge / spell / skill / end) copied from the agent
pilots did not transfer into good play. The response variable should be what the unit was trying to do.

UNIT OF LABELLING: the ACTIVATION (owner's ruling): one unit's activation = the ordered answers of its menus,
import os
from its `uact` row to the next `uact` (any unit) or round end. Each recorded menu of the activation carries
the activation's label (for learning, menu rows inherit it). Why the activation: a menu's meaning is defined
by what follows (move then shoot = kite; cast Valorous Command then charge = boosted charge), and the second
menu of a 2-AP activation is usually the payoff of the first.

SAME LABELER ON BOTH POPULATIONS: only what the recorder writes for every seat is read -- the decision rows
(in-scope menus: at least one move / charge / shift candidate), their candidates' f_* (the `end` candidate =
the stay spot), dfeat, `position`, `post_delivered` (the answer's label, with its target for attack / charge
/ skill), `post_landed_*`, and the trail rows `uact`, `dmg` (with `by`), `defeat` (with `killer`). Agent
games add two things the bot record lacks, used ONLY where marked:
  * post_delivered "me" (a pilot's raw send, not in the bot's list): its kind / card / target is filled from
    the console log (games/<g>/decisions.jsonl). The bot never answers "me", so this only fills a hole.
  * variant `console` (agents only, reported separately): the activation's actions taken from the console log
    (every action_choose_action answer, also the 0-AP menus the recorder skips), features still from the
    recorder menus. Shows what the in-scope recording loses (mostly 0-AP spells and attacks).
pilot_all menus (recorded for the pilot seat from g23 on only) are NOT used by the main labeler.
FORMAT 3 (recorder.lua R.FORMAT = 3): the record writes every answer a seat gives (rows of kind `answer`, the
activation's id in `act`, the uact row's `act`), each action menu's plays (every spell in the seat's own hand,
the unit's skills, the verbs; the played one marked), spell / skill rows with their targets, and attack rows
with misses. For such a record the activation's actions are its action-menu ANSWER rows (bot and pilot alike,
0-AP menus included; a pilot's raw send names its card / target itself), spell and skill targets come from
the trail, and an attack that missed still counts as attacked. Features still come from the in-scope menus.
`--trail-check DIR` compares a recorded harness batch's spell and attack counts with the game's own counters.
Study 13 additions: a format-3 answer that a later answer row re-asks (`reask` = its i: refused or re-sent) is
not an action; a console cast whose spell-target prompt was answered "cancel" is not an action.

INTENTS -- single label by PRIORITY (first rule that fires, in this order); every rule's flag is also kept
(`flags`, multi-label) so overlaps can be counted. Single label because the downstream model is one softmax
over plans and because the facets nest (a boosted charge at the weakest target is first a spell decision).
Notation: S = the stay candidate's features at the activation's first recorded menu (unit where it started),
F = the chosen candidate's features at the activation's LAST moving menu (where it ended up); "moved" = some
move / charge / shift answer with displacement >= 0.5"; "attacked" = an attack / charge / attack skill answer,
or a dmg row `by` the unit in the window; card classes come from data/card_effect_tags.json tags:
  offense  damage_direct, damage_area           control  hex_debuff, control_enemy, reposition_enemy
  speed    free_move, reposition_own, mobility_trait
  boost    attack_buff, free_action            support  heal, defence_buff, counter
  resource card_advantage, echo_advantage, summon, objective (and every card without tags)
skills by bot.lua's skill kinds: attack (Smite, Wild Strike, Onslaught, Sweep, Bombardment, Overwhelm, Focused
Blast, Feign Opening, Fervor, Spirit Master), Heal = support, Battle Cry = boost (an ally gets an action),
Pray / Curse / Spell Focus / Soul Tithe / Necromancy / Reforge = resource; unknown skill: enemy target = attack,
own target = support, none = resource. runefold X = X's class; relic actions = resource unless named card.

 #  intent             origin  rule (activation)
 1  boosted_attack     owner   a boost card / skill (attack_buff, free_action: Valorous Command, Adrenaline Rush,
                               Battle Cry ...) used, then an attack / charge by this unit, or enemy damage by
                               any own unit after the cast inside the activation window (the granted attack)
 2  boosted_move       owner   a speed card / skill used (free_move, reposition_own: Liastrum Stride, Teleport):
                               the cast IS a move of the caster or an ally, so the cast alone fires it
 3  offensive_spell    owner   an offense card cast (folded in: control cards -- hex / control / push-pull enemy)
 4  kite               owner   ranged unit (RNG >= 4) moved and made a ranged attack (target farther than melee
                               reach + 2.5" centre), ending with no enemy in contact and F.enemy_nearest_rim >= 2
 5  attack_weakest     owner   attacked; target is the lowest current health of the enemies it could attack
                               (>= 2 of them), or its health <= 50 %, or it was killed by this unit
 6  attack_valuable    owner   attacked; target is the enemy Seeker or a relic carrier, or the highest cost of
                               >= 2 attackable enemies with different costs (both 5 and 6: Seeker / carrier ->
                               valuable, else weakest)
 7  attack_plain       mine    attacked, neither 5 nor 6 (one target only, nothing to choose)
 8  support_ally       mine    heal / defence buff (card or skill), an ally-targeted skill, or a boost with no
                               attack after it
 9  resource_play      mine    card / echo advantage, summon, utility skill (Pray, Necromancy, ...), relic verb
10  claim_husk         owner   ends in claim range of an active husk (F.husk_in_claim) having moved into it, or
                               moved >= 2" closer and F.husk_rim <= 3", or stayed in claim range (holding it)
11  guard_ally         owner   moved >= 2" closer to an own Seeker / carrier under threat (d_king_threat_now > 0,
                               F.king_rim <= 3) or to a wounded ally (<= 50 % health) with an enemy within 8",
                               ending within 4.5" centre of it (owner's "defend a weak ally" + "save the relic
                               carrier" + my "protect the Seeker", one intent)
12  take_cover         owner   moved onto obscuring terrain (F.terrain_obscuring = 1, S = 0)
13  retreat            mine    moved, F.enemy_nearest_rim - S.enemy_nearest_rim >= 1.5 and (fewer threats now, or
                               left an engagement, or the gain is >= 3")
14  regroup            owner   moved, own_nearest_rim fell >= 2" and F.own_within3 >= 1
15  advance            mine    moved, enemy_nearest_rim fell >= 2"
16  hold               mine    no move, no attack, no card / skill (sub-tag: an attack was available at S)
    other                      moved but none of the above (a sideways step), or an unclassifiable answer
Owner's "set up a combo with a spell card / legacy effect" is covered by 1 to 3 (and 8, 9 for the rest).
Activations with any explored menu (bot batches at --explore 0.2) are left out of the bot frequencies.

Extra flags (not intents): boost_unused = an attack / charge with no boost used while the seat's hand held an
affordable boost CHANNEL card (cost <= echo; conditions and targets unchecked); speed_unused, the same for a
move with a speed channel card. Own hand by name and echo are public to the deciding seat; nothing about the
opponent's hand or deck order is read.

LEARNABILITY: study10's leave-one-game-out over the 27 agent games: rows = in-scope pilot menus, y = the
activation's intent, X = d_* + per-kind (count, max of every f_*) + the menu's place in the activation;
multiclass LightGBM (one thread); majority baseline = training prior. Also: a model trained on the bot sample
only, and the bot model continued on the agent training games (pretrain + fine-tune).

Outputs (--out): intents.md (rules table), frequencies.csv / .md, examples.md (5 random per intent from agent
games with the numbers the rules used), reasoning_check.md (pilot text vs label), activations_agents.csv,
learnability.json, results.json.
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
ROOT = HERE.parents[1]
AGENT = HERE.parent / "cache" / "agent_games_full"
GAMES = AGENT / "games"
POLICY = HERE.parent / "cache" / "policy"
OUT = POLICY / "study12"
BATCHES = ("010", "011", "012", "020", "022", "023", "024", "025", "026", "027")
KINDS = ("move", "charge", "shift", "end", "attack", "skill", "spell", "other")
MOVEISH = ("move", "charge", "shift")

INTENTS = (
    "boosted_attack",
    "boosted_move",
    "offensive_spell",
    "kite",
    "attack_weakest",
    "attack_valuable",
    "attack_plain",
    "support_ally",
    "resource_play",
    "claim_husk",
    "guard_ally",
    "take_cover",
    "retreat",
    "regroup",
    "advance",
    "hold",
    "other",
)
ORIGIN = {
    "boosted_attack": "owner",
    "boosted_move": "owner",
    "offensive_spell": "owner",
    "kite": "owner",
    "attack_weakest": "owner",
    "attack_valuable": "owner",
    "attack_plain": "mine",
    "support_ally": "mine",
    "resource_play": "mine",
    "claim_husk": "owner",
    "guard_ally": "owner",
    "take_cover": "owner",
    "retreat": "mine",
    "regroup": "owner",
    "advance": "mine",
    "hold": "mine",
    "other": "-",
}
TAG_CLASS = (
    ("offense", ("damage_direct", "damage_area")),
    ("control", ("hex_debuff", "control_enemy", "reposition_enemy")),
    ("boost", ("attack_buff", "free_action")),
    ("speed", ("free_move", "reposition_own", "mobility_trait")),
    ("support", ("heal", "defence_buff", "counter")),
    ("resource", ("card_advantage", "echo_advantage", "summon", "objective")),
)
ATTACK_SKILLS = {
    "Smite",
    "Wild Strike",
    "Onslaught",
    "Sweep",
    "Bombardment",
    "Overwhelm",
    "Focused Blast",
    "Feign Opening",
    "Fervor",
    "Spirit Master",
}
SKILL_CLASS = {
    "Heal": "support",
    "Battle Cry": "boost",
    "Teleport": "speed",
    "Swap Spellbound": "speed",
    "Overrun": "speed",
}
RESOURCE_SKILLS = (
    "Pray",
    "Curse",
    "Spell Focus",
    "Soul Tithe",
    "Necromancy",
    "Reforge",
    "Call Spellbound",
    "Spell Recall",
)
BASE = 2.5  # centre-to-centre allowance over a rim reach (two bases), inches
MOVED = 0.5

CARDS = json.loads((ROOT / "data" / "card_effect_tags.json").read_text(encoding="utf-8"))["cards"]
RELICS = {v for k, v in json.loads((ROOT / "data" / "relic_card_id_to_name.json").read_text(encoding="utf-8")).items()}
UNKNOWN_SKILLS: Counter = Counter()


def card_classes(name: str | None) -> set[str]:
    c = CARDS.get(name or "")
    if not c:
        return {"resource"}
    out = {cls for cls, tags in TAG_CLASS if any(t in c["tags"] for t in tags)}
    return out or {"resource"}


def skill_class(name: str, target_owner: str | None, seat: str) -> str:
    if name in ATTACK_SKILLS:
        return "attack"
    if name in SKILL_CLASS:
        return SKILL_CLASS[name]
    if name.startswith(RESOURCE_SKILLS):
        return "resource"
    UNKNOWN_SKILLS[name] += 1
    if target_owner is None:
        return "resource"
    return "support" if target_owner == seat else "attack"


# ---------------------------------------------------------------------------
# Reading.
# ---------------------------------------------------------------------------


def read_rows(path: Path) -> list[dict]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        rows = [json.loads(x) for x in f if x.strip()]
    rows.sort(key=lambda r: r.get("seq", 0))
    return rows


def parse_label(lab: str | None) -> dict:
    """post_delivered / candidate label -> {act, target, card, skill}."""
    lab = lab or ""
    if lab.startswith("explore "):
        lab = lab[len("explore ") :]
    m = re.match(r"^(attack|charge) (deployed_\S.*)$", lab)
    if m:
        return {"act": m.group(1), "target": m.group(2)}
    if lab.startswith("skill "):
        rest = lab[6:]
        name, _, tgt = rest.partition(" deployed_")
        return {"act": "skill", "skill": name.strip(), "target": ("deployed_" + tgt) if tgt else None}
    if lab.startswith("cast "):
        return {"act": "spell", "card": lab[5:].strip()}
    if lab.startswith("runefold "):
        return {"act": "card_other", "card": lab[9:].strip()}
    if lab.startswith("relic "):
        parts = lab.split(" ", 2)
        return {"act": "card_other", "card": parts[2] if len(parts) > 2 else None}
    if lab.startswith("end"):
        return {"act": "end"}
    if lab in ("move", "shift", "charge", "attack"):
        return {"act": lab}
    return {"act": "other", "raw": lab}


def zfill(f: dict | None, zero: set[str]) -> dict:
    out = {k: 0.0 for k in zero}
    out.update(f or {})
    return out


def console_actions(gdir: Path) -> tuple[list[dict], list[dict]]:
    """Agent console log -> (choose_action rows with parsed action, all rows)."""
    p = gdir / "decisions.jsonl"
    if not p.exists():
        return [], []
    rows = [json.loads(x) for x in p.open(encoding="utf-8") if x.strip()]
    out = []
    for i, r in enumerate(rows):
        dec = r.get("decision") or {}
        if dec.get("type") != "action_choose_action":
            continue
        ctx = dec.get("context") or {}
        v = (r.get("answer") or {}).get("value")
        a = {"unit": ctx.get("unit_id"), "ap": ctx.get("ap"), "round": (r.get("position") or {}).get("round")}
        a["row"] = i
        if isinstance(v, str):
            a["act"] = "end" if v == "end" else "other"
        elif isinstance(v, dict):
            act = v.get("action")
            a["act"] = {"relic": "card_other"}.get(act, act)
            a["target"] = v.get("target_id")
            a["card"] = v.get("card_name")
            a["skill"] = v.get("skill_name")
            d = v.get("destination")
            if d:
                a["dest"] = (d[0], d[2])
            if act == "spell":
                # study 13: a cast whose target prompt was answered "cancel" never resolved (the menu comes back)
                for r2 in rows[i + 1 : i + 4]:
                    t2 = (r2.get("decision") or {}).get("type")
                    if t2 == "action_select_spell_target":
                        a["cancelled"] = (r2.get("answer") or {}).get("value") == "cancel"
                        break
                    if t2 == "action_choose_action":
                        break
            if act == "skill" and not a["target"]:
                for r2 in rows[i + 1 : i + 4]:
                    t2 = (r2.get("decision") or {}).get("type")
                    if t2 == "action_select_skill_target":
                        val = (r2.get("answer") or {}).get("value") or {}
                        a["target"] = val.get("target_id") if isinstance(val, dict) else None
                        break
                    if t2 == "action_choose_action":
                        break
        else:
            a["act"] = "other"
        out.append(a)
    return out, rows


VERB_ACTS = {"relic": "card_other", "legacy": "card_other", "runefold": "card_other"}


def trail_index(rows: list[dict]) -> dict:
    """Format 3's rows by activation id: answers, skills, attacks; spells by the answer that cast them."""
    idx: dict = {
        "answers_by_act": defaultdict(list),
        "skills_by_act": defaultdict(list),
        "attacks_by_act": defaultdict(list),
        "spell_by_answer": {},
    }
    for r in rows:
        k = r.get("kind")
        if k == "answer" and r.get("act") is not None:
            idx["answers_by_act"][r["act"]].append(r)
        elif k == "skill" and r.get("act") is not None:
            idx["skills_by_act"][r["act"]].append(r)
        elif k == "attack" and r.get("act") is not None:
            idx["attacks_by_act"][r["act"]].append(r)
        elif k == "spell" and r.get("answer") is not None:
            idx["spell_by_answer"][r["answer"]] = r
    return idx


def trail_actions(t3: dict, act_id, start: tuple, steps: list[dict] | None = None) -> list[dict]:
    """Format 3: one activation's actions from its action-menu answer rows (in order), each spell / skill
    target from the trail's spell / skill rows, a verb's card / a charge's target from the answer's label.
    `t3` = trail_index(rows); `start` = the unit's (x, z); `steps` = the activation's in-scope menus (an
    answer to one of them points at it: `step`, so the labeler reads the board of that menu)."""
    step_of = {st["seq"]: k for k, st in enumerate(steps or [])}
    out = []
    spells = t3["spell_by_answer"]
    skills = list(t3["skills_by_act"].get(act_id, []))
    st = start
    answers = t3["answers_by_act"].get(act_id, [])
    # study 13: an answer that a later row re-asks (`reask` = its i) was refused or re-sent: not an action
    reasked = {r.get("reask") for r in answers if r.get("reask") is not None}
    for r in answers:
        if r.get("type") != "action_choose_action" or r.get("dead") or r.get("i") in reasked:
            continue
        kind = r.get("a_kind") or "other"
        x = {
            "act": VERB_ACTS.get(kind, kind),
            "target": r.get("target"),
            "card": r.get("card"),
            "skill": r.get("skill"),
        }
        lab = parse_label(r.get("label"))
        for k in ("target", "card", "skill"):
            if not x[k] and lab.get(k):
                x[k] = lab[k]
        x["seq"] = r.get("seq")
        x["step"] = step_of.get(r.get("menu"))
        x["disp"], x["land"] = 0.0, (None, None)
        if kind in MOVEISH and r.get("x") is not None:
            x["land"] = (r["x"], r["z"])
            if None not in st:
                x["disp"] = math.hypot(r["x"] - st[0], r["z"] - st[1])
            st = x["land"]
        if kind == "spell":
            units = ((spells.get(r["i"]) or {}).get("targets") or {}).get("units") or []
            if units and not x["target"]:
                x["target"] = units[0]
        elif kind == "skill":
            for j, sk in enumerate(skills):
                if sk.get("skill") == x["skill"] and sk["seq"] > r["seq"]:
                    units = (sk.get("targets") or {}).get("units") or []
                    if units and not x["target"]:
                        x["target"] = units[0]
                    del skills[j]
                    break
        out.append(x)
    return out


def build_activations(rows: list[dict], game: str, pop: str, meta: dict, console: list[dict] | None) -> list[dict]:
    """One dict per activation that has at least one in-scope recorded menu."""
    gamerow = next((r for r in rows if r.get("kind") == "game"), {}) or {}
    zero = set(gamerow.get("zero_default") or [])
    fmt = int(gamerow.get("format") or 1)
    t3 = trail_index(rows) if fmt >= 3 and gamerow.get("trail") else None
    starts = [r for r in rows if r.get("kind") in ("uact", "round_end")]
    starts.sort(key=lambda r: r["seq"])
    decisions = [r for r in rows if r.get("kind") == "decision"]
    dmgs = [r for r in rows if r.get("kind") == "dmg"]
    defeats = [r for r in rows if r.get("kind") == "defeat"]
    worth = {r["unit"]: r.get("worth") for r in rows if r.get("kind") == "uact"}
    # console pointer for "me" answers: per (unit, ap) in order
    cons_ptr = 0
    acts = []
    for k, u in enumerate(starts):
        if u["kind"] != "uact":
            continue
        end = starts[k + 1]["seq"] if k + 1 < len(starts) else math.inf
        uid = u["unit"]
        menus = [d for d in decisions if u["seq"] <= d.get("menu_seq", d["seq"]) < end and d.get("unit") == uid]
        menus.sort(key=lambda d: d.get("menu_seq", d["seq"]))
        ins = [d for d in menus if d.get("scope") != "pilot_all"]
        if not ins:
            continue
        a = {
            "game": game,
            "pop": pop,
            "unit": uid,
            "owner": u.get("owner"),
            "round": u.get("round"),
            "seat": ins[0].get("seat"),
            "level": ins[0].get("level"),
            "pilot": ins[0].get("pilot"),
            "card": ins[0].get("card"),
            "explored": any(bool(d.get("explored")) for d in ins),
            "n_menus": len(ins),
            "n_pilot_all": len(menus) - len(ins),
            **meta,
        }
        steps = []
        for d in ins:
            cands = d.get("candidates") or []
            ch = next((c for c in cands if c.get("i") == d.get("chosen")), None)
            stay = next((c for c in cands if c.get("kind") == "end"), None) or next(
                (c for c in cands if c.get("no_move")), None
            )
            lab = d.get("post_delivered")
            if lab is None and ch is not None:
                lab = ch.get("label")
            crow = None
            if console is not None and d.get("pilot"):
                # the console row this menu answered: the next one of this unit at this AP
                for j in range(cons_ptr, len(console)):
                    if console[j]["unit"] == uid and console[j]["ap"] == d.get("ap"):
                        crow, cons_ptr = console[j], j + 1
                        break
            if lab == "me":
                p = {"act": ch["kind"] if ch else "other"}
                if crow is not None:  # agents only: fill the raw send from the console log
                    p = {kk: crow.get(kk) for kk in ("act", "target", "card", "skill")}
            else:
                p = parse_label(lab)
            if p["act"] in ("move", "shift", "charge", "other") and ch is not None and ch.get("kind") in MOVEISH:
                p["act"] = ch["kind"] if p["act"] in ("move", "other") else p["act"]
                if ch.get("kind") == "charge" and not p.get("target"):
                    p["target"] = ch.get("target")
            lx, lz = d.get("post_landed_x"), d.get("post_landed_z")
            if lx is None and ch is not None:
                lx, lz = ch.get("x"), ch.get("z")
            fx, fz = d.get("from_x"), d.get("from_z")
            disp = math.hypot((lx or fx or 0) - (fx or 0), (lz or fz or 0) - (fz or 0)) if fx is not None else 0.0
            steps.append(
                {
                    "act": p["act"],
                    "target": p.get("target"),
                    "card": p.get("card"),
                    "skill": p.get("skill"),
                    "from": (fx, fz),
                    "land": (lx, lz) if lx is not None else (fx, fz),
                    "disp": disp,
                    "fch": zfill((ch or {}).get("f"), zero),
                    "fstay": zfill((stay or {}).get("f"), zero),
                    "dfeat": d.get("dfeat") or {},
                    "position": d.get("position") or {},
                    "charge_targets": sorted({c.get("target") for c in cands if c.get("kind") == "charge"} - {None}),
                    "ap": d.get("ap"),
                    "menu": d,
                }
            )
        a["steps"] = steps
        a["dmg_by"] = [
            (r.get("target"), r.get("amount")) for r in dmgs if r.get("by") == uid and u["seq"] < r["seq"] < end
        ]
        a["kills"] = [r.get("unit") for r in defeats if r.get("killer") == uid and u["seq"] < r["seq"] < end]
        # damage dealt to the enemy by ANY own unit with a known dealer (a granted attack of a buffed ally)
        a["side_dmg"] = [
            r["seq"]
            for r in dmgs
            if r.get("by") and r.get("owner") not in (None, a["owner"]) and u["seq"] < r["seq"] < end
        ]
        for s, d in zip(steps, ins, strict=True):
            s["seq"] = d.get("menu_seq", d["seq"])
        a["worth"] = worth
        a["format"] = fmt
        if t3 is not None and u.get("act") is not None:
            # format 3: every action-menu answer of the activation, and its attack rolls (a miss included)
            a["act_id"] = u["act"]
            a["actions3"] = trail_actions(t3, u["act"], steps[0]["from"], steps)
            a["attacks_by"] = [
                (r.get("target"), r.get("result"))
                for r in t3["attacks_by_act"].get(u["act"], [])
                if r.get("attacker") == uid
            ]
        acts.append(a)
    return acts


# ---------------------------------------------------------------------------
# The labeler.
# ---------------------------------------------------------------------------


def unit_cost(card: str | None, uid: str | None, worth: dict) -> float:
    c = CARDS.get(card or "")
    if c and c.get("cost") is not None:
        return float(c["cost"])
    w = worth.get(uid)
    return float(w) if w is not None else math.nan


def is_carrier(u: dict) -> bool:
    return any(x in RELICS for x in (u.get("attachments") or []))


def classify_actions(a: dict, actions: list[dict]) -> list[dict]:
    """Each action -> its class: move / attack / boost / speed / offense / control / support / resource / end."""
    seat = a["seat"]
    pos_units = {}
    for s in a["steps"]:
        for u in s["position"].get("units") or []:
            pos_units[u["id"]] = u
    out = []
    for x in actions:
        x = dict(x, act=x.get("act") or "other")
        act, cls = x["act"], None
        tgt_owner = (pos_units.get(x.get("target")) or {}).get("owner")
        if act in MOVEISH:
            cls = "charge" if act == "charge" else "move"
        elif act == "attack":
            cls = "attack"
        elif act == "skill":
            cls = skill_class(x.get("skill") or "", tgt_owner, seat)
        elif act in ("spell", "card_other"):
            cc = card_classes(x.get("card"))
            for k in ("offense", "control", "boost", "speed", "support", "resource"):
                if k in cc:
                    cls = k
                    break
        elif act == "end":
            cls = "end"
        else:
            cls = "unknown"
        out.append({**x, "cls": cls, "tgt_owner": tgt_owner})
    return out


def label_activation(a: dict, actions: list[dict] | None = None) -> dict:
    """The intent of one activation. actions: the ordered answers (default: the recorded in-scope menus)."""
    steps = a["steps"]
    seat = a["seat"]
    aligned = actions is None
    if actions is None:
        actions = [{k: s[k] for k in ("act", "target", "card", "skill", "disp", "land")} for s in steps]
    acts = classify_actions(a, actions)
    first = steps[0]
    S = first["fstay"]
    df = first["dfeat"]
    moving = [s for s in steps if s["act"] in MOVEISH]
    F = moving[-1]["fch"] if moving else S
    moved = any((x.get("disp") or 0) >= MOVED for x in acts if x["cls"] in ("move", "charge"))
    attacks = [x for x in acts if x["cls"] in ("attack", "charge")]
    targets = [x.get("target") for x in attacks if x.get("target")]
    if not targets and a["dmg_by"]:
        targets = [a["dmg_by"][0][0]]
    if not targets and a.get("attacks_by"):
        targets = [a["attacks_by"][0][0]]
    # format 3: an attack roll by this unit counts, a miss included
    attacked = bool(attacks) or bool(a["dmg_by"]) or bool(a.get("attacks_by"))
    classes = [x["cls"] for x in acts]
    info: dict = {}
    flags: dict[str, bool] = {}

    def idx(pred) -> int:
        return next((i for i, x in enumerate(acts) if pred(x)), -1)

    ib = idx(lambda x: x["cls"] == "boost")
    ia = max((i for i, x in enumerate(acts) if x["cls"] in ("attack", "charge")), default=-1)
    # a boost followed by an attack of this unit, or by own-side damage after the boost (a granted / buffed
    # ally's attack: Valorous Command, Adrenaline Rush, Battle Cry, Spirit Master)
    cast_seq = steps[ib]["seq"] if (aligned and 0 <= ib < len(steps)) else -math.inf
    if not aligned and ib >= 0 and acts[ib].get("seq") is not None:
        cast_seq = acts[ib]["seq"]  # format 3: the cast's own answer row
    side_after = any(q > cast_seq for q in a["side_dmg"])
    flags["boosted_attack"] = ib >= 0 and (ia > ib or side_after)
    isp = idx(lambda x: x["cls"] == "speed")
    # a speed card / skill IS a move (Liastrum Stride: an ally moves; Teleport): the cast is the boosted move
    flags["boosted_move"] = isp >= 0
    flags["offensive_spell"] = any(c in ("offense", "control") for c in classes)
    info["cards"] = [x.get("card") for x in acts if x.get("card")]
    info["skills"] = [x.get("skill") for x in acts if x.get("skill")]

    # attack target analysis
    weak = valuable = kite = False
    if attacked and targets:
        tgt = targets[0]
        ai = next((i for i, x in enumerate(acts) if x.get("target") == tgt), None)
        # the board at the attack: its own recorded menu when the actions are the recorded menus, else the last
        st = steps[ai] if (aligned and ai is not None and ai < len(steps)) else steps[-1]
        if not aligned and ai is not None and acts[ai].get("step") is not None:
            st = steps[acts[ai]["step"]]  # format 3: the answer's own in-scope menu
        units = st["position"].get("units") or []
        enemies = [u for u in units if u.get("owner") not in (seat, None) and (u.get("hp") or 0) > 0]
        tu = next((u for u in units if u["id"] == tgt), None)
        sdf = st["dfeat"]
        mreach = float(sdf.get("melee_reach") or 1)
        rng = float(sdf.get("rng") or 0)
        # the attacker's spot: where its last move before the attack landed, else where it started
        spot = steps[0]["from"]
        for x in acts[: ai if ai is not None else len(acts)]:
            if x["cls"] in ("move", "charge") and x.get("land") and None not in x["land"]:
                spot = x["land"]
        if ai is not None and acts[ai]["cls"] == "charge":
            spot = st["from"] if (aligned or acts[ai].get("step") is not None) else spot
        if tu is not None and None not in spot:
            dt = math.hypot(tu["x"] - spot[0], tu["z"] - spot[1])
            is_charge = ai is not None and acts[ai]["cls"] == "charge"
            ranged = (not is_charge) and rng >= 1 and dt > mreach + BASE
            if is_charge:
                ids = set(st["charge_targets"]) | {tgt}
                pool = [u for u in enemies if u["id"] in ids]
            else:
                reach = rng if ranged else mreach
                pool = [u for u in enemies if math.hypot(u["x"] - spot[0], u["z"] - spot[1]) <= reach + BASE]
                if tu not in pool:
                    pool.append(tu)
            hps = [u.get("hp") or 0 for u in pool]
            costs = [unit_cost(u.get("card"), u["id"], a["worth"]) for u in pool]
            tcost = unit_cost(tu.get("card"), tgt, a["worth"])
            frac = (tu.get("hp") or 0) / max(1, tu.get("max_hp") or 1)
            killed = tgt in a["kills"]
            weak = (len(pool) >= 2 and (tu.get("hp") or 0) <= min(hps)) or frac <= 0.5 or killed
            vip = bool(tu.get("seeker")) or is_carrier(tu)
            cs = [c for c in costs if c == c]
            valuable = vip or (len(pool) >= 2 and cs and tcost == max(cs) and max(cs) > min(cs))
            info.update(
                target=tu.get("card"),
                t_hp=tu.get("hp"),
                t_frac=round(frac, 2),
                t_cost=tcost,
                pool=len(pool),
                pool_min_hp=min(hps),
                pool_max_cost=max(cs) if cs else None,
                vip=vip,
                killed=killed,
                ranged=ranged,
                t_dist=round(dt, 1),
            )
            kite = (
                ranged
                and rng >= 4
                and moved
                and float(F.get("enemy_contact") or 0) == 0
                and float(F.get("enemy_nearest_rim") or 0) >= 2
            )
            if weak and valuable:
                weak, valuable = (False, True) if vip else (True, False)
    flags["kite"] = kite
    flags["attack_weakest"] = attacked and weak
    flags["attack_valuable"] = attacked and valuable
    flags["attack_plain"] = attacked
    flags["support_ally"] = "support" in classes or ("boost" in classes and not attacked)
    flags["resource_play"] = "resource" in classes

    # movement intents
    def g(f, k):
        v = f.get(k)
        return float(v) if v is not None else math.nan

    flags["claim_husk"] = (g(F, "husk_in_claim") == 1 and (moved or g(S, "husk_in_claim") == 1)) or (
        moved and g(S, "husk_rim") - g(F, "husk_rim") >= 2 and g(F, "husk_rim") <= 3
    )
    guard = False
    if moved:
        if (
            float(df.get("king_threat_now") or 0) > 0
            and not df.get("is_seeker")
            and g(S, "king_rim") - g(F, "king_rim") >= 2
            and g(F, "king_rim") <= 3
        ):
            guard = True
            info["guarded"] = "seeker/carrier"
        units = first["position"].get("units") or []
        land = moving[-1]["land"] if moving else first["from"]
        st0 = first["from"]
        if not guard and None not in land and None not in st0:
            foes = [u for u in units if u.get("owner") not in (seat, None) and (u.get("hp") or 0) > 0]
            for u in units:
                if u.get("owner") != seat or u["id"] == a["unit"] or (u.get("hp") or 0) <= 0:
                    continue
                if (u.get("hp") or 0) / max(1, u.get("max_hp") or 1) > 0.5:
                    continue
                if not any(math.hypot(e["x"] - u["x"], e["z"] - u["z"]) <= 8 for e in foes):
                    continue
                d0 = math.hypot(u["x"] - st0[0], u["z"] - st0[1])
                d1 = math.hypot(u["x"] - land[0], u["z"] - land[1])
                if d0 - d1 >= 2 and d1 <= 4.5:
                    guard = True
                    info["guarded"] = u.get("card")
                    break
    flags["guard_ally"] = guard and not attacked
    flags["take_cover"] = moved and g(F, "terrain_obscuring") == 1 and g(S, "terrain_obscuring") == 0
    dist_gain = g(F, "enemy_nearest_rim") - g(S, "enemy_nearest_rim")
    flags["retreat"] = (
        moved
        and dist_gain >= 1.5
        and (g(F, "threat_now_n") < g(S, "threat_now_n") or float(df.get("engaged_now") or 0) > 0 or dist_gain >= 3)
    )
    flags["regroup"] = moved and g(S, "own_nearest_rim") - g(F, "own_nearest_rim") >= 2 and g(F, "own_within3") >= 1
    flags["advance"] = moved and -dist_gain >= 2
    did_card = any(c in ("boost", "speed", "offense", "control", "support", "resource") for c in classes)
    flags["hold"] = not moved and not attacked and not did_card
    info["hold_attack_available"] = bool(flags["hold"] and (g(S, "targets_melee") + g(S, "targets_shot")) > 0)
    info["moved"] = moved
    info["enemy_rim_S_F"] = (round(g(S, "enemy_nearest_rim"), 1), round(g(F, "enemy_nearest_rim"), 1))
    info["own_rim_S_F"] = (round(g(S, "own_nearest_rim"), 1), round(g(F, "own_nearest_rim"), 1))
    info["husk_rim_S_F"] = (round(g(S, "husk_rim"), 1), round(g(F, "husk_rim"), 1))
    info["threat_S_F"] = (g(S, "threat_now_n"), g(F, "threat_now_n"))
    # attack-only intents block movement intents (the attack wins), the order below is the priority
    label = "other"
    for it in INTENTS[:-1]:
        if it in ("attack_weakest", "attack_valuable", "attack_plain", "kite") and not attacked:
            continue
        if flags.get(it):
            label = it
            break
    # boosts available but not used (own hand, own echo: public to the deciding seat)
    pl = (first["position"].get("players") or {}).get(seat) or {}
    hand, echo = pl.get("hand") or [], pl.get("echo") or 0

    def afford(cls: str) -> bool:
        for n in hand:
            c = CARDS.get(n)
            if c and c["type"] == "channel" and (c.get("cost") or 99) <= echo and cls in card_classes(n):
                return True
        return False

    info["boost_unused"] = bool(attacks) and ib < 0 and afford("boost")
    info["speed_unused"] = moved and isp < 0 and afford("speed")
    info["boost_avail"] = afford("boost")
    info["speed_avail"] = afford("speed")
    info["actions"] = " > ".join(
        x["act"]
        + (f"[{x['card']}]" if x.get("card") else "")
        + (f"[{x['skill']}]" if x.get("skill") else "")
        + (f"@{(x.get('target') or '').replace('deployed_', '')}" if x.get("target") else "")
        + f"<{x['cls']}>"
        for x in acts
    )
    return {"label": label, "flags": [k for k, v in flags.items() if v], "info": info}


def console_activation_actions(a: dict, cons_acts: dict) -> list[dict] | None:
    key = (a["round"], a["unit"])
    lst = cons_acts.get(key)
    if not lst:
        return None
    out = []
    for c in lst:
        if c.get("cancelled"):
            continue  # study 13: a cancelled cast is not an action
        x = {k: c.get(k) for k in ("act", "target", "card", "skill")}
        x["disp"] = 0.0
        x["land"] = (None, None)
        if c.get("dest") and c["act"] in MOVEISH:
            x["land"] = c["dest"]
        out.append(x)
    # displacement from the recorded menus (the console destination vs the start spot)
    st = a["steps"][0]["from"]
    for x in out:
        if x["act"] in MOVEISH and None not in x["land"] and None not in st:
            x["disp"] = math.hypot(x["land"][0] - st[0], x["land"][1] - st[1])
            st = x["land"]
    return out


def group_console(console: list[dict]) -> dict:
    """(round, unit) -> the ordered console actions of that activation (first activation of the unit that round)."""
    out: dict = {}
    prev = None
    cur: list = []
    for c in console:
        key = (c["round"], c["unit"])
        if prev is None or key != prev[0] or (c["ap"] or 0) > (prev[1] or 0):
            if prev is not None and prev[0] not in out:
                out[prev[0]] = cur
            cur = []
        cur.append(c)
        prev = (key, c["ap"])
    if prev is not None and prev[0] not in out:
        out[prev[0]] = cur
    return out


# ---------------------------------------------------------------------------
# Learnability features (per in-scope menu).
# ---------------------------------------------------------------------------


def menu_features(a: dict, fcols: list[str], dcols: list[str]) -> list[np.ndarray]:
    rows = []
    moved_before = attacked_before = 0.0
    for i, s in enumerate(a["steps"]):
        d = s["menu"]
        cands = d.get("candidates") or []
        df = d.get("dfeat") or {}
        v = np.full(len(dcols) + len(KINDS) * (1 + len(fcols)) + 3, np.nan, dtype=np.float32)
        for j, c in enumerate(dcols):
            x = df.get(c[2:])
            if x is not None:
                v[j] = float(x)
            elif c.startswith("d_role_"):
                v[j] = 0.0
        off = len(dcols)
        for ki, k in enumerate(KINDS):
            ks = [c for c in cands if c.get("kind") == k and c.get("source") != "pilot"]
            base = off + ki * (1 + len(fcols))
            v[base] = len(ks)
            if ks:
                for j, fc in enumerate(fcols):
                    vals = [c.get("f", {}).get(fc[2:]) for c in ks]
                    vals = [float(x) for x in vals if isinstance(x, int | float)]
                    v[base + 1 + j] = max(vals) if vals else 0.0
        v[-3] = i
        v[-2] = moved_before
        v[-1] = attacked_before
        if s["act"] in MOVEISH:
            moved_before = 1.0
        if s["act"] in ("attack", "charge"):
            attacked_before = 1.0
        rows.append(v)
    return rows


PARAMS = {
    "objective": "multiclass",
    "metric": "multi_logloss",
    "learning_rate": 0.05,
    "num_leaves": 7,
    "min_data_in_leaf": 20,
    "feature_fraction": 0.8,
    "lambda_l2": 10.0,
    "seed": 12,
    "deterministic": True,
    "force_col_wise": True,
    "num_threads": 1,
    "verbose": -1,
}
ROUNDS = 150


def fit(X, y, k, init=None, rounds=ROUNDS):
    p = dict(PARAMS, num_class=k)
    return lgb.train(p, lgb.Dataset(X, label=y), num_boost_round=rounds, init_model=init, keep_training_booster=True)


def ll(P, y):
    return float(-np.mean(np.log(np.clip(P[np.arange(len(y)), y], 1e-4, 1))))


# ---------------------------------------------------------------------------
# Transcript matching for the reasoning check.
# ---------------------------------------------------------------------------

CMD_RE = re.compile(r'c\.py\s+"\$G"\s+(.*)$', re.S)


def transcript_texts(g: str) -> list[tuple[str, str]]:
    """(text, the next console command) pairs from an archived pilot transcript."""
    p = AGENT / "transcripts" / f"{g}.jsonl.gz"
    if not p.exists():
        return []
    out, pending = [], []
    with gzip.open(p, "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("type") != "assistant":
                continue
            for x in (r.get("message") or {}).get("content") or []:
                if x.get("type") == "text" and x.get("text", "").strip():
                    pending.append(x["text"].strip())
                elif x.get("type") == "tool_use" and isinstance(x.get("input"), dict):
                    m = CMD_RE.search(x["input"].get("command") or "")
                    if m:
                        cmd = m.group(1).strip().strip('"')
                        for t in pending:
                            out.append((t, cmd))
                        pending = []
    return out


def reasoning_pairs(g: str, acts: list[dict]) -> list[dict]:
    """Match each pilot text to the activation of the console menu that its next command answered.

    The command's index is found by content in games/<g>/cmd/N.lua (scanning forward from the last match); the
    menu it answered is the PENDING line of out/(N-1).txt (unit_id, ap); that unit's activation in the round
    the console log gives for the same (unit, ap) occurrence."""
    gdir = GAMES / g
    cmdfiles = {}
    for p in (gdir / "cmd").glob("*.lua"):
        try:
            cmdfiles[int(p.stem)] = p.read_text(encoding="utf-8", errors="replace").strip()
        except ValueError:
            continue
    order = sorted(cmdfiles)
    console, _ = console_actions(gdir)
    occ: dict = defaultdict(list)
    for c in console:
        occ[(c["unit"], c["ap"])].append(c["round"])
    seen: Counter = Counter()
    last = 0
    out = []
    by_key = {(a["round"], a["unit"]): a for a in acts}
    pend_re = re.compile(r"PENDING decision: action_choose_action.*?ap=(\d+).*?unit_id=([^,}\s]+)")
    pend_cache: dict = {}

    def pending_of(n):
        if n not in pend_cache:
            t = gdir / "out" / f"{n}.txt"
            txt = t.read_text(encoding="utf-8", errors="replace") if t.exists() else ""
            m = pend_re.search(txt)
            pend_cache[n] = (m.group(2), int(m.group(1))) if m else None
        return pend_cache[n]

    for text, cmd in transcript_texts(g):
        n = next((k for k in order if k > last and cmdfiles[k] == cmd), None)
        if n is None:
            continue
        last = n
        pen = pending_of(n - 1)
        if pen is None:
            continue
        uid, ap = pen
        # occurrence index of this (unit, ap) pending among the answered ones so far
        key = (uid, ap)
        rounds = occ.get(key) or []
        i = seen[key]
        seen[key] += 1
        rd = rounds[min(i, len(rounds) - 1)] if rounds else None
        a = by_key.get((rd, uid))
        out.append({"g": g, "text": text, "cmd": cmd, "unit": uid, "ap": ap, "round": rd, "act": a})
    return out


# ---------------------------------------------------------------------------
# Main.
# ---------------------------------------------------------------------------


STOP = {"the", "of", "and", "spellwarden", "master"}


def notes_lines(a: dict) -> list[str]:
    """NOTES.md lines of the activation's game that name its round (R<n>, or a range holding it) and its unit."""
    p = GAMES / a["game"] / "NOTES.md"
    if not p.exists():
        return []
    rd = a["round"]
    words = [w.strip(",'").lower() for w in (a["card"] or "").split()]
    toks = [w for w in words if len(w) >= 4 and w not in STOP]
    num = (a["unit"] or "").rsplit("_", 1)[-1]
    out = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        rs = [(int(x), int(y or x)) for x, y in re.findall(r"\bR(\d+)(?:-R?(\d+))?\b", line)]
        if not any(lo <= rd <= hi for lo, hi in rs):
            continue
        low = line.lower()
        if any(t in low for t in toks) or re.search(rf"[A-Za-z_]{num}\b", line):
            out.append(line.strip())
    return out[:3]


def agent_meta() -> dict:
    meta = {}
    for d in sorted(p for p in GAMES.iterdir() if p.is_dir()):
        rows = read_rows(d / "decisions" / "game_0.jsonl")
        res = next((r for r in rows if r.get("kind") == "result"), {}) or {}
        pil = next((r for r in rows if r.get("kind") == "decision" and r.get("pilot")), {})
        seat = pil.get("seat")
        won = None if res.get("winner") is None else int(res.get("winner") == seat)
        meta[d.name] = {"pilot_model": pil.get("pilot"), "pilot_seat": seat, "won": won}
    return meta


def summarise(acts: list[dict], col: str = "label") -> dict:
    c = Counter(a[col] for a in acts)
    n = sum(c.values())
    return {"n": n, **{k: round(c.get(k, 0) / n, 4) if n else 0.0 for k in INTENTS}}


def trail_check(batch: Path) -> dict:
    """Format 3 vs the game's own counters, per game of a harness batch (bot_match.py --record DIR/decisions
    --out DIR): spell rows vs the probe's `spells` (on_spell_played), attack rows vs `attacks`
    (on_attack_result), and the casts / attacks the answer rows name vs those the in-scope decision rows name."""
    games = {}
    for line in (batch / "games.jsonl").open(encoding="utf-8"):
        g = json.loads(line)
        games[str(g["id"])] = g
    tot: Counter = Counter()
    per = []
    for p in sorted((batch / "decisions").glob("game_*.jsonl*")):
        gid = p.name.split(".")[0][len("game_") :]
        g = games.get(gid)
        if g is None:
            continue
        rows = read_rows(p)
        c = Counter(r.get("kind") for r in rows)
        pr = g.get("probe") or {}
        decs = [r for r in rows if r.get("kind") == "decision"]
        ans = [r for r in rows if r.get("kind") == "answer"]
        row = {
            "game": gid,
            "format": next((r.get("format") for r in rows if r.get("kind") == "game"), None),
            "spell_rows": c["spell"],
            "spells_counter": sum((pr.get(s) or {}).get("spells", 0) for s in ("player1", "player2")),
            "attack_rows": c["attack"],
            "attacks_counter": sum((pr.get(s) or {}).get("attacks", 0) for s in ("player1", "player2")),
            "misses": sum(1 for r in rows if r.get("kind") == "attack" and r.get("result") == "miss"),
            "menu_casts_answers": sum(1 for r in ans if r.get("a_kind") == "spell"),
            "menu_casts_decision_rows": sum(1 for r in decs if parse_label(r.get("post_delivered"))["act"] == "spell"),
            "menu_attacks_answers": sum(1 for r in ans if r.get("a_kind") == "attack"),
            "menu_attacks_decision_rows": sum(
                1 for r in decs if parse_label(r.get("post_delivered"))["act"] == "attack"
            ),
            "answers": c["answer"],
            "deploy_rows": c["deploy"],
        }
        per.append(row)
        for k, v in row.items():
            if isinstance(v, int) and k != "format":
                tot[k] += v
    tot["games"] = len(per)
    tot["games_spells_match"] = sum(1 for r in per if r["spell_rows"] == r["spells_counter"])
    tot["games_attacks_match"] = sum(1 for r in per if r["attack_rows"] == r["attacks_counter"])
    return {"total": dict(tot), "games": per}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bot-games", type=int, default=300)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--steps", default="label,logo")
    ap.add_argument("--trail-check", type=Path, default=None, help="a format-3 harness batch: counts vs counters")
    args = ap.parse_args(argv)
    if args.trail_check is not None:
        rep = trail_check(args.trail_check)
        print(json.dumps(rep["total"], indent=1))
        return 0
    args.out.mkdir(parents=True, exist_ok=True)
    steps = args.steps.split(",")
    rng = random.Random(12)
    meta = agent_meta()

    # ---- agents
    agent_acts, console_counts = [], Counter()
    zero_all: set[str] = set()
    fnames: set[str] = set()
    dnames: set[str] = set()
    per_game_acts: dict = {}
    for g, m in meta.items():
        gdir = GAMES / g
        rows = read_rows(gdir / "decisions" / "game_0.jsonl")
        gr = next((r for r in rows if r.get("kind") == "game"), {}) or {}
        zero_all |= set(gr.get("zero_default") or [])
        console, _ = console_actions(gdir)
        cons_acts = group_console(console)
        acts = build_activations(rows, g, "agent", {"won": m["won"], "pilot_model": m["pilot_model"]}, console)
        for a in acts:
            a["pop"] = "agent_pilot" if a["pilot"] else "agent_game_hard_bot"
            # format 3: the activation's own answer rows; older records: the in-scope menus
            lab = label_activation(a, a.get("actions3"))
            a.update(lab)
            if a["pilot"]:
                ca = console_activation_actions(a, cons_acts)
                a["label_console"] = label_activation(a, ca)["label"] if ca else a["label"]
                if ca:
                    console_counts["spells_console"] += sum(1 for x in ca if x["act"] == "spell")
                    console_counts["attacks_console"] += sum(1 for x in ca if x["act"] in ("attack", "charge"))
                console_counts["spells_recorded"] += sum(1 for s in a["steps"] if s["act"] == "spell")
                console_counts["attacks_recorded"] += sum(1 for s in a["steps"] if s["act"] in ("attack", "charge"))
            for s in a["steps"]:
                for c in s["menu"].get("candidates") or []:
                    fnames.update((c.get("f") or {}).keys())
                dnames.update((s["menu"].get("dfeat") or {}).keys())
        per_game_acts[g] = acts
        agent_acts.extend(acts)
    pilot_acts = [a for a in agent_acts if a["pop"] == "agent_pilot"]
    fcols = ["f_" + k for k in sorted(fnames | zero_all)]
    dcols = ["d_" + k for k in sorted(dnames)]

    # ---- bot sample (stream, keep only labels and learnability rows)
    bot_acts, botX, boty = [], [], []
    files = []
    per = max(1, args.bot_games // len(BATCHES))
    for b in BATCHES:
        fs = sorted((POLICY / f"batch_{b}" / "decisions").glob("game_*.jsonl*"))
        files += rng.sample(fs, min(per, len(fs)))
    for i, p in enumerate(files):
        rows = read_rows(p)
        acts = build_activations(rows, f"{p.parent.parent.name}/{p.name}", "bot", {}, None)
        for a in acts:
            if a["explored"] or a["level"] != "hard":
                continue
            lab = label_activation(a, a.get("actions3"))
            slim = {k: a[k] for k in ("game", "pop", "unit", "round", "card", "seat", "n_menus")}
            slim.update(lab)
            slim["pop"] = "bot_sample_hard"
            bot_acts.append(slim)
            for v in menu_features(a, fcols, dcols):
                botX.append(v)
                boty.append(INTENTS.index(lab["label"]))
        if i % 50 == 0:
            print(f"bot games {i}/{len(files)}", flush=True)
        del rows, acts

    # ---- frequencies
    groups = {
        "agent_pilot": pilot_acts,
        "agent_pilot_console": [dict(a, label=a["label_console"]) for a in pilot_acts],
        "agent_game_hard_bot": [a for a in agent_acts if a["pop"] == "agent_game_hard_bot"],
        "bot_sample_hard": bot_acts,
        "pilot_opus": [a for a in pilot_acts if a["pilot_model"] == "opus"],
        "pilot_sonnet": [a for a in pilot_acts if a["pilot_model"] == "sonnet"],
        "pilot_won": [a for a in pilot_acts if a["won"] == 1],
        "pilot_lost": [a for a in pilot_acts if a["won"] == 0],
    }
    freq = pd.DataFrame({k: summarise(v) for k, v in groups.items()})
    freq.to_csv(args.out / "frequencies.csv")
    res: dict = {"frequencies": freq.to_dict(), "console_vs_recorded": dict(console_counts)}
    res["unknown_skills"] = dict(UNKNOWN_SKILLS)
    for k, v in groups.items():
        fl = Counter(f for a in v for f in a["flags"])
        n = len(v)
        res.setdefault("flag_rates", {})[k] = {f: round(c / n, 4) for f, c in fl.most_common()} if n else {}
        res.setdefault("mean_flags", {})[k] = round(sum(len(a["flags"]) for a in v) / n, 3) if n else 0
        res.setdefault("boost_unused", {})[k] = {
            "attack_acts": sum(1 for a in v if a["label"] in INTENTS[3:7] or a["label"] == "boosted_attack"),
            "boost_unused": sum(1 for a in v if a["info"]["boost_unused"]),
            "speed_unused": sum(1 for a in v if a["info"]["speed_unused"]),
            "boost_avail": sum(1 for a in v if a["info"]["boost_avail"]),
            "speed_avail": sum(1 for a in v if a["info"]["speed_avail"]),
            "hold_attack_available": sum(1 for a in v if a["info"]["hold_attack_available"]),
        }
    res["counts"] = {k: dict(Counter(a["label"] for a in v)) for k, v in groups.items()}
    res["spell_cards_cast"] = {
        k: dict(Counter(c for a in v for c in a["info"]["cards"]).most_common(25)) for k, v in groups.items()
    }

    lines = ["| intent | origin | " + " | ".join(groups) + " |", "|---|---|" + "---|" * len(groups)]
    lines.append("| n activations | | " + " | ".join(str(len(v)) for v in groups.values()) + " |")
    for it in INTENTS:
        cells = []
        for v in groups.values():
            c = sum(1 for a in v if a["label"] == it)
            cells.append(f"{100 * c / max(1, len(v)):.1f} ({c})")
        lines.append(f"| {it} | {ORIGIN[it]} | " + " | ".join(cells) + " |")
    (args.out / "frequencies.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))

    # ---- intents.md (the rules table, from the docstring)
    doc = __doc__
    block = doc[doc.index(" #  intent") : doc.index("Owner's \"set up")]
    (args.out / "intents.md").write_text(
        "# Study 12 intents (activation level, single label by priority)\n\n```\n" + block + "```\n", encoding="utf-8"
    )

    # ---- examples
    ex = ["# Five random agent-pilot activations per intent\n"]
    r2 = random.Random(5)
    for it in INTENTS:
        pool = [a for a in pilot_acts if a["label"] == it]
        ex.append(f"\n## {it} ({len(pool)})\n")
        for a in r2.sample(pool, min(5, len(pool))):
            inf = {k: v for k, v in a["info"].items() if k != "actions"}
            ex.append(f"- {a['game']} R{a['round']} {a['card']} | {a['info']['actions']} | flags {a['flags']}")
            ex.append(f"  - {json.dumps(inf, default=str)}")
    (args.out / "examples.md").write_text("\n".join(ex) + "\n", encoding="utf-8")

    # ---- reasoning check (texts matched to activations)
    pairs = []
    for g in meta:
        pairs += reasoning_pairs(g, [a for a in per_game_acts[g] if a["pop"] == "agent_pilot"])
    matched = [p for p in pairs if p["act"] is not None]
    res["reasoning_match"] = {"texts_with_command": len(pairs), "matched_to_activation": len(matched)}
    texts_by_act: dict = defaultdict(list)
    for p in matched:
        texts_by_act[id(p["act"])].append(p["text"])
    sample = random.Random(40).sample(pilot_acts, min(45, len(pilot_acts)))
    rc = [
        "# Pilot statements vs label, 45 random pilot activations",
        "",
        "Pilot thinking is not archived (empty thinking blocks); the only per-move words are a few short texts",
        "(matched: text -> next console command -> cmd/N.lua -> out/(N-1).txt PENDING unit and AP -> that",
        "(unit, AP) occurrence's round in the console log) and NOTES.md lines naming the round and the unit.",
        "",
    ]
    for k, a in enumerate(sample):
        notes = notes_lines(a)
        rc.append(
            f"{k + 1}. {a['game']} R{a['round']} {a['card']} | LABEL {a['label']} (console {a.get('label_console')})"
            f" | {a['info']['actions']} | moved {a['info']['moved']} enemy_rim {a['info']['enemy_rim_S_F']}"
            f" husk_rim {a['info']['husk_rim_S_F']} own_rim {a['info']['own_rim_S_F']}"
        )
        for t in texts_by_act.get(id(a), []):
            rc.append(f"   - TEXT: {t[:200]!r}")
        for t in notes:
            rc.append(f"   - NOTES: {t[:240]}")
    rc.append("")
    rc.append("## Every matched pilot text")
    for p in matched:
        a = p["act"]
        rc.append(f"- {p['g']} R{p['round']} {a['card']}: {p['text'][:160]!r} -> {a['label']} | {a['info']['actions']}")
    (args.out / "reasoning_check.md").write_text("\n".join(rc) + "\n", encoding="utf-8")

    pd.DataFrame(
        [
            {
                "game": a["game"],
                "round": a["round"],
                "card": a["card"],
                "label": a["label"],
                "label_console": a.get("label_console"),
                "flags": "|".join(a["flags"]),
                "actions": a["info"]["actions"],
                "won": a["won"],
                "pilot": a["pilot_model"],
            }
            for a in pilot_acts
        ]
    ).to_csv(args.out / "activations_agents.csv", index=False)

    # ---- learnability
    if "logo" in steps:
        X, y, gs, first = [], [], [], []
        for a in pilot_acts:
            for i, v in enumerate(menu_features(a, fcols, dcols)):
                X.append(v)
                y.append(INTENTS.index(a["label"]))
                gs.append(a["game"])
                first.append(i == 0)
        X, y, gs, first = np.array(X), np.array(y), np.array(gs), np.array(first)
        BX, By = np.array(botX), np.array(boty)
        k = len(INTENTS)
        P = np.zeros((len(y), k))
        Pm = np.zeros((len(y), k))
        Pb = np.zeros((len(y), k))
        Pf = np.zeros((len(y), k))
        print("bot model", BX.shape, flush=True)
        bot_model = fit(BX, By, k)
        Pb[:] = bot_model.predict(X)
        for g in sorted(set(gs)):
            tr, te = gs != g, gs == g
            prior = (np.bincount(y[tr], minlength=k) + 0.5) / (tr.sum() + 0.5 * k)
            Pm[te] = prior
            P[te] = fit(X[tr], y[tr], k).predict(X[te])
            ft = lgb.train(
                dict(PARAMS, num_class=k), lgb.Dataset(X[tr], label=y[tr]), num_boost_round=60, init_model=bot_model
            )
            Pf[te] = ft.predict(X[te])
            print("logo", g, flush=True)
        out = {}
        for name, mask in (("all_menus", np.ones(len(y), bool)), ("first_menu", first)):
            yy = y[mask]
            out[name] = {
                "rows": int(mask.sum()),
                "acc_model": float((P[mask].argmax(1) == yy).mean()),
                "ll_model": ll(P[mask], yy),
                "acc_majority": float((Pm[mask].argmax(1) == yy).mean()),
                "ll_majority": ll(Pm[mask], yy),
                "acc_bot_only": float((Pb[mask].argmax(1) == yy).mean()),
                "ll_bot_only": ll(Pb[mask], yy),
                "acc_bot_finetuned": float((Pf[mask].argmax(1) == yy).mean()),
                "ll_bot_finetuned": ll(Pf[mask], yy),
            }
        # in-sample check that bot intents are learnable at all (bot rows, 5-fold by game would cost more)
        out["bot_rows"] = int(len(By))
        out["per_intent_recall_model"] = {
            INTENTS[c]: round(float((P.argmax(1)[y == c] == c).mean()), 3) for c in range(k) if (y == c).any()
        }
        res["learnability"] = out
        (args.out / "learnability.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
        print(json.dumps(out, indent=1))
    (args.out / "results.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("console_vs_recorded", "reasoning_match", "mean_flags")}, indent=1))
    print(json.dumps(res["boost_unused"], indent=1))
    print("unknown skills", dict(UNKNOWN_SKILLS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
