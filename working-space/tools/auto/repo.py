"""Việc với git và Pull Request, dùng chung cho các workflow."""
from __future__ import annotations

import base64
import os
import subprocess
from pathlib import Path

BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")
SIGN = "🤖 Generated with [Claude Code](https://claude.com/claude-code)"


def say(text: str) -> None:
    print(text, flush=True)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")


def git_env() -> dict:
    """Khoá đẩy code chỉ đi qua biến môi trường của git, không nằm trong .git/config, nơi Claude đọc được."""
    env, token = dict(os.environ), os.environ.get("GH_TOKEN")
    if token and os.environ.get("GITHUB_ACTIONS"):
        key = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        env |= {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader", "GIT_CONFIG_VALUE_0": f"AUTHORIZATION: basic {key}"}
    return env


class Repo:
    def __init__(self, root: Path, remote: bool):
        self.root, self.remote = root, remote

    def git(self, *args: str, ok=(0,)) -> str:
        done = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=self.root, capture_output=True, text=True, env=git_env())
        if done.returncode not in ok:
            raise SystemExit(f"git {args[0]} lỗi: {done.stderr[-400:]}")
        return done.stdout.strip()

    def as_bot(self, *args: str) -> str:
        return self.git("-c", f"user.name={BOT[0]}", "-c", f"user.email={BOT[1]}", *args)

    def must_be_clean(self) -> None:
        if self.git("status", "--porcelain"):
            raise SystemExit("Thư mục đang có thay đổi chưa commit. Chạy trên một bản clone sạch.")

    def tip(self, branch: str) -> str:
        """Đầu nhánh đã có từ lần chạy trước, hoặc chuỗi rỗng."""
        if not self.remote:
            return branch if self.git("branch", "--list", branch) else ""
        if not self.git("ls-remote", "--heads", "origin", f"refs/heads/{branch}"):
            return ""
        self.git("fetch", "-q", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")
        return f"origin/{branch}"

    def open(self, branch: str) -> bool:
        """Sang nhánh. True khi đi tiếp việc dở dang; nhánh đã merge thì coi như chưa có."""
        start, tip = self.git("rev-parse", "HEAD"), self.tip(branch)
        going_on = bool(tip) and self.git("merge-base", tip, start) != self.git("rev-parse", tip)
        self.git("checkout", "-q", "-B", branch, tip if going_on else start)
        if going_on:   # nhánh cũ vẫn dùng công cụ và skill mới nhất
            self.as_bot("merge", "-q", "--no-edit", start)
        return going_on

    def save(self, branch: str, paths: list[str], message: str) -> list[str]:
        """Commit đúng các đường dẫn này. Thứ khác mà bước vừa rồi đụng tới thì trả lại như cũ, và trả về danh sách."""
        self.git("add", "-A", "--", *[p for p in paths if (self.root / p).exists()])
        if self.git("diff", "--cached", "--name-only"):
            self.as_bot("commit", "-q", "-m", message)
        stray = [line.split(maxsplit=1)[1] for line in self.git("status", "--porcelain").splitlines()]
        if stray:
            self.git("checkout", "-q", "HEAD", "--", ".")
            self.git("clean", "-fdq")
        if self.remote:
            self.git("push", "-q", "origin", f"HEAD:refs/heads/{branch}")
        return stray

    def gh(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["gh", *args], cwd=self.root, capture_output=True, text=True)

    def pull_request(self, branch: str, title: str, body: str) -> None:
        body += f"\n\n{SIGN}"
        if not self.remote:
            say(f"\n(không mở PR)\n{title}\n\n{body}")
            return
        there = self.gh("pr", "list", "--head", branch, "--state", "open", "--json", "url", "--jq", ".[0].url").stdout.strip()
        done = (self.gh("pr", "edit", there, "--title", title, "--body", body) if there
                else self.gh("pr", "create", "--base", "main", "--head", branch, "--title", title, "--body", body))
        if done.returncode:
            raise SystemExit(f"không mở được PR: {done.stderr[-300:]}")
        say(f"\nPR: {there or done.stdout.strip()}")
