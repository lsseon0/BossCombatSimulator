"""
전투 리플레이 뷰어(HTML) 생성기

실제 시뮬레이터(CombatSimulator와 같은 엔티티·AI·dt 0.1)로 보스 x 캐릭터 전투를 돌리며
매 틱의 위치·HP·스태미나·상태·BT 노드·FSM 상태와 게임 로그를 기록해 HTML 하나에 담는다.
브라우저에서 전투를 실시간 속도(또는 배속)로 재생·탐색할 수 있다.

실행 (어디서든):
    python tools/build_viewer.py                  # 전 조합, 조합당 1전
    python tools/build_viewer.py --battles 3      # 조합당 3전 (파일 커짐)
    python tools/build_viewer.py --boss cursed_knight --character tank --battles 10

결과: docs/battle_viewer.html
"""
import argparse
import contextlib
import io
import json
import os
import random
import re
import sys
import zlib
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.chdir(ROOT)

# NOTE: src.data 를 src.entities 보다 먼저 import 해야 순환 import 를 피함
from src.data.stat_loader import get_stat_db  # noqa: E402
from src.combat.combat_simulator import CombatSimulator  # noqa: E402,F401
from src.data.stat_factory import create_player, create_boss  # noqa: E402
from src.ai.player_ai import PlayerAI  # noqa: E402

TEMPLATE = os.path.join(ROOT, "tools", "viewer_template.html")
OUTPUT = os.path.join(ROOT, "docs", "battle_viewer.html")

AI_SKILL = 0.85
DT = 0.1
MAX_TIME = 300.0

_FLOAT = re.compile(r"(\d+\.\d{2,})")


class Strings:
    """String table so repeated state names are stored once"""

    def __init__(self):
        self.items, self.index = [], {}

    def id(self, s):
        s = "" if s is None else str(s)
        if s not in self.index:
            self.index[s] = len(self.items)
            self.items.append(s)
        return self.index[s]


def classify(line: str) -> str:
    s = line.strip()
    if s.startswith("[!]"):
        return "tele"
    if s.startswith("[X]"):
        return "boss"
    if s.startswith("[FSM]"):
        return "fsm"
    if s.startswith("[PHASE"):
        return "phase"
    if s.startswith("[OPENING]") or s.startswith("[GAP]"):
        return "open"
    if s.startswith("[PUNISH!]"):
        return "punish"
    if s.startswith("[HEAL]"):
        return "heal"
    if s.startswith("[MISS]"):
        return "miss"
    if s.startswith("[AI]"):
        return "ai"
    if s.startswith(">>>"):
        if "PARRIED" in s:
            return "parry"
        if "DODGED" in s:
            return "dodge"
        if "takes" in s:
            return "hurt"
        if "ATTACKS" in s:
            return "atk"
        return "act"
    return ""  # dropped (banners, duplicates of other lines)


def record(character_id, monster_id, seed, strings, ai_skill=AI_SKILL):
    random.seed(seed)
    with contextlib.redirect_stdout(io.StringIO()):
        player = create_player((0, -100), character_id, None, None, verbose=False)
        boss = create_boss((0, 150), monster_id)
        boss.set_target(player)
    ai = PlayerAI(player, boss, dodge_chance=ai_skill)

    frames, events = [], []
    last_text = None
    t = 0.0
    while t < MAX_TIME:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ai.update(DT, t)
            player.update(DT)
            if boss.health > 0:
                boss.update(DT)
        t += DT
        i = len(frames)
        frames.append([
            round(player.position[0]), round(player.position[1]),
            round(boss.position[0]), round(boss.position[1]),
            round(max(player.health, 0), 1), round(player.stamina),
            strings.id(player.state.value), 1 if player.is_invincible else 0,
            round(max(boss.health, 0), 1), boss.current_phase,
            strings.id(boss.current_bt_behavior), strings.id(boss.current_fsm_state),
            strings.id(boss.current_telegraph), 1 if boss.is_vulnerable else 0,
        ])
        for raw in buf.getvalue().splitlines():
            kind = classify(raw)
            if not kind:
                continue
            text = _FLOAT.sub(lambda m: f"{float(m.group(1)):.1f}", raw.strip())
            if kind == "ai" and text == last_text:
                continue  # AI repeats its movement intent every tick
            last_text = text
            events.append([i, kind, text])
        if boss.health <= 0 or player.health <= 0:
            break

    winner = "player" if boss.health <= 0 else "boss" if player.health <= 0 else "timeout"
    return {
        "c": character_id, "b": monster_id, "w": winner, "t": round(t, 1),
        "f": frames, "e": events,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--battles", type=int, default=1, help="battles per matchup")
    ap.add_argument("--boss", action="append", help="only these monster_ids")
    ap.add_argument("--character", action="append", help="only these character_ids")
    ap.add_argument("--out", default=OUTPUT)
    args = ap.parse_args()

    with contextlib.redirect_stdout(io.StringIO()):
        db = get_stat_db()
    bosses = args.boss or db.list_monsters()
    chars = args.character or db.list_characters()

    strings = Strings()
    battles = []
    for b in bosses:
        for c in chars:
            for n in range(args.battles):
                seed = zlib.crc32(f"{b}|{c}|{n}".encode())
                battles.append(record(c, b, seed, strings))
        print(f"  recorded {b}", flush=True)

    data = build_meta(db, bosses, chars)
    data.update({"strings": strings.items, "battles": battles})
    write_html(data, args.out)
    print(f"[viewer] {len(battles)} battles, {os.path.getsize(args.out) / 1e6:.1f} MB -> {args.out}")


def build_meta(db, bosses, chars):
    meta_chars = {}
    for c in chars:
        s = db.characters[c]
        meta_chars[c] = {
            "name": s.character_name, "hp": s.max_health, "st": s.max_stamina,
            "atk": s.attack_damage, "def": s.defense,
            "iframe": s.iframe_duration, "parry": s.parry_window,
        }
    meta_bosses = {}
    for b in bosses:
        s = db.monsters[b]
        meta_bosses[b] = {
            "name": s.monster_name, "hp": s.max_health, "atk": s.attack_damage, "def": s.defense,
            "range": s.attack_range, "p2": s.phase2_hp_threshold, "p3": s.phase3_hp_threshold,
            "preset": s.skill_preset,
        }

    return {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "dt": DT, "ai": AI_SKILL,
        "fields": ["px", "py", "bx", "by", "php", "pst", "ps", "inv", "bhp", "ph", "bt", "fsm", "tg", "vu"],
        "chars": meta_chars, "bosses": meta_bosses,
    }


def write_html(data, out):
    with open(TEMPLATE, encoding="utf-8") as f:
        html = f.read()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace("/*__DATA__*/null", payload)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    main()
