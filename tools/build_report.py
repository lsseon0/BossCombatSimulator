"""
README 구현 점검 리포트(HTML) 생성기

실행 (프로젝트 루트에서):
    python -m tools.build_report            # 보스x캐릭터 조합당 50전
    python -m tools.build_report 20         # 빠르게

결과: docs/implementation_report.html
- 시뮬레이션(승률 히트맵, 실제 사용된 보스 스킬, 보스별 BT 구성)은 실행할 때마다 새로 계산
- 체크리스트/버그 목록은 tools/report_template.html 안에 직접 작성됨
"""
import csv
import collections
import contextlib
import io
import json
import os
import random
import sys
import time
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

# NOTE: src.data 를 src.entities 보다 먼저 import 해야 순환 import 를 피함
from src.data.stat_loader import get_stat_db  # noqa: E402
from src.data.skill_data_loader_v2 import get_skill_db  # noqa: E402
from src.combat.combat_simulator import CombatSimulator  # noqa: E402
from src.data.stat_factory import create_boss  # noqa: E402
from src.entities import hybrid_fsm  # noqa: E402
from src.utils.data_driven_builders_v2 import BOSS_PRESETS  # noqa: E402

TEMPLATE = os.path.join(ROOT, "tools", "report_template.html")
OUTPUT = os.path.join(ROOT, "docs", "implementation_report.html")


def bt_names(tree) -> list:
    """Top-level attack/approach names, with the random attack pool flattened"""
    names = []
    for c in tree.child.children:
        if c.name == "Attack Pool":
            names.extend(sorted(gc.name for gc in c.children))
        else:
            names.append(c.name)
    return names


def collect(num_battles: int, ai_skill: float = 0.85, seed: int = 42):
    random.seed(seed)

    # 어떤 FSM(스킬)이 실제로 실행됐는지 기록
    usage = collections.defaultdict(collections.Counter)
    current = {"boss": None}
    orig_start = hybrid_fsm.ActionFSM.start

    def counting_start(self, monster):
        usage[current["boss"]][self.name] += 1
        return orig_start(self, monster)

    hybrid_fsm.ActionFSM.start = counting_start

    with contextlib.redirect_stdout(io.StringIO()):
        db = get_stat_db()
        sdb = get_skill_db()

    chars = db.list_characters()
    bosses = db.list_monsters()

    trees = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for b in bosses:
            boss = create_boss((0, 0), b)
            preset = db.get_monster(b).skill_preset
            group = sdb.get_group(preset.lower())
            trees[b] = {
                "preset": preset,
                "resolved": preset.lower() in BOSS_PRESETS or bool(group and group.group_type == "preset"),
                "bt": bt_names(boss.behavior_tree),
            }

    sim = CombatSimulator(verbose=False)
    matrix = {}
    t0 = time.time()
    for b in bosses:
        current["boss"] = b
        matrix[b] = {}
        for c in chars:
            logs = [sim.simulate_combat(c, b, ai_skill=ai_skill) for _ in range(num_battles)]
            n = len(logs)
            matrix[b][c] = {
                "win": sum(l.winner == "player" for l in logs) / n,
                "timeout": sum(l.winner == "timeout" for l in logs) / n,
                "time": round(sum(l.combat_time for l in logs) / n, 1),
                "phase": round(sum(l.boss_final_phase for l in logs) / n, 2),
                "hp": round(sum(l.player_hp_percent for l in logs) / n, 1),
                "bossHp": round(sum(l.boss_hp_percent for l in logs) / n, 1),
            }
        print(f"  {b:18s} done ({time.time() - t0:.1f}s)", flush=True)

    hybrid_fsm.ActionFSM.start = orig_start

    with open(os.path.join(ROOT, "data", "skills_v2.csv"), encoding="utf-8") as f:
        skills = [r for r in csv.DictReader(f) if r["skill_type"] in ("attack", "instant")]
    skills = [{
        "id": s["skill_id"], "name": s["skill_name"], "type": s["skill_type"],
        "tele": float(s["telegraph_duration"]), "danger": s["telegraph_danger"],
        "exec": float(s["execution_time"]), "rec": float(s["recovery_time"]),
        "mult": float(s["damage_multiplier"]), "element": s["element"],
        "parry": s["can_parry"].lower() == "true", "cd": float(s["cooldown"]),
        "punish": s["is_punishable"].lower() == "true",
    } for s in skills]

    combos = []
    for g in sdb.get_combos():
        steps = []
        for sid in g.skill_sequence:
            s = sdb.get_skill(sid)
            if not s:
                continue
            dur = s.execution_time
            steps.append({"type": s.skill_type, "name": s.skill_name, "dur": dur,
                          "parry": s.can_parry, "mult": s.damage_multiplier})
        combos.append({"id": g.group_id, "name": g.group_name, "tele": g.telegraph_duration,
                       "danger": g.telegraph_danger, "cd": g.cooldown, "steps": steps})

    total_usage = collections.Counter()
    for c in usage.values():
        total_usage.update(c)

    return {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "N": num_battles, "aiSkill": ai_skill,
        "counts": {"characters": len(chars), "monsters": len(bosses),
                   "skills": len(sdb.skills), "groups": len(sdb.groups)},
        "chars": chars, "bosses": bosses,
        "charNames": {c: db.get_character(c).character_name for c in chars},
        "bossNames": {b: db.get_monster(b).monster_name for b in bosses},
        "trees": trees, "matrix": matrix,
        "usage": dict(total_usage.most_common()),
        "skills": skills,
        "combos": combos,
    }


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    print(f"[report] simulating {n} battles per boss x character ...")
    data = collect(n)
    with open(TEMPLATE, encoding="utf-8") as f:
        html = f.read()
    html = html.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[report] wrote {OUTPUT}")


if __name__ == "__main__":
    main()
