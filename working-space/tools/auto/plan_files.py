"""Từ plan.json (Claude viết) ra plan.md và brief của từng nội dung. Code đặt mã và định dạng, để bảng luôn đọc được bằng máy.

    python3 plan_files.py cong-cu     cộng nhu cầu công cụ ngoài (Kling, Seedance, làm nét…) của mọi chuyến, để chọn gói mà mua
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import select_episode

TODO, DROPPED, HELD = "⬜ chưa làm", "❌ bỏ", "⏸ tạm hoãn"
KINDS = {"carousel": "Carousel kể chuyện", "bo-anh": "Bộ ảnh một ý", "mot-anh": "Một ảnh, một câu", "video": "Video dọc", "thu-nghiem": "Thử nghiệm"}


FRAMES = {"A": "một chuyến đi liền mạch", "B": "đếm danh sách", "C": "đối lập", "D": "một chỗ, một thay đổi"}   # docs/04, mục 9

# Công cụ ngoài mà một video cần, ghi theo việc để đếm được trước khi chọn hãng.
JOBS = {"tao-canh": "Tạo cảnh AI (Kling, Seedance…)", "lam-net": "Làm nét, khử nhiễu (Topaz…)", "nhac": "Kho nhạc trả phí", "giong-doc": "Giọng đọc", "tieng": "Kho tiếng động", "khac": "Khác"}
LEVELS = {"can": "cần", "nen": "nên có"}


def alive(c: dict) -> bool:
    """Bài còn trong kế hoạch: chưa bỏ, chưa tạm hoãn."""
    return c.get("trang_thai") not in ("bo", "hoan")


def trip_dir(root: Path, trip: str) -> Path:
    return root / "working-space/trips" / trip


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def statuses(plan_md: Path) -> dict[str, str]:
    return {r["id"]: r["status"] for r in select_episode.read_rows(plan_md)} if plan_md.is_file() else {}


def prefix(root: Path, trip: str) -> str:
    """da-lat-2026 -> DL. Chuyến khác đã dùng DL thì thành DLB, DLC…"""
    mine = trip_dir(root, trip) / "plan.md"
    if ids := list(statuses(mine)):
        return ids[0].split("-")[0]
    words = [w for w in trip.split("-") if w.isalpha()]
    base = ("".join(w[0] for w in words) if len(words) > 1 else (words or ["trip"])[0][:2]).upper()
    used = {i.split("-")[0] for f in (root / "working-space/trips").glob("*/plan.md") if f != mine for i in statuses(f)}
    return next(p for p in [base, *(base + c for c in "BCDEFGHIJKLMNOPQRSTUVWXYZ")] if p not in used)


def cell(text) -> str:
    return " ".join(str(text).split()).replace("|", "/")


def render(root: Path, trip: str) -> list[str]:
    """Đặt mã cho nội dung mới, viết plan.md và brief.md. Trạng thái bạn đã sửa tay trong bảng được giữ nguyên."""
    folder = trip_dir(root, trip)
    plan, old, pre = load(folder / "plan.json"), statuses(folder / "plan.md"), prefix(root, trip)
    used = [int(i.split("-")[1]) for i in [*old, *(c.get("id", "") for c in plan["noi_dung"])] if re.fullmatch(r"[A-Z]+-\d+", i)]
    top = max(used, default=0)
    for c in plan["noi_dung"]:
        if not c.get("id"):
            top += 1
            c["id"] = f"{pre}-{top:02d}"
    save(folder / "plan.json", plan)
    moments = {m["id"]: m["ten"] for m in load(folder / "moments.json")["khoanh_khac"]}
    out = [f"# Plan: {trip}", "", "> Bảng do máy viết từ `plan.json`. Muốn sửa nội dung: chạy lại workflow và gõ vào ô \"Ý muốn sửa\". "
           "Riêng cột Status sửa tay được: đổi `⬜` thành `❌ bỏ` hoặc `⏸ tạm hoãn` thì máy bỏ qua dòng đó.", "",
           "**Status:** `⬜ chưa làm` → `🎨 đang làm` → `👀 chờ duyệt` → `✅ đã duyệt` → `📤 đã đăng`.", "",
           "| ID | # | Điểm | Câu chuyện | Loại | Khoảnh khắc | Tư liệu | Status | Link |", "|---|---|---|---|---|---|---|---|---|"]
    for n, c in enumerate(plan["noi_dung"], 1):
        now = old.get(c["id"], TODO)
        before = folder / "contents" / c["id"] / "brief.md"   # brief còn dòng này nghĩa là chính plan đã bỏ hay hoãn, không phải chủ kênh sửa tay trong bảng
        if alive(c) and now in (DROPPED, HELD) and before.is_file() and re.search(r"^\*\*(Tạm hoãn|Bỏ):\*\*", before.read_text(encoding="utf-8"), re.M):
            now = TODO
        if c.get("trang_thai") == "bo" and now.startswith(("⬜", "⏸")):
            now = DROPPED
        if c.get("trang_thai") == "hoan" and now.startswith("⬜"):
            now = HELD
        out.append(f"| {c['id']} | {n} | {sum(c['diem'].values())} | {cell(c['ten'])} | {KINDS[c['loai']]} | "
                   f"{cell(', '.join(moments[k] for k in c['khoanh_khac']))} | {len(c['anh'])} | {now} | [brief](contents/{c['id']}/brief.md) |")
        brief(folder, c)
    live = [c for c in plan["noi_dung"] if alive(c)]
    if any("cong_cu" in c for c in live):
        out += ["", "## Công cụ ngoài", "", "Để cân nhắc mua gói. \"Cần\": thiếu thì video hỏng ý. \"Nên có\": vẫn làm được, có thì đẹp hơn.", "", *tool_table(tools(folder, plan), len(live))]
    (folder / "plan.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    return [c["id"] for c in plan["noi_dung"] if alive(c)]


def material(a: dict) -> str:
    """Một dòng tư liệu: mã, khúc giây, vai trò."""
    cuts = ", ".join(f"{x:g}–{y:g}" for x, y in a.get("khuc", []))
    return f"`{a['id']}` " + (f"giây {cuts}: " if cuts else "(phần chuyển động) " if a.get("live") else "") + a.get("vai_tro", "") + (f" **[xoay {a['xoay']} độ]**" if a.get("xoay") else "") + (" **[đặt trong khung, `vien`]**" if a.get("vien") else "")


def tools(folder: Path, plan: dict) -> list[tuple[str, dict]]:
    """(mã video, nhu cầu) của các video còn trong plan, kể cả nhu cầu chỉ lộ ra lúc viết kịch bản."""
    out = []
    for c in filter(alive, plan["noi_dung"]):
        film = folder / "videos" / c.get("id", "-") / "video.json"
        out += [(c["id"], t) for t in [*c.get("cong_cu", []), *(load(film).get("cong_cu", []) if film.is_file() else [])]]
    return out


def tool_table(needs: list[tuple[str, dict]], count: int) -> list[str]:
    """Tần suất từng loại công cụ trên `count` video."""
    out = ["| Công cụ | Video cần | Video nên có | Số cảnh | Số giây | Ở đâu |", "|---|---|---|---|---|---|"]
    for job, name in JOBS.items():
        if mine := [(i, t) for i, t in needs if t["viec"] == job]:
            must = {i for i, t in mine if t["muc"] == "can"}
            nice = {i for i, _ in mine} - must
            out.append(f"| {name} | {len(must)}/{count} | {len(nice)}/{count} | {sum(t['so_canh'] for _, t in mine)} | {sum(t['giay'] for _, t in mine):g} | {', '.join(dict.fromkeys(i for i, _ in mine))} |")
    return out if len(out) > 2 else ["Không video nào cần công cụ ngoài."]


def brief(folder: Path, c: dict) -> None:
    f = folder / "contents" / c["id"] / "brief.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    out = [f"# {c['id']} – {cell(c['ten'])}", "", f"**Ý chính:** {c['y_chinh']}", f"**Cảm xúc để lại:** {c['cam_xuc']}", f"**Định dạng:** {KINDS[c['loai']]}",
           f"**Câu mở (nháp):** {c['cau_mo'].strip() or 'không cần, để hình và nhạc tự kể'}", f"**Điểm:** {sum(c['diem'].values())}/25 ({', '.join(f'{k} {v}' for k, v in c['diem'].items())})", ""]
    if c.get("khung"):
        out += ["## Cách dựng", "", f"- **Dài:** khoảng {c['dai']} giây", f"- **Khung:** {c['khung']}, {FRAMES[c['khung']]}", f"- **Mở:** {c['kieu_mo']}", f"- **Kết:** {c['kieu_ket']}", f"- **Tiếng:** {c['tieng']}", ""]
    if c.get("nhac_goi_y"):
        out += [f"**Vì sao làm bài ảnh:** {c['ly_do_anh']}", f"**Nhạc hoặc trend:** {c['nhac_goi_y']}", ""]
    if c.get("video"):
        out += [f"**Đã dựng:** [{c['video']}](../../videos/{c['video']}/video.json)", ""]
    if c.get("ly_do_bo"):
        out += [f"**{'Tạm hoãn' if c.get('trang_thai') == 'hoan' else 'Bỏ'}:** {c['ly_do_bo']}", ""]
    out += ["## Tư liệu, theo thứ tự" if c["loai"] == "video" else "## Thứ tự ảnh", ""]
    out += [f"{i}. {material(a)}" for i, a in enumerate(c["anh"], 1)]
    for title, items in (("Ảnh dự bị", [f"`{x}`" for x in c.get("du_phong", [])]), ("Cần bạn xác nhận", c.get("can_xac_nhan", [])), ("Lưu ý", c.get("canh_bao", []))):
        if items:
            out += ["", f"## {title}", "", *[f"- {x}" for x in items]]
    if c.get("cong_cu"):
        out += ["", "## Công cụ ngoài", "", *[f"- **{JOBS[t['viec']]}**, {LEVELS[t['muc']]}, {t['so_canh']} cảnh, {t['giay']:g} giây: {t['de_lam_gi']}. Không có thì: {t['thay_the']}" for t in c["cong_cu"]]]
    if c.get("clip_ai"):
        out += ["", "## Clip AI", "", f"{c['clip_ai']} (phải gắn nhãn AI khi đăng)"]
    f.write_text("\n".join(out) + "\n", encoding="utf-8")


def main() -> int:
    if sys.argv[1:] != ["cong-cu"]:
        print(__doc__)
        return 2
    needs, count = [], 0
    for f in sorted((Path(__file__).resolve().parents[3] / "working-space/trips").glob("*/plan.json")):
        plan = load(f)
        needs, count = needs + tools(f.parent, plan), count + sum(map(alive, plan["noi_dung"]))
    print(f"{count} video trong mọi plan\n", *tool_table(needs, count), sep="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
