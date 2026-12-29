#!/usr/bin/env python3
"""Chạy một bước bằng một phiên `claude -p` mới.

Thứ in ra đây nằm trong log GitHub, nên không in lời của Claude. Nhật ký đầy đủ ghi vào file riêng.

    run_step.py plan da-lat-2026        in lời giao việc, để tự chạy bước đó bằng tay
    run_step.py look da-lat-2026 03
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = {k: v for k, v in json.loads((HERE / "steps.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
# Chỉ những biến này tới được Claude. Khoá R2, GitHub thì không.
KEEP_ENV = re.compile(r"^(PATH|HOME|USER|LOGNAME|SHELL|LANG|LC_.*|TERM|TMPDIR|TZ|CI|UV_.*|PLAYWRIGHT_.*|TRIP_WORK|CLAUDE_CODE_OAUTH_TOKEN)$")
BASE_TOOLS = ["Read", "Write", "Edit", "Glob", "Grep", "Skill", "TodoWrite"] + [
    f"Bash({c} *)" for c in ("python3", "uv run", "ls", "cat", "head", "tail", "wc", "grep", "sort", "diff", "mkdir", "cp", "find", "sed -n", "git diff", "git status")]
WEB_TOOLS = ["WebSearch", "WebFetch"]
WORK = Path(os.environ.get("TRIP_WORK", "/tmp/trip-photos"))   # ảnh nằm ngoài repo, để không bao giờ lọt vào git
DENY = ["Agent", "Task", "AskUserQuestion"] + [f"Bash({c} *)" for c in (
    "git push", "git commit", "git checkout", "git reset", "gh", "curl", "sudo", "env", "printenv", "rm -rf")] + [
    f"{tool}(/{path})" for tool in ("Edit", "Write") for path in (".github/**", ".claude/**", ".agents/**", "working-space/rules/**", "working-space/tools/auto/**", "working-space/tools/ci/**")]
KINDS = [
    ("quota", re.compile(r"usage limit|rate.?limit|quota|credit balance|limit reached|hit your .*limit|too many requests|\b429\b", re.I)),
    ("auth", re.compile(r"unauthori[sz]ed|authentication|invalid (api key|token|credentials)|oauth token|/login|\b401\b", re.I)),
    ("transient", re.compile(r"overloaded|timed? ?out|econnreset|enotfound|network|socket|\b50[0234]\b|\b529\b", re.I)),
]
RULES = """AUTO_WORKFLOW=1. Không có ai trả lời bạn. Làm theo mục "Chế độ chạy không giám sát" trong CLAUDE.md.
Làm đúng một bước này bằng skill `{skill}` rồi dừng. Không làm sang bước khác, không commit.
"""


class StepFailed(Exception):
    def __init__(self, kind: str, message: str):
        super().__init__(message)
        self.kind = kind


def prompt(step: str, ident: str, part: str = "", note: str = "") -> str:
    spec = STEPS[step]
    task = spec["task"]
    for k, v in {"{ID}": ident, "{TRIP}": f"working-space/trips/{ident}", "{ANH}": str(WORK / ident), "{NN}": part, "{NGAY}": date.today().isoformat()}.items():
        task = task.replace(k, v)
    return RULES.format(skill=spec["skill"]) + "\n" + task + (f"\n\n{note}" if note else "")


def command(step: str, text: str, claude: dict) -> list[str]:
    spec, own = STEPS[step], claude.get("rieng", {}).get(step, {})
    tools = BASE_TOOLS + (WEB_TOOLS if spec.get("web") else [])
    return ["claude", "-p", text, "--model", own.get("model", claude["model"]), "--effort", own.get("effort", claude["effort"]),
            "--max-turns", str(spec["max_turns"]), "--permission-mode", "acceptEdits", "--output-format", "stream-json", "--verbose",
            "--add-dir", "/tmp", str(WORK), "--allowedTools", *tools, "--disallowedTools", *DENY, *([] if spec.get("web") else WEB_TOOLS)]


def classify(text: str) -> str:
    return next((kind for kind, pattern in KINDS if pattern.search(text)), "other")


def refused(denials: list[dict]) -> list[str]:
    """Công cụ bị chặn quyền. Chỉ lấy tên chương trình, không lấy cả câu lệnh."""
    names = set()
    for d in denials:
        tool, line = d.get("tool_name", "?"), str((d.get("tool_input") or {}).get("command", "")).split("<<")[0]   # bỏ nội dung heredoc: log này công khai
        programs = [m[1] for part in re.split(r"&&|\|\||[;|\n]", line) if (m := re.match(r"\s*([a-z][a-z0-9_.-]{0,20})(?=\s|$)", part))]
        names.add(f"{tool}({' '.join(dict.fromkeys(programs))[:60]})" if programs else tool)
    return sorted(names)


def outcome(stdout: str, stderr: str, code: int) -> dict:
    result = {}
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("type") == "result":
            result = event
    if result.get("subtype") == "error_max_turns":
        raise StepFailed("other", f"hết {result.get('num_turns')} lượt trước khi xong")
    if code or not result or result.get("is_error"):
        kind = classify(f"{result.get('result') or ''}\n{stderr}"[-3000:])
        raise StepFailed(kind, f"Claude dừng với mã {code}, loại lỗi {kind}")
    return {"turns": result.get("num_turns", 0), "denied": refused(result.get("permission_denials") or [])}


def environment() -> dict:
    env = {k: v for k, v in os.environ.items() if KEEP_ENV.match(k)}
    return env | {"AUTO_WORKFLOW": "1", "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1"}   # khoá không lọt vào lệnh mà Claude chạy


def run(root: Path, step: str, ident: str, claude: dict, transcript: Path, part: str = "", note: str = "") -> dict:
    started = time.time()
    try:
        done = subprocess.run(command(step, prompt(step, ident, part, note), claude), cwd=root, env=environment(),
                              capture_output=True, text=True, timeout=3600, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired as exc:
        raise StepFailed("transient", "quá 60 phút") from exc
    transcript.parent.mkdir(parents=True, exist_ok=True)
    transcript.write_text(done.stdout + "\n" + done.stderr, encoding="utf-8")
    return outcome(done.stdout, done.stderr, done.returncode) | {"secs": round(time.time() - started)}


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in STEPS:
        sys.exit(__doc__ + "\nCác bước: " + ", ".join(STEPS))
    print(prompt(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "NN"))
