#!/usr/bin/env python3
"""Cất nhật ký của Claude lên R2 để tra lỗi: bỏ dữ liệu base64 (ảnh), nén gzip, chỉ giữ phần chữ.

    python3 save_logs.py        # trên runner: đọc $RUNNER_TEMP/trip-*, đẩy lên logs/<tập>/<lượt chạy>
"""
import gzip
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

R2 = Path(__file__).resolve().parent / "r2.sh"
# Chuỗi base64 dài liền một mạch: ảnh, chữ ký. Chữ thường không có đoạn nào dài vậy mà không có dấu cách.
BLOB = re.compile(r"[A-Za-z0-9+/]{2000,}={0,2}")


def clean(source: Path, to: Path) -> None:
    to.parent.mkdir(parents=True, exist_ok=True)
    with source.open(encoding="utf-8", errors="replace") as read, gzip.open(to, "wt", encoding="utf-8") as write:
        for line in read:
            write.write(BLOB.sub(lambda m: f"[đã bỏ {len(m[0])} ký tự base64]", line))


def pack(folder: Path, to: Path) -> int:
    files = [f for f in folder.rglob("*") if f.is_file()]
    for f in files:
        clean(f, to / f"{f.relative_to(folder)}.gz")
    return len(files)


def main() -> int:
    if not os.environ.get("R2_BUCKET"):
        print("Chưa có khoá R2, không cất nhật ký")
        return 0
    for folder in sorted(Path(os.environ["RUNNER_TEMP"]).glob("trip-*")):
        with tempfile.TemporaryDirectory() as t:
            if not pack(folder, Path(t)):
                continue
            to = f"logs/{folder.name.removeprefix('trip-')}/{os.environ['GITHUB_RUN_ID']}"
            done = subprocess.run(["sh", str(R2), "push", t, to], capture_output=True)
            print("Đã cất nhật ký" if done.returncode == 0 else "Không cất được nhật ký")
    return 0


if __name__ == "__main__":
    sys.exit(main())
