#!/usr/bin/env python3
"""Chọn nội dung kế tiếp để làm, đọc từ bảng plan.md của các chuyến đi.

Lấy dòng đầu tiên có cột Status bắt đầu bằng "⬜". Dòng "⏸ tạm hoãn", "❌ bỏ" và mọi trạng thái khác bị bỏ qua.

    select_episode.py [--planning-file FILE ...] [--episode DL-05] [--root DIR]
In ra một dòng JSON. Mã thoát: 0 chọn được; 2 lỗi; 3 hết nội dung khả dụng."""
import argparse, json, re, sys
from pathlib import Path

AVAILABLE = "⬜"
DEFAULT_CONFIG = "working-space/tools/auto/config.json"
ID_RE = re.compile(r"^[A-Za-z]+-\d+$")


def clean(cell):
    return re.sub(r"[`*]", "", cell).strip()


def parse_table(text):
    """Trả về danh sách dòng {id, title, status} của mọi bảng có cột ID và Status, theo thứ tự xuất hiện."""
    rows, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        cells = [clean(c) for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
        if cells and "ID" in cells and "Status" in cells:
            col_id, col_status = cells.index("ID"), cells.index("Status")
            col_title = next((k for k, c in enumerate(cells) if c.lower().startswith(("câu chuyện", "luận điểm"))), None)
            i += 1
            if i < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i]): i += 1   # dòng ngăn cách |---|
            while i < len(lines) and lines[i].strip().startswith("|"):
                c = [clean(x) for x in lines[i].strip().strip("|").split("|")]
                if len(c) > max(col_id, col_status) and ID_RE.match(c[col_id]):
                    rows.append({"id": c[col_id], "status": c[col_status],
                                 "title": c[col_title] if col_title is not None and len(c) > col_title else ""})
                i += 1
            continue
        i += 1
    return rows


def read_rows(path):
    p = Path(path)
    if not p.is_file(): raise FileNotFoundError(f"không có file planning: {path}")
    return parse_table(p.read_text(encoding="utf-8"))


def config(root):
    return json.loads((Path(root) / DEFAULT_CONFIG).read_text(encoding="utf-8"))


def planning_files(root):
    """Bảng plan của mọi chuyến. Chuyến nào liệt kê trong `uu_tien` thì xét trước, còn lại theo tên."""
    first = config(root).get("uu_tien", [])
    files = (Path(root) / "working-space/trips").glob("*/plan.md")
    return sorted(files, key=lambda f: (first.index(f.parent.name) if f.parent.name in first else len(first), f.parent.name))


def select(planning_files, episode=None):
    """planning_files: danh sách đường dẫn. episode: ép chọn.
    Trả về (mã_thoát, dict_kết_quả_hoặc_thông_báo)."""
    if episode:
        for f in planning_files:
            for r in read_rows(f):
                if r["id"] == episode:
                    return 0, {"id": r["id"], "title": r["title"], "planning_file": str(f), "status_before": r["status"], "forced": True}
        return 2, f"không thấy {episode} trong {', '.join(map(str, planning_files))}"
    for f in planning_files:
        for r in read_rows(f):
            if r["status"].startswith(AVAILABLE):
                return 0, {"id": r["id"], "title": r["title"], "planning_file": str(f), "status_before": r["status"], "forced": False}
    return 3, "hết tập khả dụng (không còn dòng ⬜ trong các file planning)"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--planning-file", action="append"); ap.add_argument("--episode")
    ap.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    root = Path(a.root)
    try:
        if a.planning_file: files = [root / f for f in a.planning_file]
        else:
            files = planning_files(root)
        code, res = select(files, a.episode)
    except (OSError, ValueError, KeyError) as e:
        print(f"lỗi: {e}", file=sys.stderr); return 2
    if code == 0: print(json.dumps(res, ensure_ascii=False))
    else: print(res, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
