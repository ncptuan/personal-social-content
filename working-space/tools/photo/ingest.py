#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.12.*"
# dependencies = ["pillow==11.3.0", "pillow-heif==1.1.0", "numpy==2.2.6"]
# ///
"""Lượt A: nhập ảnh và clip của một chuyến. Đo từng ảnh, làm bản xem 1600px, gom ảnh gần giống, xếp bảng 25 ô.

Clip được đại diện bằng một lưới khung hình trích đều từ đầu tới cuối (4 khung, hoặc 9 khung nếu dài hơn 30 giây). Mã ảnh bắt đầu
bằng p, mã clip bằng v. Clip dài hơn 4 giây có thêm strips/<mã>.jpg: khung dày, ghi rõ giây, để chọn khúc. Cần ffmpeg.

    uv run --script ingest.py da-lat-2026                    lấy từ R2 (trips/da-lat-2026/)
    uv run --script ingest.py da-lat-2026 --src ~/Anh/DaLat  lấy từ thư mục trên máy, không đụng R2

Kết quả nằm ngoài repo, ở $TRIP_WORK/<chuyến> (mặc định /tmp/trip-photos): photos.json, notes.txt, previews/, strips/, sheets/.
Ảnh gốc tải theo đợt rồi xoá ngay, để máy GitHub không đầy ổ. Bản xem được cất lên R2 (work/<chuyến>/), nên lần sau
chỉ tải ảnh mới. Không ảnh nào bị loại: ảnh mờ hay gần giống chỉ bị xếp hạng thấp hơn. Trên R2, trips/ chỉ đọc.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path, PurePosixPath

import numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()
R2 = Path(__file__).resolve().parents[1] / "ci/r2.sh"
PHOTO, VIDEO = {".jpg", ".jpeg", ".heic", ".heif", ".png"}, {".mov", ".mp4", ".m4v"}
LONG, CELL, PER_ROW, PER_SHEET, BATCH, BATCH_BYTES = 1600, 312, 5, 25, 40, 2_000_000_000
FAV = "yeu-thich"
STRIP_FROM, STRIP_MOST, STRIP_LEAST, STRIP_STEP, STRIP_ROW, STRIP_TALL = 4.1, 60, 8, 1.5, 10, 300   # dải khung: clip dài hơn Live Photo, 8 đến 60 khung, thường cách nhau 1,5 giây
SMALL_CLIP, SMALL_PHOTO = 720, 1600   # cạnh ngắn của clip, cạnh dài của ảnh: dưới mức này là bản nhỏ, thường là bản xem trước chứ không phải bản gốc


def r2(*args: str, quiet: bool = True) -> str:
    done = subprocess.run(["sh", str(R2), *args], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"R2 {args[0]} lỗi: {done.stderr[-400:]}")
    return done.stdout


def listing(trip: str, src: Path | None) -> list[dict]:
    if src:
        return [{"Path": f.relative_to(src).as_posix(), "Size": f.stat().st_size} for f in sorted(src.rglob("*")) if f.is_file()]
    try:
        return json.loads(r2("json", f"trips/{trip}") or "[]")
    except SystemExit as exc:
        if "directory not found" in str(exc):   # bạn đã xoá ảnh gốc trên R2, hoặc gõ sai tên
            return []
        raise


def choose(files: list[dict]) -> tuple[list[dict], list[dict]]:
    """Ảnh cần nhập và file bỏ qua kèm lý do. Ảnh chép thêm vào yeu-thich/ thì gộp với bản chính."""
    photos, skipped = {}, []
    for f in sorted(files, key=lambda f: f["Path"]):
        path = PurePosixPath(f["Path"])
        if path.name.startswith(".") or path.name == "notes.txt":
            continue
        if path.suffix.lower() not in PHOTO | VIDEO:
            skipped.append({"file": f["Path"], "why": "RAW, để dành cho bước chỉnh" if path.suffix.lower() == ".raf" else "không phải ảnh hay clip"})
            continue
        key, fav = (path.name.lower(), f["Size"]), FAV in path.parts[:-1]
        if key in photos:
            photos[key]["fav"] |= fav
            skipped.append({"file": f["Path"], "why": f"trùng với {photos[key]['file']}"})
        else:
            photos[key] = {"file": f["Path"], "size": f["Size"], "fav": fav}
    return list(photos.values()), skipped


def look(im: Image.Image) -> dict:
    """Số đo của một ảnh đã xoay đúng chiều."""
    w, h = im.size
    g = np.asarray(im.convert("L").resize((1024, max(1, round(1024 * h / w))), Image.BILINEAR), dtype=np.float32)
    lap = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    tiles = [t.var() for row in np.array_split(lap, 4) for t in np.array_split(row, 4, axis=1)]   # ô nét nhất: nền xoá phông không bị coi là mờ
    d = np.asarray(im.convert("L").resize((9, 8), Image.BILINEAR), dtype=np.int16)
    bits = (d[:, 1:] > d[:, :-1]).flatten()
    return {"sharp": round(float(max(tiles)), 1), "light": round(float(g.mean())), "burnt": round(float((g > 252).mean()) * 100, 1),
            "black": round(float((g < 4).mean()) * 100, 1), "hash": f"{int(''.join('1' if b else '0' for b in bits), 2):016x}"}


def strip(source: str, secs: float, out: str, times: list[float] | None = None) -> None:
    """Dải khung dày của một clip dài, mỗi khung ghi giây của nó. Lưới 9 khung quá thưa để biết khúc nào dùng được. `times`: chỉ những giây này."""
    step, font, cells = max(min(STRIP_STEP, secs / STRIP_LEAST), secs / STRIP_MOST), ImageFont.load_default(size=20), []
    for at in times or [n * step for n in range(int((secs - 0.2) / step) + 1)]:
        got = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{at:.2f}", "-i", source, "-frames:v", "1", "-vf", f"scale=-2:{STRIP_TALL}", "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", "4", "-"],
                             capture_output=True, check=True).stdout
        if got:
            im = Image.open(io.BytesIO(got)).convert("RGB")
            ImageDraw.Draw(im).text((5, 3), f"{at:.1f}", fill="#ffd84d", font=font, stroke_width=3, stroke_fill="#000")
            cells.append(im)
    per = STRIP_ROW if cells[0].width < cells[0].height else STRIP_ROW // 2
    page = Image.new("RGB", (per * (cells[0].width + 4), -(-len(cells) // per) * (STRIP_TALL + 4)), "#111")
    for n, im in enumerate(cells):
        page.paste(im, (n % per * (im.width + 4), n // per * (STRIP_TALL + 4)))
    page.save(out, quality=84)


def measure_clip(source: str, preview: str) -> dict:
    asked = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", source], capture_output=True, text=True, check=True)
    info = json.loads(asked.stdout)
    video, tags = next(s for s in info["streams"] if s["codec_type"] == "video"), {k.lower(): v for k, v in info["format"].get("tags", {}).items()}
    secs = float(info["format"]["duration"])
    side = 3 if secs > 30 else 2
    frames = []
    for n in range(side * side):
        out = f"{preview}.{n}.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{secs * (n + 0.5) / (side * side):.2f}", "-i", source, "-frames:v", "1", "-vf", "scale='min(1200,iw)':-2", "-q:v", "3", out],
                       capture_output=True, check=True)
        with Image.open(out) as im:
            frames.append(im.convert("RGB"))
    w, h = frames[0].size   # ffmpeg đã xoay đúng chiều
    seen = [look(f) for f in frames]
    cell = round(LONG / side / max(w, h) * w) - 4, round(LONG / side / max(w, h) * h) - 4
    grid = Image.new("RGB", ((cell[0] + 4) * side, (cell[1] + 4) * side), "#111")
    for n, f in enumerate(frames):
        grid.paste(f.resize(cell, Image.LANCZOS), (n % side * (cell[0] + 4) + 2, n // side * (cell[1] + 4) + 2))
    grid.save(preview, quality=86)
    if secs >= STRIP_FROM:
        strip(source, secs, f"{preview}.dai.jpg")
    taken = str(tags.get("com.apple.quicktime.creationdate", ""))[:19]   # giờ địa phương, cùng kiểu với EXIF của ảnh
    if not taken and tags.get("creation_time"):   # chỉ có giờ UTC: đổi sang giờ Việt Nam
        taken = (datetime.fromisoformat(tags["creation_time"][:19]) + timedelta(hours=7)).isoformat()
    big, small = max(video["width"], video["height"]), min(video["width"], video["height"])
    return {"taken": taken, "camera": tags.get("com.apple.quicktime.model", ""), "gps": any("location" in k for k in tags), "w": big if w >= h else small, "h": small if w >= h else big,
            "secs": round(secs, 1), "sound": any(s["codec_type"] == "audio" for s in info["streams"])} | max(seen, key=lambda s: s["sharp"])


def measure(job: tuple[str, str]) -> dict:
    """Mở một ảnh gốc, ghi bản xem, trả số đo. Ảnh hỏng thì trả lý do chứ không làm dừng cả đợt."""
    source, preview = job
    try:
        if Path(source).suffix.lower() in VIDEO:
            return measure_clip(source, preview)
        with Image.open(source) as im:
            exif = im.getexif()
            sub, icc = exif.get_ifd(0x8769), im.info.get("icc_profile")
            taken = str(sub.get(0x9003) or exif.get(0x0132) or "").strip("\x00 ")
            camera, gps = str(exif.get(0x0110) or "").strip("\x00 "), bool(exif.get_ifd(0x8825))
            im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size
        im.thumbnail((LONG, LONG), Image.LANCZOS)
        if icc:
            try:
                im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"))
            except ImageCms.PyCMSError:
                pass
        im.save(preview, quality=86)   # không kèm EXIF, nên không còn GPS
        try:
            taken = datetime.strptime(taken[:19], "%Y:%m:%d %H:%M:%S").isoformat()
        except ValueError:
            taken = ""
        return {"taken": taken, "camera": camera, "gps": gps, "w": w, "h": h} | look(im)
    except Exception as exc:   # noqa: BLE001
        return {"broken": f"{type(exc).__name__}: {str(exc)[:80]}"}


def batches(files: list[dict]):
    """Từng đợt không quá 40 file và khoảng 2 GB: máy GitHub chỉ có chừng mười mấy GB trống."""
    start, size = 0, 0
    for i, f in enumerate(files):
        if i > start and (i - start >= BATCH or size + f["size"] > BATCH_BYTES):
            yield start, files[start:i]
            start, size = i, 0
        size += f["size"]
    if files:
        yield start, files[start:]


def by_time(photos: list[dict]) -> list[dict]:
    return sorted(photos, key=lambda p: (p["taken"] == "", p["taken"], p["file"]))


def group(photos: list[dict]) -> None:
    """Ảnh chụp liền nhau và giống nhau thành một nhóm; hạng 1 là tấm nét nhất, ít cháy nhất."""
    last, groups = None, []
    for p in by_time(photos):
        if "secs" in p:   # clip đứng riêng, và không cắt đôi một loạt ảnh chụp liền
            groups.insert(-1 if last else len(groups), [p])
            continue
        near = False
        if last and p["taken"] and last["taken"]:
            gap = (datetime.fromisoformat(p["taken"]) - datetime.fromisoformat(last["taken"])).total_seconds()
            far = (int(p["hash"], 16) ^ int(last["hash"], 16)).bit_count()
            near = (gap <= 20 and far <= 14) or (gap <= 180 and far <= 7)
        groups[-1].append(p) if near else groups.append([p])
        last = p
    for n, members in enumerate(groups, 1):
        for rank, p in enumerate(sorted(members, key=lambda p: (-p["sharp"] * (1 - min(p["burnt"], 50) / 100))), 1):
            p |= {"group": n, "rank": rank, "of": len(members)}


def pair_live(photos: list[dict]) -> None:
    """Live Photo của iPhone là một ảnh kèm clip tới 4 giây cùng tên. Clip đó gắn vào ảnh (`motion`), không lên bảng riêng."""
    def stem(p):
        return str(PurePosixPath(p["file"]).with_suffix("")).lower()
    for p in photos:
        p.pop("motion", None), p.pop("live_of", None)
    still = {stem(p): p for p in photos if "secs" not in p}
    for v in photos:
        if v.get("secs", 99) <= 4 and (p := still.get(stem(v))):
            v["live_of"], p["motion"] = p["id"], v["id"]


def sheets(photos: list[dict], work: Path) -> list[list[str]]:
    """Bảng ảnh theo thứ tự mã, không theo giờ: thêm ảnh mới thì các bảng cũ giữ nguyên."""
    out = work / "sheets"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    font, made = ImageFont.load_default(size=19), []
    ordered = sorted((p for p in photos if "live_of" not in p), key=lambda p: int(p["id"][1:]))
    for n in range(0, len(ordered), PER_SHEET):
        part = ordered[n:n + PER_SHEET]
        rows = -(-len(part) // PER_ROW)
        page = Image.new("RGB", (PER_ROW * CELL, rows * CELL), "#111")
        draw = ImageDraw.Draw(page)
        for i, p in enumerate(part):
            x, y = i % PER_ROW * CELL, i // PER_ROW * CELL
            with Image.open(work / "previews" / f"{p['id']}.jpg") as im:
                im.thumbnail((CELL - 6, CELL - 28), Image.LANCZOS)
                page.paste(im, (x + (CELL - im.width) // 2, y + 25 + (CELL - 28 - im.height) // 2))
            label = p["id"] + (f"  VID {int(p['secs']) // 60}:{int(p['secs']) % 60:02d}{' DOC' if p['h'] > p['w'] else ''}" if "secs" in p else "") + ("  NHO" if small(p) else "") + ("  FAV" if p["fav"] else "") + (f"  g{p['group']} {p['rank']}/{p['of']}" if p["of"] > 1 else "")
            draw.text((x + 6, y + 2), label, fill="#ffd84d" if p["fav"] else "#fff", font=font)
        page.save(out / f"sheet-{len(made) + 1:02d}.jpg", quality=88)
        made.append([p["id"] for p in part])
    return made


def small(p: dict) -> bool:
    return min(p["w"], p["h"]) < SMALL_CLIP if "secs" in p else max(p["w"], p["h"]) < SMALL_PHOTO


def dump(data: dict) -> str:
    """Mỗi ảnh một dòng, để git và người đọc được."""
    head = {k: v for k, v in data.items() if k != "photos"}
    rows = ",\n".join(json.dumps(p, ensure_ascii=False) for p in data["photos"])
    return json.dumps(head, ensure_ascii=False)[:-1] + ',\n"photos": [\n' + rows + "\n]}\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trip")
    ap.add_argument("--src", type=Path, help="lấy ảnh từ thư mục này thay cho R2")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9]+([-_][a-z0-9]+)*", a.trip):
        raise SystemExit("Tên chuyến chỉ gồm chữ thường không dấu, số, gạch nối và gạch dưới, ví dụ da-lat-2026")
    work = Path(os.environ.get("TRIP_WORK", "/tmp/trip-photos")) / a.trip
    for d in ("previews", "strips"):
        (work / d).mkdir(parents=True, exist_ok=True)
    files = listing(a.trip, a.src)
    wanted, skipped = choose(files)
    if not a.src and "work/" in r2("ls").splitlines() and f"{a.trip}/" in r2("ls", "work/").splitlines():
        r2("pull", f"work/{a.trip}", str(work))
    old_file = work / "photos.json"
    old = {(p["file"], p["size"]): p for p in json.loads(old_file.read_text(encoding="utf-8"))["photos"]} if old_file.is_file() else {}
    if not wanted and not old:
        raise SystemExit(f"Không thấy ảnh nào trong trips/{a.trip}/ trên R2. Kiểm lại tên thư mục.")
    here_now = {(w["file"], w["size"]) for w in wanted}
    # ảnh gốc đã xoá khỏi R2 vẫn giữ trong catalog, vì bản xem còn; `gone` để bước dựng biết là không lấy được bản gốc
    keep, new = [p | {"gone": True} for k, p in old.items() if k not in here_now and (work / "previews" / f"{p['id']}.jpg").is_file()], []
    for w in wanted:
        was = old.get((w["file"], w["size"]))
        (keep.append({k: v for k, v in was.items() if k != "gone"} | {"fav": w["fav"]}) if was and (work / "previews" / f"{was['id']}.jpg").is_file() else new.append(w))
    print(f"{len(keep) + len(new)} ảnh và clip: {len(keep)} đã có, {len(new)} mới. Bỏ qua {len(skipped)} file.", flush=True)

    fresh = []
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor() as pool:
        for n, part in batches(new):
            here = a.src
            if not here:
                here = Path(tmp) / "goc"
                (Path(tmp) / "ds.txt").write_text("\n".join(p["file"] for p in part) + "\n", encoding="utf-8")
                r2("fetch", f"trips/{a.trip}", str(Path(tmp) / "ds.txt"), str(here))
            jobs = [(str(here / p["file"]), str(Path(tmp) / f"{n + i}.jpg")) for i, p in enumerate(part)]
            for p, job, found in zip(part, jobs, pool.map(measure, jobs)):
                if "broken" in found:
                    skipped.append({"file": p["file"], "why": f"không mở được ({found['broken']})"})
                else:
                    fresh.append(p | found | {"_at": job[1]})
            if not a.src:
                shutil.rmtree(here)
            print(f"  đã đọc {n + len(part)}/{len(new)}", flush=True)
        # mã ảnh cố định: ảnh cũ giữ mã, ảnh mới nối tiếp theo giờ chụp
        top = max([int(p["id"][1:]) for p in old.values()], default=0)
        for i, p in enumerate(by_time(fresh), top + 1):
            p["id"] = f"{'v' if 'secs' in p else 'p'}{i:04d}"
            if Path(f"{p['_at']}.dai.jpg").is_file():
                shutil.move(f"{p['_at']}.dai.jpg", work / "strips" / f"{p['id']}.jpg")
            shutil.move(p.pop("_at"), work / "previews" / f"{p['id']}.jpg")
    photos = [{"id": p["id"]} | {k: v for k, v in p.items() if k != "id"} for p in by_time(keep + fresh)]
    if not photos:
        raise SystemExit("Không mở được ảnh nào")
    group(photos)
    pair_live(photos)
    made = sheets(photos, work)
    old_file.write_text(dump({"trip": a.trip, "sheets": made, "skipped": skipped, "photos": photos}), encoding="utf-8")

    note = next((f["Path"] for f in files if PurePosixPath(f["Path"]).name == "notes.txt"), None)
    if note and a.src:
        shutil.copy(a.src / note, work / "notes.txt")
    elif note:
        r2("get", f"trips/{a.trip}/{note}", str(work / "notes.txt"))
    elif wanted:   # còn ảnh mà không còn ghi chú: bạn đã bỏ nó. Hết cả ảnh thì giữ bản cất ở work/
        (work / "notes.txt").unlink(missing_ok=True)
    if not a.src:
        r2("push", str(work / "previews"), f"work/{a.trip}/previews")
        r2("push", str(work / "strips"), f"work/{a.trip}/strips")
        r2("put", str(old_file), f"work/{a.trip}/photos.json")
        if (work / "notes.txt").is_file():
            r2("put", str(work / "notes.txt"), f"work/{a.trip}/notes.txt")
    broken = sum("không mở được" in s["why"] for s in skipped)
    text = (f"Đã nhập {sum('secs' not in p for p in photos)} ảnh và {sum('secs' in p and 'live_of' not in p for p in photos)} clip ({sum('live_of' in p for p in photos)} Live Photo gắn vào ảnh), {max(p['group'] for p in photos)} nhóm, {len(made)} bảng, {sum(p['fav'] for p in photos)} ảnh yêu thích, "
            f"{'có' if (work / 'notes.txt').is_file() else 'KHÔNG có'} notes.txt" + (f". **{broken} file không mở được**" if broken else ""))
    clips, pics = [p for p in photos if "secs" in p and "live_of" not in p], [p for p in photos if "secs" not in p]
    tiny = sum(map(small, clips)), sum(map(small, pics))
    if any(tiny):
        text += (f"\n**Bản nhỏ:** {tiny[0]}/{len(clips)} clip dưới {SMALL_CLIP}p, {tiny[1]}/{len(pics)} ảnh cạnh dài dưới {SMALL_PHOTO}px. Thường là bản xem trước của iCloud hoặc bản gửi qua chat. "
                 "Còn bản gốc thì đưa lên trước khi làm plan; không còn thì cứ chạy tiếp, máy tự dựng theo cách cho clip nhỏ")
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
