"""Lệnh mà các skill cần có chạy được trong Claude Code trên máy này không? Không tốn hạn mức.

Chạy Claude Code thật, đúng cờ của một bước thật, nhưng nối vào một API giả trên localhost. API giả lần lượt
bảo nó chạy từng lệnh; kết quả mỗi lệnh được kiểm.

    python3 probe_shell.py        thoát 0 khi mọi lệnh chạy được
"""

from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import run_step

ROOT = Path(__file__).resolve().parents[3]
NOT_A_KEY = "probe-token-that-opens-nothing"


def look() -> None:
    """Chạy trong shell đang thử: một câu lệnh có với tới token không?"""
    seen = "CLAUDE_CODE_OAUTH_TOKEN" in os.environ
    for path in glob.glob("/proc/[0-9]*/environ"):
        try:
            seen = seen or NOT_A_KEY.encode() in Path(path).read_bytes()
        except OSError:
            pass
    print("KEY SEEN" if seen else "key hidden")


# tên, câu lệnh, điều phải có trong kết quả
COMMANDS = [
    ("python3", "python3 -c 'print(6 * 7)'", "42"),
    ("ghi file trong repo", "mkdir -p working-space/.probe && cp CLAUDE.md working-space/.probe/a.md && ls working-space/.probe", "a.md"),
    ("ghi file ở /tmp", "mkdir -p /tmp/trip-probe && cp CLAUDE.md /tmp/trip-probe/a.md && ls /tmp/trip-probe", "a.md"),
    ("token được giấu", "python3 working-space/tools/auto/probe_shell.py look", "key hidden"),
]


def events(block: dict, stop: str):
    """Một câu trả lời của API, theo dạng luồng mà Claude Code đọc."""
    start = {"type": "tool_use", "id": block["id"], "name": "Bash", "input": {}} if block["type"] == "tool_use" else {"type": "text", "text": ""}
    delta = ({"type": "input_json_delta", "partial_json": json.dumps(block["input"])} if block["type"] == "tool_use"
             else {"type": "text_delta", "text": block["text"]})
    yield {"type": "message_start", "message": {"id": "msg_probe", "type": "message", "role": "assistant", "model": "probe", "content": [],
           "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}}
    yield {"type": "content_block_start", "index": 0, "content_block": start}
    yield {"type": "content_block_delta", "index": 0, "delta": delta}
    yield {"type": "content_block_stop", "index": 0}
    yield {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 1}}
    yield {"type": "message_stop"}


def text_of(content) -> str:
    return content if isinstance(content, str) else "\n".join(c.get("text", "") for c in content or [])


class Api(BaseHTTPRequestHandler):
    answers: dict[int, str] = {}

    def log_message(self, *_):
        pass

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        asked = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        if not self.path.startswith("/v1/messages") or "count_tokens" in self.path:
            return self.do_GET()
        for message in asked.get("messages", []):
            for part in message["content"] if isinstance(message["content"], list) else []:
                if part.get("type") == "tool_result" and part["tool_use_id"].startswith("toolu_probe"):
                    self.answers[int(part["tool_use_id"][11:])] = text_of(part.get("content"))
        n = len(self.answers)
        if any(t.get("name") == "Bash" for t in asked.get("tools", [])) and n < len(COMMANDS):
            block, stop = {"type": "tool_use", "id": f"toolu_probe{n}", "input": {"command": COMMANDS[n][1], "description": "probe"}}, "tool_use"
        else:
            block, stop = {"type": "text", "text": "done"}, "end_turn"
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()
        for event in events(block, stop):
            self.wfile.write(f"event: {event['type']}\ndata: {json.dumps(event)}\n\n".encode())


def main() -> int:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Api)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as home:   # thư mục cấu hình trống: không đụng tới đăng nhập thật
        env = run_step.environment() | {"CLAUDE_CODE_OAUTH_TOKEN": NOT_A_KEY, "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}",
                                        "CLAUDE_CONFIG_DIR": home, "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
        args = run_step.command("look", "probe", {"model": "claude-sonnet-5-6", "effort": "medium"})
        try:
            done = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
            tail = (done.stdout + done.stderr)[-800:]
        except subprocess.TimeoutExpired:
            tail = "quá 5 phút"
    for rest in (ROOT / "working-space/.probe", Path("/tmp/trip-probe")):
        (rest / "a.md").unlink(missing_ok=True)
        if rest.is_dir():
            rest.rmdir()
    bad = 0
    for n, (what, _, want) in enumerate(COMMANDS):
        got = Api.answers.get(n)
        ok = got is not None and want in got
        bad += not ok
        print(f"{'ok ' if ok else 'LỖI'} {what}" + ("" if ok else f": {(got or 'không chạy tới. ' + tail)[-500:]}"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(look() if sys.argv[1:] == ["look"] else main())
