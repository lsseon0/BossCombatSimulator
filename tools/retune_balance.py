"""
Balance retuner (bosses and characters), driven by simulation

bosses:      for each boss, scales attack_damage by k and max_health by sqrt(k)
             (HP moves less, so tanky bosses stay tanky) and bisects k until the
             average player win rate over all characters hits the boss's tier target.
characters:  two steps, keeping every class's identity (each stat's rank order
             across classes is preserved and checked):
             1. compress: every stat in SHRINK_STATS moves toward the class average,
                new = mean + ALPHA * (old - mean), so differences shrink but the
                Tank still has the most HP, the Glass Cannon the least, etc.
             2. nudge: characters still outside CHAR_BAND get max_health, then
                defense, attack_damage, attack_stamina_cost bisected toward the
                nearest band edge, each clamped between its rank neighbours.

Win rates use the PlayerAI at skill 0.85 (docs/design/BALANCE_DESIGN.md).

Usage (from anywhere):
    python tools/retune_balance.py bosses               # dry run: print proposed values
    python tools/retune_balance.py bosses --apply       # write data/monster_stats.csv (backup first)
    python tools/retune_balance.py characters           # dry run: proposed stats + win rates
    python tools/retune_balance.py characters --apply   # write data/character_stats.csv
    python tools/retune_balance.py bosses --boss cursed_knight --battles 40
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

import argparse
import contextlib
import csv
import io
import random
import shutil
import zlib
from datetime import datetime

from src.data.stat_loader import get_stat_db
from src.combat.combat_simulator import CombatSimulator

AI_SKILL = 0.85
HP_EXPONENT = 0.5  # max_health scales by k**0.5, attack_damage by k

# Target average win rate per difficulty tier (docs/design/BALANCE_DESIGN.md: 60-70% at AI 0.85)
TIERS = {
    "intro":    0.90,   # tutorial / minibosses
    "standard": 0.65,
    "endgame":  0.40,
}
BOSS_TIER = {
    "tutorial_dummy": "intro",
    "mini_goblin": "intro",
    "nightmare_king": "endgame",
}  # everything else: standard

CSV_PATH = _os.path.join(_ROOT, "data", "monster_stats.csv")
CHAR_CSV_PATH = _os.path.join(_ROOT, "data", "character_stats.csv")
CHAR_BAND = (0.50, 0.80)  # acceptable average win rate per character over all bosses
ALPHA = 0.5               # share of each class's distance from the average that is kept
# Stats that measurably move win rate (see sensitivity check in README), with rounding
SHRINK_STATS = {
    "max_health": 10, "defense": 1, "attack_damage": 1, "move_speed": 1,
    "max_stamina": 1, "stamina_regen": 1, "dodge_stamina_cost": 1, "parry_stamina_cost": 1,
    "attack_stamina_cost": 1, "dodge_cooldown": 0.05, "parry_cooldown": 0.05,
}
# (stat, +1 if larger = stronger / -1 if smaller = stronger), tried in order
NUDGE_STATS = [("max_health", 1), ("defense", 1), ("attack_damage", 1), ("attack_stamina_cost", -1)]


def win_rate(sim, db, monster_id, base, k, chars, battles, seed):
    """Average player win rate with HP/attack scaled by k (common random numbers via seed)"""
    stats = db.monsters[monster_id]
    stats.max_health = base["hp"] * k ** HP_EXPONENT
    stats.attack_damage = base["atk"] * k
    random.seed(seed)
    wins = total = 0
    per_char = {}
    for c in chars:
        w = sum(sim.simulate_combat(c, monster_id, ai_skill=AI_SKILL).winner == "player"
                for _ in range(battles))
        per_char[c] = w / battles
        wins += w
        total += battles
    return wins / total, per_char


def tune(sim, db, monster_id, target, chars, battles, iters=9):
    stats = db.monsters[monster_id]
    base = {"hp": stats.max_health, "atk": stats.attack_damage}
    seed = zlib.crc32(monster_id.encode())  # stable across runs
    lo, hi = 0.2, 3.0  # k range; larger k = harder
    best = None
    for _ in range(iters):
        k = (lo + hi) / 2
        wr, _ = win_rate(sim, db, monster_id, base, k, chars, battles, seed)
        if best is None or abs(wr - target) < abs(best[1] - target):
            best = (k, wr)
        if wr > target:
            lo = k  # too easy -> harder
        else:
            hi = k
    k = best[0]
    new_hp = max(100, round(base["hp"] * k ** HP_EXPONENT / 10) * 10)
    new_atk = max(5, round(base["atk"] * k))
    # measure the rounded values, then restore the in-memory stats
    k_hp = new_atk / base["atk"]
    stats.max_health, stats.attack_damage = new_hp, new_atk
    wr, per_char = win_rate(sim, db, monster_id, {"hp": new_hp, "atk": new_atk}, 1.0, chars, battles, seed)
    stats.max_health, stats.attack_damage = base["hp"], base["atk"]
    return {"old_hp": base["hp"], "old_atk": base["atk"], "new_hp": new_hp, "new_atk": new_atk,
            "k": k_hp, "win": wr, "per_char": per_char}


def char_win_rate(sim, db, character_id, bosses, battles, seed):
    """Average win rate of one character over all bosses (current in-memory stats)"""
    random.seed(seed)
    wins = 0
    for b in bosses:
        wins += sum(sim.simulate_combat(character_id, b, ai_skill=AI_SKILL).winner == "player"
                    for _ in range(battles))
    return wins / (battles * len(bosses))


def _round(value, step):
    v = round(value / step) * step
    return int(round(v)) if step >= 1 else round(v, 2)


def compress_stats(db, chars, alpha):
    """Proposed stats after pulling every class toward the average by (1 - alpha)"""
    mean = {s: sum(getattr(db.characters[c], s) for c in chars) / len(chars) for s in SHRINK_STATS}
    return {c: {s: _round(mean[s] + alpha * (getattr(db.characters[c], s) - mean[s]), step)
                for s, step in SHRINK_STATS.items()}
            for c in chars}


def rank_order_kept(before, after, chars):
    """Stats whose ordering across classes changed (ties may break either way)"""
    broken = []
    for s in SHRINK_STATS:
        for a in chars:
            for b in chars:
                if before[a][s] > before[b][s] and after[a][s] < after[b][s]:
                    broken.append(s)
                    break
            else:
                continue
            break
    return broken


def tune_characters(sim, db, chars, bosses, battles, iters=7):
    original = {c: {s: getattr(db.characters[c], s) for s in SHRINK_STATS} for c in chars}

    def set_stats(c, stats):
        for s, v in stats.items():
            setattr(db.characters[c], s, v)

    seeds = {c: zlib.crc32(c.encode()) for c in chars}
    before = {c: char_win_rate(sim, db, c, bosses, battles, seeds[c]) for c in chars}

    # 1. compress toward the average
    proposed = compress_stats(db, chars, ALPHA)
    for c in chars:
        set_stats(c, proposed[c])
    compressed = {c: char_win_rate(sim, db, c, bosses, battles, seeds[c]) for c in chars}

    # 2. nudge characters still outside the band: HP first, then defense, then attack.
    #    Each nudged value is clamped between its rank neighbours so the class order holds.
    lo_band, hi_band = CHAR_BAND
    after = dict(compressed)
    for c in chars:
        for stat, sign in NUDGE_STATS:
            wr = after[c]
            if lo_band <= wr <= hi_band:
                break
            target = hi_band if wr > hi_band else lo_band
            floor = max([proposed[o][stat] for o in chars if original[o][stat] < original[c][stat]], default=0)
            ceil = min([proposed[o][stat] for o in chars if original[o][stat] > original[c][stat]], default=1e9)
            base = proposed[c][stat]
            step = SHRINK_STATS[stat]

            def value(k):
                raw = base * k if sign > 0 else base / k  # k > 1 always = stronger
                return _round(min(max(raw, floor), ceil), step)

            lo, hi = 0.5, 1.6
            best = (base, wr)
            for _ in range(iters):
                k = (lo + hi) / 2
                setattr(db.characters[c], stat, value(k))
                r = char_win_rate(sim, db, c, bosses, battles, seeds[c])
                if abs(r - target) < abs(best[1] - target):
                    best = (value(k), r)
                if r > target:
                    hi = k
                else:
                    lo = k
            proposed[c][stat] = best[0]
            setattr(db.characters[c], stat, best[0])
            after[c] = best[1]

    for c in chars:
        set_stats(c, original[c])
    return {"original": original, "proposed": proposed, "before": before,
            "compressed": compressed, "after": after,
            "broken": rank_order_kept(original, proposed, chars)}


def write_csv(path, key, updates):
    """updates: {row_key: {column: value}}; backs the file up first"""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = f"{path}.backup_{stamp}"
    shutil.copy(path, backup)
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    for r in rows:
        for col, val in updates.get(r[key], {}).items():
            r[col] = str(val)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return backup


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["bosses", "characters"], help="what to retune")
    ap.add_argument("--apply", action="store_true", help="write results to the CSV (a backup is made)")
    ap.add_argument("--battles", type=int, default=20, help="battles per matchup per evaluation")
    ap.add_argument("--boss", action="append", help="bosses mode: only tune these monster_ids")
    args = ap.parse_args()

    with contextlib.redirect_stdout(io.StringIO()):
        db = get_stat_db()
    sim = CombatSimulator(verbose=False)

    if args.mode == "characters":
        chars = db.list_characters()
        bosses = db.list_monsters()
        print(f"compress alpha={ALPHA}, band {CHAR_BAND[0]*100:.0f}-{CHAR_BAND[1]*100:.0f}%, "
              f"{args.battles} battles x {len(bosses)} bosses per character ...", flush=True)
        with contextlib.redirect_stdout(io.StringIO()):
            res = tune_characters(sim, db, chars, bosses, args.battles)
        print(f"\n{'character':20s} {'before':>6s} {'compress':>8s} {'final':>6s}  changes")
        for c in chars:
            diff = ", ".join(f"{s} {res['original'][c][s]:g}→{res['proposed'][c][s]:g}"
                             for s in SHRINK_STATS if res["original"][c][s] != res["proposed"][c][s])
            print(f"{c:20s} {res['before'][c]*100:5.0f}% {res['compressed'][c]*100:7.0f}% {res['after'][c]*100:5.0f}%  {diff}")
        spread = lambda d: (max(d.values()) - min(d.values())) * 100
        print(f"\nspread (best - worst): {spread(res['before']):.0f}%p -> {spread(res['after']):.0f}%p")
        print("rank order kept for all stats" if not res["broken"]
              else f"WARNING: rank order changed for: {', '.join(res['broken'])}")
        if args.apply:
            backup = write_csv(CHAR_CSV_PATH, "character_id", res["proposed"])
            print(f"\nApplied to {CHAR_CSV_PATH}\nBackup: {backup}")
        else:
            print("\nDry run - nothing written. Use --apply to update data/character_stats.csv")
        return

    chars = db.list_characters()
    bosses = args.boss or db.list_monsters()

    results = {}
    print(f"{'boss':16s} {'tier':9s} {'target':>6s}  {'HP':>11s}  {'ATK':>8s}  {'k':>5s}  {'win':>5s}")
    for b in bosses:
        tier = BOSS_TIER.get(b, "standard")
        target = TIERS[tier]
        with contextlib.redirect_stdout(io.StringIO()):
            res = tune(sim, db, b, target, chars, args.battles)
        results[b] = res
        print(f"{b:16s} {tier:9s} {target*100:5.0f}%  {res['old_hp']:5.0f}→{res['new_hp']:<5.0f}"
              f"  {res['old_atk']:3.0f}→{res['new_atk']:<3.0f}  {res['k']:5.2f}  {res['win']*100:4.0f}%", flush=True)

    if args.apply:
        backup = write_csv(CSV_PATH, "monster_id",
                           {b: {"max_health": r["new_hp"], "attack_damage": r["new_atk"]} for b, r in results.items()})
        print(f"\nApplied to {CSV_PATH}\nBackup: {backup}")
    else:
        print("\nDry run - nothing written. Use --apply to update data/monster_stats.csv")


if __name__ == "__main__":
    main()
