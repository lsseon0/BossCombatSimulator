"""
실시간 전투 시뮬레이터 (로컬 웹 서버)

브라우저에서 보스·캐릭터 스탯과 AI 반응률을 바꾸면 이 서버가 실제 Python 엔진
(BT + FSM 보스, PlayerAI, dt 0.1)으로 그 자리에서 전투를 계산해 돌려주고,
페이지가 바로 재생한다. 바꾼 스탯은 메모리에서만 쓰이고 CSV에는 저장되지 않는다.

실행 (어디서든):
    python tools/live_server.py              # http://127.0.0.1:8765 열림
    python tools/live_server.py --port 9000 --no-browser
    포트가 이미 사용 중이면 다음 빈 포트를 자동으로 사용 (실제 주소는 콘솔에 출력)

API (JSON POST):
    /api/battle   {boss, character, ai, seed?, char_stats?, boss_stats?} -> 프레임 기록 1전
    /api/winrate  {boss, character, ai, n, char_stats?, boss_stats?}    -> n전 승률
"""
import argparse
import contextlib
import io
import json
import os
import random
import socket
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (os.path.join(ROOT, "tools"), ROOT):
    if _p not in sys.path:
        sys.path.insert(0, _p)
os.chdir(ROOT)

from build_viewer import TEMPLATE, Strings, record, build_meta  # noqa: E402
from src.data.stat_loader import get_stat_db  # noqa: E402
from src.combat.combat_simulator import CombatSimulator  # noqa: E402

# Stats the page lets you edit: (field, label, step)
CHAR_FIELDS = [
    ("max_health", "HP", 10), ("defense", "방어력", 1), ("attack_damage", "공격력", 1),
    ("max_stamina", "스태미나", 1), ("stamina_regen", "스태미나 회복/s", 1), ("move_speed", "이동 속도", 1),
    ("iframe_duration", "무적 시간(s)", 0.01), ("dodge_cooldown", "회피 쿨다운(s)", 0.05),
    ("dodge_stamina_cost", "회피 비용", 1), ("parry_window", "패링 창(s)", 0.01),
    ("parry_cooldown", "패링 쿨다운(s)", 0.05), ("parry_stamina_cost", "패링 비용", 1),
    ("attack_stamina_cost", "공격 비용", 1), ("attack_cooldown", "공격 쿨다운(s)", 0.05),
]
BOSS_FIELDS = [
    ("max_health", "HP", 10), ("attack_damage", "공격력", 1), ("defense", "방어력", 1),
    ("move_speed", "이동 속도", 1), ("attack_range", "공격 사거리", 5),
    ("phase2_hp_threshold", "Phase 2 진입 HP 비율", 0.05), ("phase3_hp_threshold", "Phase 3 진입 HP 비율", 0.05),
    ("phase2_damage_mult", "Phase 2 피해 배율", 0.05), ("phase3_damage_mult", "Phase 3 피해 배율", 0.05),
    ("phase3_telegraph_mult", "Phase 3 예고 시간 배율", 0.05),
]

LOCK = threading.Lock()  # the stat DB and the entities' print-capture are process-global
with contextlib.redirect_stdout(io.StringIO()):
    DB = get_stat_db()
SIM = CombatSimulator(verbose=False)


@contextlib.contextmanager
def overridden(character_id, monster_id, char_stats, boss_stats):
    """Apply edited stats to the in-memory DB for one request, then restore them"""
    targets = [(DB.characters[character_id], {f for f, _, _ in CHAR_FIELDS}, char_stats or {}),
               (DB.monsters[monster_id], {f for f, _, _ in BOSS_FIELDS}, boss_stats or {})]
    saved = []
    try:
        for obj, allowed, values in targets:
            for k, v in values.items():
                if k in allowed:
                    saved.append((obj, k, getattr(obj, k)))
                    setattr(obj, k, float(v))
        yield
    finally:
        for obj, k, v in reversed(saved):
            setattr(obj, k, v)


