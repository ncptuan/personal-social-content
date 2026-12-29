#!/usr/bin/env python3
"""Workflow hỏng, bị huỷ hay quá giờ: đẩy phần đang dở lên nhánh auto/... trước khi máy GitHub bị xoá.

Chỉ commit file mới và file sửa trong phạm vi nội dung. File bị xoá không ghi nhận: bước đang chạy có thể
tạm cất một file rồi chưa kịp trả lại.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from repo import Repo, say  # noqa: E402

PATHS = ["working-space/trips"]


def rescue(root: Path, remote: bool = True) -> str:
    """Trả tên nhánh đã cứu, hoặc chuỗi rỗng khi chưa sang nhánh làm việc nào."""
    repo = Repo(root, remote)
    branch = repo.git("branch", "--show-current")
    if not branch.startswith("auto/"):
        return ""
    repo.git("add", "--ignore-removal", "--", *[p for p in PATHS if (root / p).exists()])
    if repo.git("diff", "--cached", "--name-only"):
        repo.as_bot("commit", "-q", "-m", f"{branch}: cứu phần đang dở")
    if remote:
        repo.git("push", "-q", "origin", f"HEAD:refs/heads/{branch}")
    return branch


if __name__ == "__main__":
    saved = rescue(HERE.parents[2])
    say(f"Phần đã làm nằm trên nhánh {saved}" if saved else "Chưa có nhánh làm việc, không có gì để cứu")
