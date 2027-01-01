#!/usr/bin/env -S uv run --script
# /// script
# requires-python = "==3.12.*"
# dependencies = ["pillow==11.3.0", "pillow-heif==1.1.0", "numpy==2.2.6", "opencv-python-headless==4.12.0.88", "scipy==1.15.3", "pysilero-vad==3.0.1"]
# ///
"""Dựng video dọc 1080×1920 từ video.json: clip thật, nhạc cắt theo phách, chữ động, tiếng nhiều lớp. Không gọi AI.

    uv run --script make_video.py an-giang V01            ghi $TRIP_WORK/<chuyến>/out/V01/V01.mp4 và bang.jpg
    uv run --script make_video.py an-giang V01 --kling    chỉ xuất ảnh đầu, ảnh cuối và câu lệnh để tạo cảnh Kling
    uv run --script make_video.py an-giang V01 --tieng    chỉ trộn tiếng, để thử nhạc và tiếng nền cho nhanh
    uv run --script make_video.py an-giang AG-20 --bia    chỉ làm lại ảnh bìa bia-1.jpg… (dựng cả video cũng làm luôn)
    uv run --script make_video.py an-giang v0109 --yen    tìm khoảng không có người nói trong clip v0109, để lấy tiếng nền
    uv run --script make_video.py an-giang AG-20 --soi    chuẩn bị cho Claude viết kịch bản AG-20: strips/, khuc/ và yen.txt

Nguồn: $TRIP_WORK/<chuyến>/goc/<mã>.<đuôi>. Cảnh Kling tải về đặt ở $TRIP_WORK/<chuyến>/kling/<video>/<tên>.mp4.
Nhạc đặt ở $TRIP_WORK/nhac/<file>. Chưa có cảnh Kling thì ảnh gốc được cho chuyển động tạm, và máy ghi rõ cảnh nào còn thiếu.
Cách ghi video.json: working-space/docs/02-quy-trinh-video.md
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps
from pillow_heif import register_heif_opener
from pysilero_vad import SileroVoiceActivityDetector
from scipy.signal import butter, resample_poly, sosfilt

register_heif_opener()
ROOT = Path(__file__).resolve().parents[3]
FONT = ROOT / "working-space/tools/photo/fonts/BeVietnamPro-ExtraBold.ttf"
PLAIN, SERIF = FONT.with_name("BeVietnamPro-SemiBold.ttf"), FONT.with_name("Lora.ttf")
W, H, FPS, RATE = 1080, 1920, 30, 48000
YELLOW, WHITE, CREAM = (255, 214, 51), (255, 255, 255), (246, 239, 224)
GRADE = "curves=master='0/.01 .12/.105 .5/.53 .82/.87 1/.985',vibrance=intensity=.28,colorbalance=rs=-.03:bs=.035:rm=.025:bm=-.03:rh=.03:bh=-.035,unsharp=5:5:.35"
DEEP = "huesaturation=hue=12:saturation=-.26:colors=y+g,curves=master='0/0 .10/.06 .25/.20 .5/.505 .75/.80 .9/.93 1/.985',vibrance=intensity=.16,colorbalance=rs=.01:gs=-.012:bs=.055:rm=.03:bm=-.02:rh=.04:bh=-.05,unsharp=5:5:.3"
LOOKS = {"phim": (GRADE, .40), "sau": (DEEP, .34)}   # `mau` của video: bộ màu, độ sáng giữa khung
DARK = 78   # độ sáng trung bình 0–255; AG-20 và V01c đều trên 85, cảnh đêm bị chê u ám ở AG-18 là 60–68
TURN = {90: "transpose=1,", -90: "transpose=2,", 180: "hflip,vflip,"}   # `xoay`: độ, theo chiều kim đồng hồ
SMALL = 720   # cạnh ngắn dưới mức này là clip nhỏ: tự khử vỡ khối trước khi phóng, rồi thêm nét và hạt mịn
OLD_GRADE = "eq=contrast=1.07:saturation=1.20:gamma=1.05,colorbalance=rm=.02:bm=-.02"


def run(cmd: list, **k) -> subprocess.CompletedProcess:
    done = subprocess.run([str(c) for c in cmd], capture_output=True, **k)
    if done.returncode:
        raise SystemExit(f"{cmd[0]} lỗi: {done.stderr.decode(errors='replace')[-600:]}")
    return done


def source(work: Path, ident: str) -> Path:
    found = sorted((work / "goc").glob(f"{ident}.*"))
    if not found:
        raise SystemExit(f"Thiếu file gốc của {ident} trong {work / 'goc'}")
    return found[0]


def photo(work: Path, ident: str) -> np.ndarray:
    with Image.open(source(work, ident)) as im:
        return np.asarray(ImageOps.exif_transpose(im).convert("RGB"))


def align(b: np.ndarray, a: np.ndarray) -> np.ndarray:
    """Nắn ảnh b cho trùng khung với ảnh a, để hai lúc của cùng một nơi biến qua nhau mà cảnh không nhảy."""
    side = 2400 / max(a.shape)
    light = cv2.createCLAHE(3, (8, 8))
    gray = [light.apply(cv2.cvtColor(cv2.resize(x, None, fx=side, fy=side, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)) for x in (b, a)]
    sift = cv2.SIFT_create(8000)
    (kb, db), (ka, da) = (sift.detectAndCompute(g, None) for g in gray)
    pairs = [x for x, y in cv2.BFMatcher().knnMatch(db, da, k=2) if x.distance < .75 * y.distance]
    if len(pairs) < 30:
        raise SystemExit("Hai ảnh không đủ giống nhau để căn trùng khung")
    m, ok = cv2.findHomography(np.float32([kb[p.queryIdx].pt for p in pairs]) / side, np.float32([ka[p.trainIdx].pt for p in pairs]) / side, cv2.RANSAC, 4 / side)
    if ok.sum() < 25:
        raise SystemExit("Căn hai ảnh không chắc, chọn cặp khác")
    return cv2.warpPerspective(b, m, (a.shape[1], a.shape[0]), flags=cv2.INTER_LANCZOS4)


def frame_of(im: np.ndarray, box: list) -> np.ndarray:
    """Cắt 9:16. box = [tâm ngang, mép trên, chiều cao], theo tỉ lệ của ảnh."""
    h, w = im.shape[:2]
    tall = box[2] * h
    wide = tall * W / H
    x, y = min(max(box[0] * w - wide / 2, 0), w - wide), min(box[1] * h, h - tall)
    return cv2.resize(im[round(y):round(y + tall), round(x):round(x + wide)], (W, H), interpolation=cv2.INTER_AREA if tall > H else cv2.INTER_CUBIC)


def stills(work: Path, s: dict) -> list[np.ndarray]:
    first = photo(work, s["anh"])
    out = [frame_of(first, s["khung"])]
    if s.get("anh_cuoi"):
        out.append(frame_of(align(photo(work, s["anh_cuoi"]), first), s["khung"]))
    return out


def graded(im: np.ndarray, grade: str) -> np.ndarray:
    raw = run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-i", "-", "-vf", grade, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], input=im.tobytes()).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)


def moving_still(images: list[np.ndarray], s: dict, count: int):
    """Chuyển động tạm khi chưa có cảnh Kling: tiến tới chậm, phần gần máy trôi nhanh hơn phần xa."""
    far, push = s.get("chan_troi", .45) * H, s.get("tien", .16)
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    near = np.clip((gy - far) / (H - far), 0, 1)
    for n in range(count):
        t = n / max(1, count - 1)
        zoom = 1 + push * t * (.35 + near)
        mx, my = (gx - W / 2) / zoom + W / 2, (gy - far) / zoom + far
        im = cv2.remap(images[0], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if len(images) > 1:   # trời đổi từ trên xuống, không mờ chồng đều cả khung
            k = np.clip((t - .25) / .45 * 1.6 - gy / H * .6, 0, 1)[..., None]
            k = k * k * (3 - 2 * k)
            im = im * (1 - k) + cv2.remap(images[1], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * k
        yield np.asarray(im, dtype=np.uint8)


def speeds(s: dict, count: int, extra: int = 0) -> np.ndarray:
    """Tốc độ ở từng khung. `toc_do` = [[phần của cảnh, tốc độ], ...]; giữa hai mốc đổi mượt. `extra` là số khung chạy lố để tan qua cảnh sau."""
    if extra:
        v = speeds(s, count)
        return np.concatenate([v, np.full(extra, v[-1])])
    marks = s.get("toc_do") or [[0, s.get("nhanh", 1)]]
    at, v = np.array(marks, dtype=float).T
    x = np.linspace(0, 1, count)
    n = np.clip(np.searchsorted(at, x, "right") - 1, 0, max(0, len(at) - 2))
    if len(at) == 1:
        return np.full(count, v[0])
    k = np.clip((x - at[n]) / (at[n + 1] - at[n]), 0, 1)
    return v[n] + (v[n + 1] - v[n]) * k * k * (3 - 2 * k)


def clip_frames(path: Path, start: float, speed: np.ndarray, crop: str, grade: str, size: tuple = (W, H)):
    """Đọc clip ở 60 khung/giây (điện thoại quay 59,94 thì lấy thẳng khung gốc, ép lên 60 sẽ lặp khung và khựng). Cảnh chạy nhanh thì gộp nhiều khung nguồn thành một, ra nhoè chuyển động như máy quay thật."""
    fine, (w, h) = 60, size
    ends = np.round(np.cumsum(speed) / FPS * fine, 6)   # làm tròn, không thì 2,9999 thành khung 2 và hình khựng
    begins = np.concatenate([[0], ends[:-1]])
    hw = ["-hwaccel", "videotoolbox"] if sys.platform == "darwin" else []
    rate = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "default=nw=1:nk=1", path]).stdout.decode().split()[0]
    top, low = map(float, rate.split("/"))
    chain = (f"setpts=N/{fine}/TB," if 58 < top / low < 61 else f"fps={fine},") + f"{crop}scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}" + (f",{grade}" if grade else "")
    p = subprocess.Popen(["ffmpeg", "-v", "error", *hw, "-ss", str(start), "-t", str(ends[-1] / fine + .3), "-i", str(path), "-an", "-vf", chain,
                          "-r", str(fine), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last, read = None, 0
    try:
        for a, b in zip(begins, ends):
            first, stop = int(a), max(int(a) + 1, int(a + (b - a) * .7))   # màn trập mở 70% khoảng cách giữa hai khung
            if stop - first < 4:   # gộp ít khung quá thì thành bóng đôi, lấy một khung cho nét
                stop = first + 1
            total, used = None, 0
            while read < stop:
                raw = p.stdout.read(w * h * 3)
                if len(raw) < w * h * 3:
                    break
                last = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
                if read >= first and stop - first > 1:
                    total = last.astype(np.uint16) if total is None else cv2.add(total, last, dtype=cv2.CV_16U)
                    used += 1
                read += 1
            if last is None or read < stop - 4:
                raise SystemExit(f"{path.name} không đủ hình từ giây {start}: cần {ends[-1] / fine:.1f} giây")
            yield cv2.convertScaleAbs(total, alpha=1 / used) if used > 1 else last
    finally:
        p.kill()
        p.stdout.close()
        p.wait()


def steady(small: list[np.ndarray], soft: float) -> list[np.ndarray]:
    """Chống rung. Đo máy quay xê dịch, xoay, phóng to giữa hai khung liền nhau (ảnh xám nhỏ), làm mượt đường đi trong `soft` giây,
    trả về ma trận nắn cho từng khung ở cỡ thật. Phóng to vừa đủ để không hở mép."""
    h, w = small[0].shape
    mid, path = np.array([w / 2, h / 2]), [np.zeros(4)]
    for a, b in zip(small, small[1:]):
        p, m = cv2.goodFeaturesToTrack(a, 500, .01, 7), None
        if p is not None:
            q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=3)
            if ok.sum() >= 20:
                m, _ = cv2.estimateAffinePartial2D(p[ok == 1], q[ok == 1], ransacReprojThreshold=.6)
        move = np.zeros(4) if m is None else np.array([*(m @ [*mid, 1] - mid), np.log(np.hypot(m[0, 0], m[1, 0])), np.arctan2(m[1, 0], m[0, 0])])
        path.append(path[-1] + move)
    path = np.array(path)
    reach = min(len(path) - 1, int(soft * FPS * 3))
    x = np.arange(-reach, reach + 1)
    bell = np.exp(-(x / (soft * FPS)) ** 2 / 2)
    fix = np.stack([np.convolve(np.pad(c, reach, "reflect", reflect_type="odd"), bell / bell.sum(), "valid") for c in path.T], 1) - path
    corner = np.array([[0, 0], [w, 0], [0, h], [w, h]]) - mid
    for _ in range(8):   # hở mép quá 9% thì nắn nhẹ tay lại
        size, turn = np.exp(fix[:, 2]), fix[:, 3]
        back = np.stack([np.cos(turn), np.sin(turn), -np.sin(turn), np.cos(turn)], 1).reshape(-1, 2, 2) / size[:, None, None]
        need = np.abs(np.einsum("nij,nkj->nki", back, corner[None] - fix[:, None, :2]) / mid).max()
        if need <= 1.09:
            break
        fix *= .8
    big = W / w
    out = []
    for dx, dy, grow, turn in fix:
        c, k = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]]) * np.exp(grow) * need, mid * big
        out.append(np.hstack([c, (k + np.array([dx, dy]) * big * need - c @ k)[:, None]]).astype(np.float32))
    return out


def framed(frames, spec: dict):
    """Clip ngang nằm trong khung ở giữa màn hình dọc, không cắt mất hai bên. Nền là chính cảnh đó làm nhoè (`mo`), hoặc một màu `#RRGGBB`."""
    back = spec.get("nen", "mo")
    for im in frames:
        h = im.shape[0]
        if back == "mo":
            wide = round(h * W / H)
            tiny = cv2.resize(im[:, (W - wide) // 2:(W + wide) // 2], (54, 96), interpolation=cv2.INTER_AREA)
            page = cv2.resize(cv2.GaussianBlur(tiny, (0, 0), 5), (W, H), interpolation=cv2.INTER_CUBIC)
        else:
            page = np.full((H, W, 3), [int(back[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
        top = round((H - h) * spec.get("y", .5))
        page[top:top + h] = im
        yield page


def balanced(frames, s: dict):
    """Cân sáng cho các cảnh đều nhau, và dịu mép trên để trời trắng không loá."""
    table = None
    for im in frames:
        if table is None:
            h = im.shape[0]
            shade = 1 - s.get("diu_troi", .16) * np.clip(1 - np.arange(h) / (h * .45), 0, 1) ** 1.3
            shade = np.repeat(np.repeat((shade * 255).astype(np.uint8)[:, None, None], W, 1), 3, 2)
            mid = float(np.median(cv2.cvtColor(im[::8, ::8], cv2.COLOR_RGB2GRAY))) / 255
            g = np.clip(np.log(s.get("sang", s["mau"][1])) / np.log(min(.95, max(.05, mid))), .42 if "sang" in s else .72, 1.2)   # ghi `sang` là cố ý kéo sáng clip tối
            table = (255 * (np.arange(256) / 255) ** g).astype(np.uint8)
        yield cv2.multiply(cv2.LUT(im, table), shade, scale=1 / 255)


def shot(work: Path, name: str, s: dict, count: int, missing: list, extra: int = 0):
    if "clip" in s:
        path, v, inset = source(work, s["clip"]), speeds(s, count, extra), s.get("vien")
        if inset:
            inset = {} if inset is True else inset
            shape = inset.get("ti_le", 4 / 3)
            tall = round(W / shape / 2) * 2
            crop = f"crop=min(iw\\,ih*{shape}):min(ih\\,iw/{shape}):min(max(iw*{inset.get('tam', .5)}-ow/2\\,0)\\,iw-ow):(ih-oh)/2,"
        else:
            x, y, part = s["khung"]
            tall = H
            crop = f"crop=ih*{part}*9/16:ih*{part}:min(max(iw*{x}-ow/2\\,0)\\,iw-ow):ih*{y},"
        size = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path]).stdout.decode().split()[0].split(",")
        weak = min(int(size[0]), int(size[1])) < SMALL
        crop = ("hqdn3d=3:3:9:9," if s.get("khu_nhieu") else "hqdn3d=2:2:4:4," if weak else "") + TURN.get(s.get("xoay"), "") + crop
        k = s.get("am_hon", 0)   # kéo clip ngả xanh về ấm trước khi lên màu chung
        warm = f"colorbalance=rs={.30 * k:.3f}:gs={-.05 * k:.3f}:bs={-.22 * k:.3f}:rm={.30 * k:.3f}:gm={-.05 * k:.3f}:bm={-.20 * k:.3f}:rh={.16 * k:.3f}:bh={-.14 * k:.3f}," if k else ""
        grade = warm + (s["mau"][0] if s["mau"] else OLD_GRADE) + (",unsharp=5:5:.35,noise=alls=6:allf=t" if weak else "")
        frames = clip_frames(path, s["tu"], v, crop, grade, (W, tall))
        if s.get("muot"):
            fix = steady([cv2.cvtColor(im, cv2.COLOR_RGB2GRAY) for im in clip_frames(path, s["tu"], v, crop, "", (360, round(tall / 6) * 2))], s["muot"])
            frames = (cv2.warpAffine(im, m, (W, tall), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for im, m in zip(frames, fix))
        frames = balanced(frames, s) if s["mau"] else frames
        return frames if inset is None or inset is False else framed(frames, inset)
    if "kling" not in s:   # ảnh tĩnh thật: tiến tới rất chậm, cùng màu với clip
        s = {"tien": .06} | s
        images = [graded(im, s["mau"][0]) if s["mau"] else im for im in stills(work, s)]
        return balanced(moving_still(images, s, count + extra), s) if s["mau"] else moving_still(images, s, count + extra)
    made = work / "kling" / name / f"{s['kling']}.mp4"
    if made.is_file():
        long = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", made]).stdout)
        start = s.get("tu", 0)
        return clip_frames(made, start, np.full(count + extra, max(.5, (long - start - .05) * FPS / (count + extra))), "", "")   # dùng trọn cảnh, co giãn cho vừa
    missing.append(s["kling"])
    return moving_still(stills(work, s), s, count + extra)


def covers(work: Path, name: str, data: dict, out: Path) -> None:
    """Ảnh bìa: khung nét nhất trong nửa giây tính từ `tu` (hoặc ảnh tĩnh), cùng màu với video, có chữ đứng yên."""
    for old in out.glob("bia-*.jpg"):
        old.unlink()
    for n, c in enumerate(data.get("bia", []), 1):
        words = Words({"y": .4, "co": 128} | c | {"t": 0}) if c.get("chu") else None   # chữ quá dài thì báo trước khi đọc clip
        frames = shot(work, name, {"tien": 0} | c | {"mau": LOOKS.get(data.get("mau"))}, 15 if "clip" in c else 1, [])
        page = Image.fromarray(max(frames, key=lambda im: cv2.Laplacian(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), cv2.CV_64F).var()))
        if words:
            words.draw(page, 1e6)
        page.save(out / f"bia-{n}.jpg", quality=88)


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, size)


class Words:
    """Chữ bật ra từng từ. *từ* là từ nhấn màu vàng, | là xuống dòng."""

    def __init__(self, c: dict):
        self.at, self.end, self.step = c["t"], c.get("het", 1e9), c.get("nhip", .10)
        rows, lit = [], False
        for line in c["chu"].split("|"):
            row = []
            for w in line.split():
                lit = lit or w.startswith("*")
                row.append((w.replace("*", ""), YELLOW if lit else WHITE))
                lit = lit and not (w.endswith("*") and w != "*")
            rows.append(row)
        plain = [" ".join(w for w, _ in r) for r in rows]
        size = next((n for n in range(c.get("co", 104), 71, -4) if max(map(font(n).getlength, plain)) <= W - 150), 0)
        if not size:
            raise SystemExit(f"Chữ quá dài cho một dòng: {c['chu']}")
        f = font(size)
        space, pad = f.getlength(" "), 40
        y, self.items = c.get("y", .40) * H - len(rows) * size * .59, []
        for r in rows:
            x = (W - sum(f.getlength(w) for w, _ in r) - space * (len(r) - 1)) / 2
            for w, colour in r:
                long = f.getlength(w)
                box = (round(long) + 2 * pad, round(size * 1.35) + 2 * pad)
                dark = Image.new("L", box, 0)
                ImageDraw.Draw(dark).text((pad, pad), w, font=f, fill=255, stroke_width=7)
                tile = Image.new("RGBA", box, (8, 12, 10, 0))
                tile.putalpha(dark.filter(ImageFilter.GaussianBlur(11)))
                ImageDraw.Draw(tile).text((pad, pad), w, font=f, fill=colour)
                self.items.append((tile, x - pad, y - pad))
                x += long + space
            y += size * 1.18

    def draw(self, page: Image.Image, t: float) -> None:
        if not self.at <= t < self.end:
            return
        for n, (tile, x, y) in enumerate(self.items):
            age = t - self.at - n * self.step
            if age < 0:
                break
            k = 1 + .28 * max(0, 1 - age / .13) ** 2
            im = tile if k < 1.004 else tile.resize((round(tile.width * k), round(tile.height * k)), Image.BICUBIC)
            page.paste(im, (round(x - (im.width - tile.width) / 2), round(y - (im.height - tile.height) / 2)), im)


class Title:
    """Chữ yên: hiện dần, đứng yên, rồi tan. `chu` là dòng lớn, `tren` và `nho` là dòng nhỏ ở trên và ở dưới."""

    def __init__(self, c: dict):
        self.at, self.end, self.rise, self.fall = c["t"], c.get("het", 1e9), c.get("hien", .9), c.get("tan", .5)
        big, small, mask = c.get("co", 120), c.get("co_nho", 46), Image.new("L", (W, H), 0)
        y, pen = c.get("y", .66) * H, ImageDraw.Draw(mask)
        for text, size, gap, dy in ((c.get("tren", ""), small, .05, -big * .74 - small * .9), (c.get("chu", ""), big, c.get("gian", .10), 0), (c.get("nho", ""), small, .05, small * 1.75)):
            text, serif = unicodedata.normalize("NFC", text), c.get("phong") == "chan"
            f = ImageFont.truetype(SERIF if serif else PLAIN, size)
            if serif:
                f.set_variation_by_axes([600])
            long = sum(map(f.getlength, text)) + gap * size * max(0, len(text) - 1)
            if long > W - 130:
                raise SystemExit(f"Chữ quá dài cho một dòng: {text}")
            x = (W - long) / 2
            for letter in text:
                pen.text((x, y + dy), letter, font=f, fill=255, anchor="ls")
                x += f.getlength(letter) + gap * size
        x0, y0, x1, y1 = mask.getbbox()
        self.box = (max(0, x0 - 90), max(0, y0 - 90), min(W, x1 + 90), min(H, y1 + 90))
        self.mask = mask.crop(self.box)
        self.dark = self.mask.filter(ImageFilter.GaussianBlur(15)).point(lambda v: min(255, int(v * 1.35)) * 6 // 10)   # bóng mềm để đọc được trên nước loá
        if c.get("nen"):   # nền sau chữ rối (cành cây, sóng): làm tối nhẹ cả vùng, mép tan dần
            band = Image.new("L", self.mask.size, 0)
            ImageDraw.Draw(band).rounded_rectangle((60, 60, band.width - 60, band.height - 60), 40, fill=int(255 * c["nen"]))
            self.dark = ImageChops.lighter(self.dark, band.filter(ImageFilter.GaussianBlur(28)))

    def draw(self, page: Image.Image, t: float) -> None:
        a = np.clip([(t - self.at) / self.rise, (self.end - t) / self.fall], 0, 1).min()
        if a > 0:
            a = a * a * (3 - 2 * a)
            for colour, mask in (((6, 10, 8), self.dark), (CREAM, self.mask)):
                page.paste(colour, self.box, mask.point(lambda v: int(v * a)))


def clock(page: Image.Image, spec: dict, t: float, long: float) -> None:
    """Đồng hồ chạy từ giờ chụp ảnh đầu tới giờ chụp ảnh cuối."""
    a, b = (int(x[:2]) * 60 + int(x[3:]) for x in (spec["tu"], spec["toi"]))
    k = min(1, max(0, (t / long - .25) / .45))
    now = round(a + (b - a) * k * k * (3 - 2 * k))
    f, text = font(190), f"{now // 60:02d}:{now % 60:02d}"
    long_ = f.getlength("00:00")
    dark = Image.new("L", (W, 330), 0)
    ImageDraw.Draw(dark).text(((W - long_) / 2, 40), text, font=f, fill=190, stroke_width=6)
    y = round(spec.get("y", .20) * H)
    page.paste((8, 12, 10), (0, y), dark.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(page).text(((W - long_) / 2, y + 40), text, font=f, fill=WHITE)


class Behind:
    """Chữ lớn nằm sau hàng cây: chỉ hiện ở phần trời sáng, cây che lên chữ."""

    def __init__(self, c: dict):
        self.at, text = c["t"], c["chu"]
        size = next(n for n in range(c.get("co", 420), 60, -6) if font(n).getlength(text) <= W - 150)
        f, mask = font(size), Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).text((W / 2, c["y"] * H), text, font=f, fill=255, anchor="mm")
        self.mask = np.asarray(mask, np.float32) / 255

    def draw(self, im: np.ndarray, t: float) -> np.ndarray:
        if t < self.at:
            return im
        k = min(1, (t - self.at) / .5)
        k = 1 - (1 - k) ** 3
        move = np.float32([[1, 0, 0], [0, 1, 70 * (1 - k)]])
        light = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), (0, 0), 1.2).astype(np.float32)
        sky = np.clip((light - 105) / 40, 0, 1)
        a = (cv2.warpAffine(self.mask, move, (W, H)) * sky * k)[..., None]
        return (im * (1 - a) + np.array(YELLOW, np.float32) * a).astype(np.uint8)


def pcm(path: Path, start: float, long: float) -> np.ndarray:
    raw = run(["ffmpeg", "-v", "error", "-ss", max(0, start), "-t", long, "-i", path, "-map", "0:a:0", "-ac", 2, "-ar", RATE, "-f", "f32le", "-"]).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def talking(x: np.ndarray) -> list[tuple[float, float]]:
    """Những khoảng máy đoán là có người nói, tính bằng giây trong đoạn tiếng `x`. Chuyện riêng của người trong clip không được lọt vào video."""
    ear, x = SileroVoiceActivityDetector(), resample_poly(x.mean(1), 1, RATE // 16000)
    n, x = ear.chunk_samples(), (x / (np.abs(x).max() + 1e-6) * .7 * 32767).astype(np.int16)
    hot = [i * n / 16000 for i in range(len(x) // n) if ear(x[i * n:(i + 1) * n].tobytes()) > .5]
    out = []
    for t in hot:
        if out and t - out[-1][1] < .4:
            out[-1][1] = t + n / 16000
        else:
            out.append([t, t + n / 16000])
    return [(a, b) for a, b in out if b - a > .09]


def tidy(x: np.ndarray, fade_in: float, fade_out: float) -> np.ndarray:
    a, b = min(len(x), int(fade_in * RATE)), min(len(x), int(fade_out * RATE))
    if a:
        x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]
    if b:
        x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]
    return x


def tame(x: np.ndarray) -> np.ndarray:
    """Hạ tiếng va đập chói (bát đũa, cửa, chạm máy) xuống còn cao hơn nền khoảng 14 dB."""
    n = RATE // 100
    if len(x) < 4 * n:
        return x
    part = np.abs(x[:len(x) // n * n]).max(1).reshape(-1, n)
    top, base = part.max(1), float(np.sqrt(np.median((part ** 2).mean(1)))) + 1e-5
    gain = np.minimum(1, base * 5 / np.maximum(top, 1e-6))
    gain = np.minimum.reduce([gain, np.append(gain[1:], 1), np.insert(gain[:-1], 0, 1)])   # hạ trước và nhả sau 10 ms, không nghe tiếng tách
    return x * np.interp(np.arange(len(x)), np.arange(len(gain)) * n + n / 2, gain)[:, None].astype(np.float32)


def put(track: np.ndarray, x: np.ndarray, when: float) -> None:
    a = round(when * RATE)
    x, a = x[max(0, -a):], max(0, a)
    x = x[:max(0, len(track) - a)]
    track[a:a + len(x)] += x


def song(path: Path, m: dict, total: float) -> np.ndarray:
    """Nhạc nền. `doan` = [[giây bắt đầu, số phách], ...] nối nhiều khúc của cùng một bài; hai khúc chồng nhau 60 ms ngay trước phách."""
    parts, out, at = m.get("doan") or [[m["tu"], total / m["phach"]]], np.zeros((int(total * RATE), 2), np.float32), 0.0
    for n, (start, beats) in enumerate(parts):
        lead, long = .06 if n else 0, beats * m["phach"]
        put(out, tidy(pcm(path, start - lead, long + lead), lead, .06), at - lead)
        at += long
    if at < total - .05:
        raise SystemExit(f"Các khúc nhạc dài {at:.1f} giây, video dài {total:.1f} giây")
    return out


def effect(kind: str) -> tuple[np.ndarray, float]:
    """Hiệu ứng tự tạo bằng máy, không dính bản quyền. Trả về tiếng và số giây phải vào sớm hơn mốc."""
    if kind == "dap":     # cú đập trầm
        t = np.arange(int(.9 * RATE)) / RATE
        x = np.sin(2 * np.pi * (42 * t + 1.6 * (1 - np.exp(-t * 22)))) * np.exp(-t * 5) * .8
        return np.stack([x, x], 1).astype(np.float32), 0
    long, peak = .75, .55   # tiếng vút
    n = int(long * RATE)
    t, rng = np.arange(n) / RATE, np.random.default_rng(7)
    env = np.where(t < peak, (t / peak) ** 3, np.exp(-(t - peak) * 16))
    side = []
    for _ in range(2):
        noise = rng.standard_normal(n)
        low, high = (sosfilt(butter(2, band, "band", fs=RATE, output="sos"), noise) for band in ([250, 900], [1200, 5000]))
        k = np.clip(t / peak, 0, 1)
        side.append((low * (1 - k) + high * k) * env * .35)
    return np.stack(side, 1).astype(np.float32), peak


def echoes(shots: list) -> list[str]:
    """Một đoạn tiếng thật nghe lại ở nhiều cảnh thì thành tiếng lắp."""
    used, out = [], []
    for n, s in enumerate(shots, 1):
        src = s.get("tieng") or ({"clip": s["clip"], "tu": s["tu"]} if "clip" in s and s.get("tieng") is not False else None)
        if src:
            a, b = src["tu"], src["tu"] + s["dai"]
            out += [f"TIẾNG LẶP: cảnh {n} phát lại tiếng {src['clip']} của cảnh {m}. Lấy đoạn khác, hoặc `\"tieng\": false` và để nhạc dẫn" for m, c, x, y in used if c == src["clip"] and min(b, y) - max(a, x) > .4][:1]
            used.append((n, src["clip"], a, b))
    return out


def sound(work: Path, shots: list, out: Path, music: dict | None, close: float = 0) -> None:
    """Trộn: tiếng thật (vào sớm, ra muộn hơn hình một chút), nhạc, hiệu ứng. Cảnh Kling và ảnh dùng tiếng nền chỉ định ở `tieng`."""
    total = sum(s["dai"] for s in shots)
    mix, at = np.zeros((int(total * RATE), 2), np.float32), 0.0
    bed = np.zeros_like(mix)

    if music:
        bed = tidy(song(work.parent / "nhac" / music["file"], music, total), music.get("hien", .4), music.get("tat", .5))
        thin = sosfilt(butter(2, 420, "low", fs=RATE, output="sos"), bed, axis=0).astype(np.float32)
    for line in echoes(shots):
        print(line)
    level, veil = np.ones(len(mix), np.float32), np.zeros(len(mix), np.float32)
    for n, s in enumerate(shots):
        src = s.get("tieng") or ({"clip": s["clip"], "tu": s["tu"]} if "clip" in s and s.get("tieng") is not False else None)
        if not src:   # `tieng: false`, hoặc ảnh tĩnh không chỉ định tiếng: im
            src, x = {"clip": "", "tu": 0}, np.zeros((RATE // 10, 2), np.float32)
        lead, tail = .25 if music and n else 0, .35 if music else .15
        lead, tail = min(max(lead, s.get("mo", 0) / 2), src["tu"]), max([tail] + [x.get("mo", 0) for x in shots[n + 1:n + 2]])
        if src["clip"]:
            x = pcm(source(work, src["clip"]), src["tu"] - lead, s["dai"] + lead + tail)
        for a, b in [] if s.get("co_loi") else talking(x):
            print(f"CÓ TIẾNG NÓI ở cảnh {n + 1}: {src['clip']} giây {src['tu'] - lead + a:.1f}–{src['tu'] - lead + b:.1f}. Đổi `tieng`, hoặc ghi `co_loi` nếu cố ý giữ")
        put(mix, tidy(tame(x), lead or .08, tail) * 10 ** (src.get("to", s.get("tieng_to", 0)) / 20), at - lead)
        a, b = round(at * RATE), round((at + s["dai"]) * RATE)
        level[a:b], veil[a:b] = 10 ** (s.get("nhac_to", 0) / 20), 1 if s.get("nhac_duc") else 0
        for e in s.get("am", []):
            x, early = effect(e["loai"])
            put(mix, x * 10 ** (e.get("to", 0) / 20), at + e["t"] - early)
        at += s["dai"]
    mix = sosfilt(butter(2, 28 if music else 90, "high", fs=RATE, output="sos"), mix, axis=0).astype(np.float32)
    if music:
        soft = np.hanning(int(.12 * RATE))
        level, veil = (np.convolve(np.pad(x, len(soft) // 2, "edge"), soft / soft.sum(), "valid")[:len(mix)] for x in (level, veil))
        mix += (bed * (1 - veil[:, None]) + thin * 1.5 * veil[:, None]) * level[:, None] * 10 ** (music.get("to", 0) / 20)
    tidy(mix, 0, close)
    loud = -14 if music else -17
    feed = ["ffmpeg", "-y", "-hide_banner", "-f", "f32le", "-ar", RATE, "-ac", 2, "-i", "-", "-af"]
    heard = run([*feed, "ebur128", "-f", "null", "-"], input=mix.tobytes()).stderr.decode()
    now = float(heard.rsplit("I:", 1)[1].split()[0])   # chỉnh to nhỏ một lần cho cả bài, để chỗ lắng vẫn lắng
    run([*feed, f"volume={min(30, loud - now):.2f}dB,alimiter=limit=0.84:level=false", "-c:a", "pcm_s16le", out], input=mix.tobytes())


def jumps(tiny: list, planned: list[int]) -> list[float]:
    """Giây mà hình nhảy ngoài chỗ cắt đã định, thường do điện thoại đổi ống kính lúc đang quay. `tiny` là mọi khung thu nhỏ 18×32."""
    g = np.stack(tiny).astype(np.float32).reshape(len(tiny), -1)
    d = np.abs(np.diff(g, axis=0)).mean(1)
    z = g - g.mean(1, keepdims=True)
    z /= np.linalg.norm(z, axis=1, keepdims=True) + 1e-6
    c, out = 1 - (z[1:] * z[:-1]).sum(1), []
    for t in range(1, len(c) - 1):
        near = np.r_[max(0, t - 4):t, t + 1:min(len(c), t + 5)]
        usual = [max(floor, np.median(x[near]), .6 * np.sort(x[near])[-2]) for floor, x in ((.004, c), (1.2, d))]
        if d[t] > 7 and c[t] > .035 and c[t] > 2.6 * usual[0] and d[t] > 1.9 * usual[1] and c[t] >= c[near].max() and min(abs(t + 1 - p) for p in planned) > 2:
            out.append((t + 1) / FPS)
    return out


def reused(trip: str, name: str, data: dict) -> list[str]:
    """Những gì đã dùng ở video khác: nhạc, đoạn clip, và kiểu mở, kiểu kết của ba video gần nhất. V01, V01b, V01c tính là một video."""
    def base(n: str) -> str:
        return re.match(r"V\d+|.*", n)[0]

    def pieces(d: dict) -> list:
        beat = (d.get("nhac") or {}).get("phach", 0)
        long = [s["phach"] * beat if "phach" in s else s["dai"] for s in d["canh"]]
        return [(s["clip"], s["tu"], s["tu"] + x * float(speeds(s, 60).mean())) for s, x in zip(d["canh"], long) if "clip" in s]

    others = []
    for f in (ROOT / "working-space/trips").glob("*/videos/*/video.json"):
        if (f.parts[-4], base(f.parts[-2])) != (trip, base(name)):
            others.append((json.loads(f.read_text(encoding="utf-8")), f.parts[-4], f.parts[-2]))
    others.sort(key=lambda o: (o[0].get("ngay", ""), o[2]))
    out, music = [], (data.get("nhac") or {}).get("file")
    for d, where, other in others:
        if music and music == (d.get("nhac") or {}).get("file"):
            out.append(f"nhạc {music} đã dùng ở {where}/{other}")
        if where == trip:
            out += [f"clip {c} giây {max(a, x):.1f}–{min(b, y):.1f} đã dùng ở {other}" for c, a, b in pieces(data) for k, x, y in pieces(d) if c == k and min(b, y) - max(a, x) > .3]
    for d, where, other in others[-3:]:
        out += [f"{label} “{data[key]}” giống {where}/{other}" for key, label in (("kieu_mo", "kiểu mở"), ("kieu_ket", "kiểu kết")) if data.get(key) and data[key] == d.get(key)]
    return list(dict.fromkeys(out))


def for_kling(work: Path, shots: list, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    notes = []
    for s in (s for s in shots if "kling" in s):
        for tag, im in zip(("dau", "cuoi"), stills(work, s)):
            Image.fromarray(im).save(out / f"{s['kling']}-{tag}.png")
        notes.append(f"===== {s['kling']} =====\nẢnh đầu: {s['kling']}-dau.png" + (f"\nẢnh cuối: {s['kling']}-cuoi.png" if s.get("anh_cuoi") else "") +
                     f"\nĐộ dài: 5 giây · Khổ: 9:16 · Tắt tiếng\n\nPrompt:\n{s['lenh']}\n\nNegative prompt:\n{s['tranh']}\n\nTải về, đổi tên thành {s['kling']}.mp4\n")
    (out / "cau-lenh.txt").write_text("\n".join(notes), encoding="utf-8")
    print(f"Ảnh và câu lệnh cho Kling: {out}")


def quiet(work: Path, ident: str, least: float = 3) -> list[str]:
    """Những khoảng từ `least` giây không ai nói trong một clip."""
    x, last, out = pcm(source(work, ident), 0, 36000), 0.0, []
    for a, b in [*talking(x), (len(x) / RATE, 0)]:
        if a - last >= least:
            part = x[int(last * RATE):int(a * RATE)]
            out.append(f"{ident} giây {last:.1f}–{a:.1f} ({a - last:.1f} giây), to {20 * np.log10(np.sqrt((part ** 2).mean()) + 1e-6):.0f} dB")
        last = b
    return out


def prepare(trip: str, work: Path, ident: str) -> None:
    """Thứ Claude cần để viết kịch bản mà không phải tự mở clip: dải khung cả clip, khung mỗi nửa giây của khúc trong plan, khoảng không ai nói."""
    sys.path.insert(0, str(ROOT / "working-space/tools/photo"))
    import ingest
    here = ROOT / "working-space/trips" / trip
    item = next(c for c in json.loads((here / "plan.json").read_text(encoding="utf-8"))["noi_dung"] if c["id"] == ident)
    info = {p["id"]: p for p in json.loads((here / "photos.json").read_text(encoding="utf-8"))["photos"]}
    todo, calm = [], []
    for d in ("strips", "khuc"):
        (work / d).mkdir(parents=True, exist_ok=True)
    for a in [*item["anh"], *({"id": i} for i in item.get("du_phong", []))]:
        clip = info[a["id"]] if "secs" in info[a["id"]] else info.get(info[a["id"]].get("motion"))
        if not clip:
            continue
        path, i = str(source(work, clip["id"])), clip["id"]
        if clip["secs"] >= ingest.STRIP_FROM and not (work / "strips" / f"{i}.jpg").is_file():
            todo.append((path, clip["secs"], str(work / "strips" / f"{i}.jpg")))
        for x, y in a.get("khuc") or ([[0, clip["secs"]]] if clip["secs"] < ingest.STRIP_FROM else []):
            y = min(y, clip["secs"] - .1)
            todo.append((path, clip["secs"], str(work / "khuc" / f"{i}_{x:g}-{y:g}.jpg"), [x + n * .5 for n in range(int((y - x) / .5) + 1)]))
        if clip.get("sound"):
            calm += quiet(work, i, 1.2) or [f"{i}: không có khoảng yên nào từ 1,2 giây"]
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda j: ingest.strip(*j), todo))
    (work / "yen.txt").write_text("\n".join(calm) + "\n", encoding="utf-8")
    print(f"{ident}: {len(todo)} tờ khung, {len(calm)} dòng về khoảng yên")


def main() -> int:
    trip, name = sys.argv[1:3]
    work = Path(os.environ.get("TRIP_WORK", "/tmp/trip-photos")) / trip
    if "--soi" in sys.argv:
        prepare(trip, work, name)
        return 0
    if "--yen" in sys.argv:
        print(*quiet(work, name), sep="\n")
        return 0
    data = json.loads((ROOT / "working-space/trips" / trip / "videos" / name / "video.json").read_text(encoding="utf-8"))
    shots, out, missing, thumbs = data["canh"], work / "out" / name, [], []
    out.mkdir(parents=True, exist_ok=True)
    if "--kling" in sys.argv:
        for_kling(work, shots, out / "kling")
        return 0
    covers(work, name, data, out)
    if "--bia" in sys.argv:
        print(f"{out}: {len(data.get('bia', []))} ảnh bìa")
        return 0
    music = data.get("nhac")
    if music and not music.get("phach"):   # bài không có phách: `doan` và `phach` tính bằng giây
        music["phach"] = 1
    for s in shots:
        s["mau"] = LOOKS.get(data.get("mau"))
        if "phach" in s:
            s["dai"] = s["phach"] * music["phach"]
    for note in reused(trip, name, data):
        print("TRÙNG:", note)
    behind = [[Behind(c) for c in s.get("sau_cay", [])] for s in shots]
    texts = [[Words(c) for c in s.get("chu", [])] + [Title(c) for c in s.get("tua", [])] for s in shots]   # chữ quá dài thì báo ngay, trước khi dựng
    across = [Title(c) for c in data.get("tua", [])]   # chữ nằm yên qua nhiều cảnh, tính giây từ đầu video
    close, total = data.get("ket") or {}, round(sum(s["dai"] for s in shots) * FPS)
    sound(work, shots, out / "tieng.wav", music, close.get("tieng", 0))
    if "--tieng" in sys.argv:
        print(out / "tieng.wav")
        return 0
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(out / "tieng.wav"),
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-maxrate", "16M", "-bufsize", "24M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "-map_metadata", "-1", str(out / f"{name}.mp4")], stdin=subprocess.PIPE)
    done, over, tiny, starts, checks, black = 0.0, [], [], [], [], data.get("toi_dau", 0)
    for s, words, titles, after in zip(shots, texts, behind, [*shots[1:], {}]):
        first, done = round(done * FPS), done + s["dai"]
        count, before, over = round(done * FPS) - first, over, []   # before: khung chạy lố của cảnh trước
        starts.append(first)
        for n, raw in enumerate(shot(work, name, s, count, missing, round(after.get("mo", 0) * FPS))):
            t = n / FPS
            zoom = 1 + s.get("day", 0) * n / count + s.get("giat", 0) * max(0, 1 - t / .3) ** 2   # tiến chậm, và cú giật vào đúng phách
            if zoom > 1.0005:
                raw = cv2.warpAffine(raw, np.float32([[zoom, 0, (1 - zoom) * W / 2], [0, zoom, (1 - zoom) * H * .42]]), (W, H), flags=cv2.INTER_LINEAR)
            if n >= count:
                over.append(raw.copy())
                continue
            if n < len(before):   # tan từ cảnh trước
                k = (n + 1) / (len(before) + 1)
                k = k * k * (3 - 2 * k)
                raw = cv2.addWeighted(raw, k, before[n], 1 - k, 0)
            tiny.append(cv2.resize(raw, (18, 32), interpolation=cv2.INTER_AREA))
            for b in titles:
                raw = b.draw(raw, t)
            now = (first + n) / FPS
            if black and now < black + .35:   # mở bằng nền tối, chỉ có tiếng và chữ
                raw = cv2.convertScaleAbs(raw, alpha=max(0, (now - black) / .35))
            page = Image.fromarray(raw)
            if s.get("dong_ho"):
                clock(page, s["dong_ho"], t, s["dai"])
            for w in words:
                w.draw(page, t)
            for w in across:
                w.draw(page, (first + n) / FPS)
            left = (total - 1 - first - n) / FPS
            if left < close.get("hinh", 0):   # hình tắt dần ở cuối
                k = left / close["hinh"]
                page = page.point([int(v * k * k * (3 - 2 * k)) for v in range(256)] * 3)
            enc.stdin.write(page.tobytes())
            if (first + n) % 8 == 0:
                cell = page.resize((216, 384), Image.LANCZOS)
                ImageDraw.Draw(cell).text((6, 4), f"{now:.1f}", fill=YELLOW, font=ImageFont.truetype(PLAIN, 22), stroke_width=3, stroke_fill=(0, 0, 0))
                checks.append(cell)
            if n in (0, count // 3, count * 2 // 3, count - 1):   # khung đầu và khung cuối: mép cắt hay lọt số điện thoại, mặt người
                thumbs.append(page.resize((270, 480), Image.LANCZOS))
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg không ghi được video")
    cols = 12
    board = Image.new("RGB", (cols * 274, -(-len(thumbs) // cols) * 484), "#222")
    for n, t in enumerate(thumbs):
        board.paste(t, (n % cols * 274 + 2, n // cols * 484 + 2))
    board.save(out / "bang.jpg", quality=88)
    for old in out.glob("soi-*.jpg"):
        old.unlink()
    for n in range(0, len(checks), 30):   # khoảng bốn khung mỗi giây, để soát mặt người, số điện thoại, chữ
        part = checks[n:n + 30]
        sheet = Image.new("RGB", (10 * 220, -(-len(part) // 10) * 388), "#222")
        for i, c in enumerate(part):
            sheet.paste(c, (i % 10 * 220 + 2, i // 10 * 388 + 2))
        sheet.save(out / f"soi-{n // 30 + 1:02d}.jpg", quality=86)
    for t in jumps(tiny, starts):
        print(f"HÌNH NHẢY ở giây {t:.2f}: xem lại clip gốc, đổi chỗ bắt đầu hoặc cắt bỏ đoạn đó")
    for n, (a, b) in enumerate(zip(starts, [*starts[1:], len(tiny)]), 1):
        light = np.median([im.mean() for im in tiny[a:b]])
        if light < DARK:
            print(f"TỐI ở cảnh {n}: độ sáng {light:.0f}, cần từ {DARK}. Kéo `sang`, thêm `khu_nhieu`, rút ngắn, hoặc thay bằng cảnh ban ngày")
    print(f"{out / f'{name}.mp4'}: {done:.1f} giây, {len(shots)} cảnh" + (f". CHƯA CÓ KLING: {', '.join(missing)} (đang dùng chuyển động tạm)" if missing else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