def run_battle(req):
    seed = int(req.get("seed") or random.randrange(1, 2**31))
    with LOCK, overridden(req["character"], req["boss"], req.get("char_stats"), req.get("boss_stats")):
        strings = Strings()
        t0 = time.perf_counter()
        battle = record(req["character"], req["boss"], seed, strings, ai_skill=float(req.get("ai", 0.85)))
        battle["ms"] = round((time.perf_counter() - t0) * 1000)
        battle["seed"] = seed
        battle["strings"] = strings.items
        battle["hpMax"] = {"p": DB.characters[req["character"]].max_health, "b": DB.monsters[req["boss"]].max_health,
                           "st": DB.characters[req["character"]].max_stamina}
        battle["bossMeta"] = {"range": DB.monsters[req["boss"]].attack_range,
                              "p2": DB.monsters[req["boss"]].phase2_hp_threshold,
                              "p3": DB.monsters[req["boss"]].phase3_hp_threshold}
    return battle


def run_winrate(req):
    n = max(1, min(int(req.get("n", 50)), 500))
    ai = float(req.get("ai", 0.85))
    with LOCK, overridden(req["character"], req["boss"], req.get("char_stats"), req.get("boss_stats")):
        random.seed(req.get("seed") or None)
        t0 = time.perf_counter()
        logs = [SIM.simulate_combat(req["character"], req["boss"], ai_skill=ai) for _ in range(n)]
    wins = sum(l.winner == "player" for l in logs)
    losses = sum(l.winner == "boss" for l in logs)
    return {"n": n, "win": wins / n, "loss": losses / n, "timeout": (n - wins - losses) / n,
            "avgTime": sum(l.combat_time for l in logs) / n, "ms": round((time.perf_counter() - t0) * 1000)}


def page_html():
    bosses, chars = DB.list_monsters(), DB.list_characters()
    data = build_meta(DB, bosses, chars)
    data.update({
        "live": True, "strings": [], "battles": [],
        "edit": {"char": CHAR_FIELDS, "boss": BOSS_FIELDS},
        "charStats": {c: {f: getattr(DB.characters[c], f) for f, _, _ in CHAR_FIELDS} for c in chars},
        "bossStats": {b: {f: getattr(DB.monsters[b], f) for f, _, _ in BOSS_FIELDS} for b in bosses},
    })
    with open(TEMPLATE, encoding="utf-8") as f:
        html = f.read()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return html.replace("/*__DATA__*/null", payload)


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, page_html(), "text/html; charset=utf-8")
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        routes = {"/api/battle": run_battle, "/api/winrate": run_winrate}
        fn = routes.get(self.path)
        if not fn:
            return self._send(404, json.dumps({"error": "not found"}))
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            if req.get("boss") not in DB.monsters or req.get("character") not in DB.characters:
                return self._send(400, json.dumps({"error": "unknown boss or character"}))
            self._send(200, json.dumps(fn(req), ensure_ascii=False, separators=(",", ":")))
        except Exception as e:  # report to the page instead of dropping the connection
            self._send(500, json.dumps({"error": f"{type(e).__name__}: {e}"}))

    def log_message(self, fmt, *args):
        sys.stderr.write("  %s\n" % (fmt % args))


class LocalServer(ThreadingHTTPServer):
    # HTTPServer turns on SO_REUSEADDR, which on Windows lets two processes bind the
    # same port without an error. Ask for exclusive use there so a busy port fails.
    allow_reuse_address = os.name != "nt"

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def port_answers(port):
    """True if something already accepts connections (also catches 0.0.0.0 listeners)"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def open_server(port, tries=20):
    """Bind to port, or the next free one; fall back to any port the OS offers"""
    for p in range(port, min(port + tries, 65536)):
        if port_answers(p):
            continue
        try:
            return LocalServer(("127.0.0.1", p), Handler)
        except OSError:  # in use or reserved by the OS
            continue
    return LocalServer(("127.0.0.1", 0), Handler)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765, help="preferred port; the next free one is used if busy")
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    server = open_server(args.port)
    port = server.server_address[1]
    if port != args.port:
        print(f"Port {args.port} is busy, using {port} instead", flush=True)
    url = f"http://127.0.0.1:{port}/"
    print(f"Live simulator: {url}  (Ctrl+C to stop)", flush=True)
    if not args.no_browser:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
