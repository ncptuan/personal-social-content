#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.12.*"
# dependencies = ["pillow==11.3.0", "pillow-heif==1.1.0", "numpy==2.2.6"]
# ///
"""Dựng ảnh đăng của một bài từ post.json: che chỗ riêng tư, chỉnh màu, cắt khung, đặt chữ. Không gọi AI.

    uv run --script make_post.py an-giang AG-01            ghi $TRIP_WORK/<chuyến>/out/AG-01/ (01.jpg…, bang.jpg, xem.html, chu-thich.txt)
    uv run --script make_post.py an-giang --thu p0144 …     so ảnh gốc với mọi kiểu màu: $TRIP_WORK/<chuyến>/out/mau.html

Ảnh nguồn: bản gốc ở $TRIP_WORK/<chuyến>/goc/, không có thì dùng bản xem ở previews/. Kiểu màu của kênh: `mau` trong auto/config.json.
Ghim Python 3.12: numpy 2.2 chạy trên Python 3.14 (bản có sẵn ở máy GitHub) từng làm ảnh tối còn một phần tư.
Người trong ảnh chỉ được chỉnh sáng và màu, không đụng tới mặt hay dáng.
"""
from __future__ import annotations

import base64
import io
import json
import os
import sys
from html import escape as e
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageFont, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W, H, EDGE, DARK, ACCENT = 1080, 1350, 72, "#121314", "#f2b632"
# đậm: độ tương phản · màu: độ rực · xanh: độ rực riêng của lá cây · tối/sáng: màu pha vào vùng tối và vùng sáng · hạt: hạt phim
LOOKS = {
    "phim-dam": {"ten": "Phim đậm", "ta": "tối và đậm, xanh trầm, vùng sáng hơi ấm", "dam": .75, "mau": .95, "xanh": .72, "toi": (-.012, .004, .016), "sang": (.022, .006, -.028), "sang_chung": -.07, "hat": .020},
    "phong-su": {"ten": "Phóng sự", "ta": "màu nhạt, tương phản gắt, lạnh và khô", "dam": .95, "mau": .62, "xanh": .60, "toi": (-.004, .002, .010), "sang": (.004, .004, -.004), "sang_chung": 0, "hat": .026},
    "nang-gat": {"ten": "Nắng gắt", "ta": "sáng, ấm, màu rực như máy phim du lịch", "dam": .50, "mau": 1.14, "xanh": .95, "toi": (.006, .002, -.006), "sang": (.040, .014, -.045), "sang_chung": .06, "hat": .014},
}


def open_photo(work: Path, ident: str) -> Image.Image:
    source = next(iter(sorted((work / "goc").glob(f"{ident}.*"))), work / "previews" / f"{ident}.jpg")
    with Image.open(source) as im:
        icc = im.info.get("icc_profile")
        im = ImageOps.exif_transpose(im).convert("RGB")
    im.thumbnail((3000, 3000), Image.LANCZOS)
    if icc:
        try:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"))
        except ImageCms.PyCMSError:
            pass
    return im


