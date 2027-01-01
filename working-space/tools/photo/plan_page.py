#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.12.*"
# dependencies = ["pillow==11.3.0"]
# ///
"""Trang xem plan tổng: một file HTML có sẵn ảnh nhỏ bên trong, mở được trên điện thoại.

    uv run --script plan_page.py da-lat-2026             ghi $TRIP_WORK/<chuyến>/plan.html
    uv run --script plan_page.py da-lat-2026 --share     đẩy lên R2 (out/<chuyến>/) và chỉ cách mở trong Pull Request
"""
from __future__ import annotations

import base64
import io
import json
import os
import subprocess
import sys
from html import escape as e
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "auto"))
import plan_files  # noqa: E402

CSS = """:root{color-scheme:light dark;--bg:#faf8f4;--card:#fff;--ink:#23201b;--dim:#746c60;--line:#e5dfd4;--mark:#a8541c}
@media(prefers-color-scheme:dark){:root{--bg:#171512;--card:#211e1a;--ink:#efe9df;--dim:#a59c8d;--line:#39342c;--mark:#eb9a5c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}
main{max-width:760px;margin:auto;padding:20px 16px 60px}h1{font-size:1.6rem;margin:.2em 0}h2{font-size:1.15rem;margin:0 0 .3em}
.dim{color:var(--dim);font-size:.9rem}article{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:18px 0}
.strip{display:flex;gap:8px;overflow-x:auto;margin:12px 0;padding-bottom:6px}figure{margin:0;flex:none;width:170px}
figure img{display:block;width:170px;height:170px;object-fit:contain;background:#0002;border-radius:6px}figcaption{font-size:.78rem;color:var(--dim)}
.id{color:var(--mark);font-weight:700}.ask{border-left:3px solid var(--mark);padding-left:10px}.out{opacity:.5}p{margin:.4em 0}"""


def picture(work: Path, ident: str, note: str = "") -> str:
    f = work / "previews" / f"{ident}.jpg"
    if not f.is_file():
        return ""
    with Image.open(f) as im:
        im.thumbnail((440, 440))
        out = io.BytesIO()
        im.convert("RGB").save(out, "JPEG", quality=74)
    data = base64.b64encode(out.getvalue()).decode()
    return f'<figure><img alt="" src="data:image/jpeg;base64,{data}"><figcaption>{e(ident)} {e(note)}</figcaption></figure>'


def build(trip: str, work: Path) -> str:
    folder = ROOT / "working-space/trips" / trip
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    ideas = json.loads((folder / "ideas.json").read_text(encoding="utf-8"))
    status = plan_files.statuses(folder / "plan.md")
    out = [f"<h1>Plan: {e(trip)}</h1>"]
    live = [c for c in plan["noi_dung"] if plan_files.alive(c)]
    out.append(f'<p class="dim">{len(live)} nội dung, theo thứ tự đề xuất đăng. Muốn sửa: chạy lại workflow, gõ vào ô “Ý muốn sửa”, ví dụ '
               f'“bỏ {e(live[0]["id"]) if live else "XX-01"}, bài 5 thêm ảnh con mèo”. Ưng rồi thì merge Pull Request.</p>')
    for c in plan["noi_dung"]:
        gone = not plan_files.alive(c)
        out.append(f'<article{" class=out" if gone else ""}><h2><span class="id">{e(c["id"])}</span> {e(c["ten"])}</h2>'
                   f'<p class="dim">{e(plan_files.KINDS[c["loai"]])} · {sum(c["diem"].values())}/25 · {e(status.get(c["id"], ""))}</p>'
                   + (f'<p class="dim">{c["dai"]} giây · khung {e(c["khung"])}, {e(plan_files.FRAMES[c["khung"]])} · mở: {e(c["kieu_mo"])} · kết: {e(c["kieu_ket"])}</p>' if c.get("khung") else "")
                   + f'<p>{e(c["y_chinh"])}</p>' + (f'<p>“{e(c["cau_mo"])}”</p>' if c["cau_mo"].strip() else "")
                   + f'<div class="strip">{"".join(picture(work, a["id"], plan_files.material(a).split("` ", 1)[1]) for a in c["anh"])}</div>')
        for t in c.get("cong_cu", []):
            out.append(f'<p class="dim">Công cụ ngoài ({e(plan_files.LEVELS[t["muc"]])}): {e(plan_files.JOBS[t["viec"]])}. {e(t["de_lam_gi"])}</p>')
        for ask in c.get("can_xac_nhan", []):
            out.append(f'<p class="ask">Cần bạn xác nhận: {e(ask)}</p>')
        for warn in c.get("canh_bao", []):
            out.append(f'<p class="ask">Lưu ý: {e(warn)}</p>')
        out.append("</article>")
    spare = [i for i in ideas["y"] if i["quyet"] == "du-bi"]
    if spare:
        out.append("<h2>Suýt được chọn</h2>")
        for i in spare:
            out.append(f'<article><h2>{e(i["ten"])}</h2><p class="dim">{sum(i["diem"].values())}/25 · {e(i["ly_do"])}</p>'
                       f'<div class="strip">{"".join(picture(work, a) for a in i["anh"][:4])}</div></article>')
    if missed := plan.get("yeu_thich_bo", {}):
        out.append("<h2>Ảnh yêu thích chưa dùng</h2><div class=strip>" + "".join(picture(work, k, v) for k, v in missed.items()) + "</div>")
    return (f'<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex"><title>Plan {e(trip)}</title><style>{CSS}</style><main>{"".join(out)}</main></html>')


def main() -> int:
    trip = sys.argv[1]
    work = Path(os.environ.get("TRIP_WORK", "/tmp/trip-photos")) / trip
    page = work / "plan.html"
    page.write_text(build(trip, work), encoding="utf-8")
    print(f"Trang plan: {page} ({page.stat().st_size / 1e6:.1f} MB)")
    if "--share" in sys.argv:
        r2 = ["sh", str(HERE.parent / "ci/r2.sh")]
        subprocess.run([*r2, "put", str(page), f"out/{trip}/plan.html"], check=True, capture_output=True)
        branch = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()
        if os.environ.get("PRIVATE") == "true":
            link = subprocess.run([*r2, "link", f"out/{trip}/plan.html"], check=True, capture_output=True, text=True).stdout.strip()
            # link là chìa khoá xem ảnh riêng, nên chỉ nằm trong PR của repo private, không in ra log
            body = f"[Xem plan có ảnh]({link}) (link sống 7 ngày; hết hạn thì chạy lại workflow là có link mới)"
        else:   # ai cũng đọc được PR này
            body = (f"Trang xem plan có ảnh đã nằm trên R2. Repo đang public nên không để link ở đây. Mở trên máy bạn:\n\n"
                    f"```sh\nsh working-space/tools/ci/r2.sh plan {trip}\n```\n\nLệnh cũng in một link sống 7 ngày để mở trên điện thoại.")
        subprocess.run(["gh", "pr", "comment", branch, "--body", body], cwd=ROOT, check=True, capture_output=True)
        print("Đã ghi cách mở trang plan vào Pull Request")
    return 0


if __name__ == "__main__":
    sys.exit(main())