def hide(im: Image.Image, boxes: list) -> Image.Image:
    """Làm nhoè số điện thoại, biển số… Ô tính theo tỉ lệ của ảnh gốc: [trái, trên, rộng, cao]."""
    for x, y, w, h in boxes:
        box = round(x * im.width), round(y * im.height), round((x + w) * im.width), round((y + h) * im.height)
        part = im.crop(box)
        im.paste(part.resize((max(1, part.width // 40), max(1, part.height // 40)), Image.BOX).resize(part.size, Image.BICUBIC), box)
    return im


def luma(a: np.ndarray) -> np.ndarray:
    return a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722


def grade(im: Image.Image, name: str) -> Image.Image:
    """Chỉnh màu, và dừng nếu kết quả tối hay sáng khác hẳn ảnh gốc."""
    out, stats = tone(im, name)
    before, after = float(np.asarray(im.convert("L")).mean()), float(np.asarray(out.convert("L")).mean())
    if not .6 <= (after + 5) / (before + 5) <= 1.7:
        raise SystemExit(f"Màu {name} ra bất thường: độ sáng {before:.0f} thành {after:.0f}; {stats}")
    return out


def tone(im: Image.Image, name: str) -> tuple[Image.Image, str]:
    k = LOOKS[name]
    a = np.asarray(im, dtype=np.float32) / 255
    y = luma(a)
    low, high = np.percentile(y[::4, ::4], (.5, 99.5))
    low, high = min(low, .06), max(high, .95)   # chỉ kéo nhẹ: ảnh đêm vẫn là ảnh đêm
    stats = f"y {y.mean():.3f}..{y.max():.3f}, đen {low:.3f}, trắng {high:.3f}"
    a = np.clip((a - low) / (high - low), 0, 1)
    a = np.clip(a + k["sang_chung"] * 4 * a * (1 - a), 0, 1)
    curve = a * a * (3 - 2 * a)
    a = a + (curve - a) * k["dam"]
    y = luma(a)[..., None]
    green = np.clip((a[..., 1:2] - np.maximum(a[..., 0:1], a[..., 2:3])) * 6, 0, 1)   # chỉ lá cây, không đụng da
    a = y + (a - y) * (k["mau"] * (1 - green) + k["xanh"] * green)
    a = a + np.array(k["toi"], dtype=np.float32) * (1 - y) ** 2 * 2 + np.array(k["sang"], dtype=np.float32) * y ** 2 * 2
    a = .018 + a * .972   # đen không đen tuyệt đối, như phim
    small = np.random.default_rng(7).normal(0, 1, (im.height // 2 + 1, im.width // 2 + 1)).astype(np.float32)
    grain = np.asarray(Image.fromarray(small).resize((im.width, im.height), Image.BICUBIC))[..., None]
    a = a + grain * k["hat"] * (1 - np.abs(2 * y - 1) * .6)
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)), stats


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(HERE / f"fonts/BeVietnamPro-{'ExtraBold' if bold else 'SemiBold'}.ttf", size)


def wrap(text: str, f: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines = []
    for block in text.split("\n"):
        now = ""
        for word in block.split():
            if now and f.getlength(f"{now} {word}") > width:
                lines.append(now)
                now = word
            else:
                now = f"{now} {word}".strip()
        lines.append(now)
    return lines


def fit(text: str, width: int, height: int, top: int) -> tuple[list[str], int]:
    """Cỡ chữ lớn nhất mà vẫn vừa khung."""
    for size in range(top, 39, -2):
        lines = wrap(text, font(size), width)
        if len(lines) <= 4 and len(lines) * size * 1.22 <= height and max(font(size).getlength(x) for x in lines) <= width:
            return lines, size
    raise SystemExit(f"Chữ quá dài, không vừa khung: {text[:60]}")


def slide(im: Image.Image, s: dict, look: str, first: bool) -> Image.Image:
    im = hide(im, s.get("che") or [])
    text, tag, low = (s.get("chu") or "").strip(), (s.get("nhan") or "").strip(), s.get("vi_tri", "duoi") == "duoi"
    if s["kieu"] == "vien":   # giữ trọn khung ảnh, chữ nằm ở dải nền tối
        page = Image.new("RGB", (W, H), DARK)
        room = 380 if text or tag else 0
        im = ImageOps.contain(im, (W, H - room), Image.LANCZOS)
        im = grade(im, look)
        spare = H - im.height
        at = (spare // 2) if not room else (max(0, spare - room) // 2 if low else spare - max(0, spare - room) // 2)
        page.paste(im, ((W - im.width) // 2, at))
        area = (at + im.height, H) if low else (0, at)
    else:
        x, y = s.get("tam") or (.5, .5)
        page = grade(ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(x, y)), look)
        area = (H - 470, H) if low else (0, 470)
        if text or tag:   # nền tối dần dưới chữ
            ramp = np.linspace(0, 1, 640) ** 1.3 * .82
            shade = np.zeros(H, dtype=np.float32)
            shade[-640:] = ramp
            shade = shade if low else shade[::-1]
            page = Image.fromarray((np.asarray(page, dtype=np.float32) * (1 - shade[:, None, None])).astype(np.uint8))
    if not (text or tag):
        return page
    lines, size = fit(text, W - 2 * EDGE, 270, 84 if first else 64) if text else ([], 0)
    tall = len(lines) * size * 1.22 + (52 if tag else 0)
    y = area[0] + (area[1] - area[0] - tall) / 2
    if s["kieu"] != "vien":
        y = H - EDGE - tall if low else EDGE
    draw = ImageDraw.Draw(page)
    if tag:
        draw.text((EDGE, y), tag, font=font(34, False), fill=ACCENT)
        y += 52
    for line in lines:
        draw.text((EDGE, y), line, font=font(size), fill="#fff")
        y += size * 1.22
    return page


def inline(im: Image.Image, side: int = 1080) -> str:
    im = im.copy()
    im.thumbnail((side, side * 1.25))
    out = io.BytesIO()
    im.save(out, "JPEG", quality=82)
    return f"data:image/jpeg;base64,{base64.b64encode(out.getvalue()).decode()}"


CSS = """:root{color-scheme:dark}body{margin:0;background:#17181a;color:#ececea;font:16px/1.55 system-ui,sans-serif}main{max-width:1200px;margin:auto;padding:20px 16px 60px}
.row{display:flex;gap:12px;overflow-x:auto;padding-bottom:10px}figure{margin:0;flex:none;width:min(80vw,380px)}img{width:100%;border-radius:6px;display:block}figcaption{color:#a9a9a4;font-size:.85rem}
pre{white-space:pre-wrap;font:inherit;background:#222427;padding:14px;border-radius:8px}h2{font-size:1.1rem;margin:1.6em 0 .4em}.four figure{width:min(70vw,280px)}"""


def html(title: str, body: str) -> str:
    return (f'<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
            f'<title>{e(title)}</title><style>{CSS}</style><main><h1>{e(title)}</h1>{body}</main></html>')


def captions(post: dict) -> list[tuple[str, str]]:
    tags = " ".join(post["hashtag"])
    return [(name, f"{post['chu_thich'][key]}\n\n{tags}") for key, name in (("instagram", "Instagram"), ("facebook", "Facebook"), ("tiktok", "TikTok"))]


def main() -> int:
    trip, what = sys.argv[1], sys.argv[2]
    work = Path(os.environ.get("TRIP_WORK", "/tmp/trip-photos")) / trip
    if what == "--thu":
        body = "<p>Cùng một ảnh, từ trái sang: ảnh gốc rồi tới từng kiểu. Kéo ngang để xem hết.</p>"
        for ident in sys.argv[3:]:
            im = open_photo(work, ident)
            im.thumbnail((1080, 1080), Image.LANCZOS)
            cells = [("Ảnh gốc", im)] + [(f"{k['ten']}: {k['ta']}", grade(im, n)) for n, k in LOOKS.items()]
            body += f"<h2>{e(ident)}</h2><div class='row four'>" + "".join(f'<figure><img alt="" src="{inline(x, 640)}"><figcaption>{e(t)}</figcaption></figure>' for t, x in cells) + "</div>"
        (work / "out").mkdir(parents=True, exist_ok=True)
        (work / "out/mau.html").write_text(html("Chọn kiểu màu", body), encoding="utf-8")
        print(work / "out/mau.html")
        return 0
    post = json.loads((ROOT / "working-space/trips" / trip / "contents" / what / "post.json").read_text(encoding="utf-8"))
    look = json.loads((ROOT / "working-space/tools/auto/config.json").read_text(encoding="utf-8"))["mau"]
    out = work / "out" / what
    out.mkdir(parents=True, exist_ok=True)
    for f in out.iterdir():   # bản dựng cũ của đúng bài này
        f.unlink()
    pages = [slide(open_photo(work, s["anh"]), s, look, n == 0) for n, s in enumerate(post["slides"])]
    for n, p in enumerate(pages, 1):
        p.save(out / f"{n:02d}.jpg", quality=93, subsampling=0)
    cols = min(4, len(pages))
    board = Image.new("RGB", (cols * 400, -(-len(pages) // cols) * 500), "#444")
    for n, p in enumerate(pages):
        board.paste(p.resize((392, 490), Image.LANCZOS), (n % cols * 400 + 4, n // cols * 500 + 5))
    board.save(out / "bang.jpg", quality=88)
    texts = captions(post)
    (out / "chu-thich.txt").write_text("\n\n".join(f"===== {n} =====\n{t}" for n, t in texts) + "\n", encoding="utf-8")
    body = "<div class=row>" + "".join(f'<figure><img alt="{e(s.get("mo_ta", ""))}" src="{inline(p)}"><figcaption>{n}</figcaption></figure>' for n, (p, s) in enumerate(zip(pages, post["slides"]), 1)) + "</div>"
    body += "".join(f"<h2>{n}</h2><pre>{e(t)}</pre>" for n, t in texts) + (f"<h2>Gợi ý nhạc</h2><p>{e(post['nhac'])}</p>" if post.get("nhac") else "")
    (out / "xem.html").write_text(html(f"{what}: {post['ten']}", body), encoding="utf-8")
    print(f"Đã dựng {len(pages)} ảnh, kiểu màu {look}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
