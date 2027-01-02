"""Kiểm kết quả của từng bước. Script kiểm, không phải Claude tự nhận là xong.

CHECKS[bước](root, chuyến, phần) không trả gì khi đạt, và ném NotMet kèm lý do khi chưa đạt.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import select_episode
from plan_files import FRAMES, JOBS, KINDS, LEVELS, alive, load, trip_dir

SHEETS_PER_PART = 8   # 8 bảng = 200 ảnh mỗi phiên, để phiên không phải mang theo cả nghìn ảnh
CRITERIA = ("dung_luot", "cam_xuc", "rieng", "du_anh", "khac")
PASS, SPARE, ENOUGH_PHOTOS = 17, 13, 3
CLIP_LONG, LIVE_SECS, STILL_SECS, SLOWEST = 4.1, 2.5, 2, 2   # clip dài hơn Live Photo phải ghi khúc; một Live Photo, một ảnh tĩnh đáng bao nhiêu giây; làm chậm tối đa 2 lần
SMALL_CLIP, SMALL_PHOTO, BLOWN = 720, 1600, 4   # cạnh ngắn của clip, cạnh dài của ảnh: dưới mức này là bản nhỏ. Phóng quá 4 lần thì cây cỏ bệt, thấy rõ trên điện thoại
NEAR = 3   # kiểu mở, kiểu kết không lặp lại trong 3 video liền nhau
FACES_PER_POST, FACE_POSTS = 1, 4   # mục 3.1 luật kênh: mỗi bài tối đa 1 ảnh lộ mặt, tối đa 1/4 số bài có ảnh lộ mặt
ANGLES = {"dep": "phong cảnh và thiên nhiên; màu sắc, ánh sáng, thời tiết; chi tiết nhỏ",
          "vui": "buồn cười mà không cần thấy mặt ai; kỳ vọng và thực tế; đồ vật, con vật, thời tiết trêu mình",
          "chuyen": "trải nghiệm: đi, leo, chèo, ăn, dầm mưa; một ngày theo trình tự; một nơi, nhiều thời điểm",
          "rieng": "điều học được; mẹo cho người đi sau; khoảnh khắc mà người khác hay bỏ qua"}


class NotMet(Exception):
    pass


def fail(problems: list[str]) -> None:
    if problems:
        raise NotMet("\n".join(problems[:30]) + (f"\n… và {len(problems) - 30} lỗi nữa" if len(problems) > 30 else ""))


def read(path: Path):
    if not path.is_file():
        raise NotMet(f"thiếu {path.name}")
    try:
        return load(path)
    except ValueError as exc:
        raise NotMet(f"{path.name} không phải JSON đúng: {exc}") from exc


def need(item: dict, where: str, **kinds) -> list[str]:
    """Đủ trường và đúng kiểu. Chuỗi thì không được rỗng."""
    out = []
    for key, kind in kinds.items():
        v = item.get(key)
        if not isinstance(v, kind) or (kind is int and isinstance(v, bool)) or (kind is str and not v.strip()):
            out.append(f"{where}: trường `{key}` thiếu hoặc sai kiểu")
    return out


def photos(root: Path, trip: str) -> list[dict]:
    """Ảnh và clip Claude làm việc cùng. Phần chuyển động của Live Photo nằm trong `motion` của ảnh, không tính riêng."""
    return [p for p in load(trip_dir(root, trip) / "photos.json")["photos"] if "live_of" not in p]


def banned(root: Path, trip: str) -> set[str]:
    """Ảnh mà bước look đã loại theo luật kênh (thuốc lá, đồ lót, riêng tư)."""
    return {r["id"] for part in parts(root, trip) for r in load(trip_dir(root, trip) / f"catalog/part-{part}.json") if r.get("loai_bo")}


def known(root: Path, trip: str) -> set[str]:
    """Mã được phép dùng trong ý và plan."""
    return {p["id"] for p in photos(root, trip)} - banned(root, trip)


def faces(root: Path, trip: str) -> set[str]:
    """Ảnh và clip thấy rõ mặt người, theo bước look."""
    return {r["id"] for part in parts(root, trip) for r in load(trip_dir(root, trip) / f"catalog/part-{part}.json") if r.get("mat_ro")}


def too_many_faces(shown: list[str], face: set[str], where: str) -> list[str]:
    """Mục 3.1 luật kênh, cho một bài. `shown` xếp theo thứ tự xuất hiện."""
    seen = [i for i in shown if i in face]
    out = [f"{where}: ảnh mở đầu {shown[0]} lộ mặt. Mở bằng cảnh, bóng lưng hoặc chi tiết"] if seen and seen[0] == shown[0] else []
    if len(seen) > FACES_PER_POST:
        out.append(f"{where}: {len(seen)} ảnh lộ mặt ({', '.join(seen)}), tối đa {FACES_PER_POST}")
    return out


def parts(root: Path, trip: str) -> dict[str, list[str]]:
    """{"01": [mã ảnh của 8 bảng đầu], …}"""
    s = load(trip_dir(root, trip) / "photos.json")["sheets"]
    return {f"{n // SHEETS_PER_PART + 1:02d}": [i for sheet in s[n:n + SHEETS_PER_PART] for i in sheet] for n in range(0, len(s), SHEETS_PER_PART)}


def score(item: dict, where: str) -> list[str]:
    d = item.get("diem")
    if not isinstance(d, dict) or set(d) != set(CRITERIA) or not all(type(v) is int and 1 <= v <= 5 for v in d.values()):
        return [f"{where}: `diem` phải có đúng {', '.join(CRITERIA)}, mỗi mục là số nguyên 1–5"]
    return []


def spans(rows, secs: float) -> bool:
    """Danh sách [từ, tới] tính bằng giây, nằm trong clip."""
    return isinstance(rows, list) and bool(rows) and all(isinstance(r, (list, tuple)) and len(r) == 2 and all(type(v) in (int, float) for v in r) and 0 <= r[0] < r[1] <= secs + 0.5 for r in rows)


def small(p: dict) -> bool:
    """Bản nhỏ: clip dưới 720p, ảnh cạnh dài dưới 1600px."""
    return min(p["w"], p["h"]) < SMALL_CLIP if "secs" in p else max(p["w"], p["h"]) < SMALL_PHOTO


def blown(p: dict, turn=0, tall: float = 1) -> float:
    """Phóng kín màn hình dọc thì phải phóng mấy lần. `tall`: phần chiều cao được giữ lại."""
    return 1920 / ((p["w"] if turn in (90, -90) else p["h"]) * tall)


def boxed(s: dict, p: dict | None, where: str) -> list[str]:
    """Cách đặt một cảnh vào màn hình dọc: `khung` (phóng kín) hoặc `vien` (clip ngang nằm trong khung), và `xoay`."""
    turn, inset, box = s.get("xoay", 0), s.get("vien"), s.get("khung")
    if turn not in (0, 90, -90, 180) or (turn or inset) and not s.get("clip"):
        return [f"{where}: `xoay` là 90, -90 hoặc 180; `xoay` và `vien` chỉ dùng cho clip"]
    if type(s.get("am_hon", 0)) not in (int, float) or not 0 <= s.get("am_hon", 0) <= .6:
        return [f"{where}: `am_hon` từ 0 đến 0,6, cao hơn thì da đỏ"]
    if inset:
        d = {} if inset is True else inset
        ok = isinstance(d, dict) and all(type(d.get(k, v)) in (int, float) and a <= d.get(k, v) <= b for k, v, a, b in (("tam", .5, 0, 1), ("y", .5, .2, .8), ("ti_le", 1.33, 1, 1.8)))
        return [] if ok and re.fullmatch(r"mo|#[0-9a-fA-F]{6}", str(d.get("nen", "mo"))) else [f"{where}: `vien` là true, hoặc {{tam 0–1, y 0,2–0,8, ti_le 1–1,8, nen \"mo\" hay \"#RRGGBB\"}}"]
    if not (isinstance(box, list) and len(box) == 3 and all(type(v) in (int, float) and 0 <= v <= 1 for v in box) and box[2] > .2 and box[1] + box[2] <= 1.001):
        return [f"{where}: `khung` cần [tâm ngang, mép trên, chiều cao], từ 0 đến 1, mép trên cộng chiều cao không quá 1. Clip ngang nhỏ thì thay bằng `vien`"]
    if p and "secs" in p and (big := blown(p, turn, box[2])) > BLOWN:
        return [f"{where}: {p['id']} phải phóng {big:.1f} lần mới kín màn hình, hình sẽ bệt. Dùng `vien` thay cho `khung`" + ("" if box[2] > .95 else ", hoặc giữ trọn chiều cao")]
    return []


def clash(a: list, b: list) -> bool:
    """Hai danh sách khúc đè lên nhau hơn nửa giây."""
    return any(min(x[1], y[1]) - max(x[0], y[0]) > 0.5 for x in a for y in b)


def outside(rows, where: str) -> list[str]:
    """Nhu cầu công cụ ngoài: đủ số liệu để cộng lại mà chọn gói."""
    if not isinstance(rows, list):
        return [f"{where}: cần `cong_cu`, là danh sách công cụ ngoài làm video đẹp hơn. Không cần gì thì ghi []"]
    bad = []
    for n, t in enumerate(rows, 1):
        w = f"{where}: cong_cu {n}"
        if not isinstance(t, dict):
            bad.append(f"{w} phải là một object")
            continue
        bad += need(t, w, de_lam_gi=str, thay_the=str, so_canh=int)
        if t.get("viec") not in JOBS or t.get("muc") not in LEVELS:
            bad.append(f"{w}: `viec` là một trong {', '.join(JOBS)}; `muc` là {' hoặc '.join(LEVELS)}")
        if type(t.get("giay")) not in (int, float) or t["giay"] < 0 or type(t.get("so_canh")) is int and t["so_canh"] < 1:
            bad.append(f"{w}: `giay` là số giây, `so_canh` từ 1")
    return bad


def videos(root: Path, trip: str, live: list[dict]) -> list[str]:
    """Luật của plan toàn video: đủ chuyển động, đủ dài, không lộ mặt, không lặp lại. `live` xếp theo thứ tự làm."""
    info, bad, taken = {p["id"]: p for p in photos(root, trip)}, [], []
    cut = {r["id"]: r.get("khuc") or [] for part in parts(root, trip) for r in load(trip_dir(root, trip) / f"catalog/part-{part}.json")}
    moving = any("secs" in p or p.get("motion") for p in info.values())
    if (still_posts := sum(r.get("loai") != "video" for r in live)) > (most := max(1, len(live) * 2 // 5)):
        bad.append(f"{still_posts} bài ảnh trên {len(live)} bài, tối đa {most}: video là chính, bài ảnh không quá 40%. Giữ bài ảnh mạnh nhất, còn lại chuyển thành video hoặc đặt `bo`")
    for n, r in enumerate(live):
        w = r.get("id") or f"nội dung {n + 1}"
        if r.get("loai") != "video":
            bad += need(r, w, nhac_goi_y=str, ly_do_anh=str)
            if not can_make(r):
                bad.append(f"{w}: bài ảnh phải là carousel, bo-anh hoặc mot-anh, và chỉ gồm ảnh. Có clip thì chuyển thành video")
            if n == 0:
                bad.append(f"{w}: bài đứng đầu plan phải là video")
            continue
        bad += need(r, w, dai=int, khung=str, kieu_mo=str, kieu_ket=str, tieng=str)
        bad += outside(r.get("cong_cu"), w)
        if type(r.get("dai")) is int and not 10 <= r["dai"] <= 45:
            bad.append(f"{w}: `dai` từ 10 đến 45 giây")
        if r.get("khung") not in FRAMES:
            bad.append(f"{w}: `khung` phải là {', '.join(FRAMES)}")
        secs, shots, still = 0.0, 0, 0
        for a in [a for a in r.get("anh") or [] if isinstance(a, dict) and a.get("id") in info]:
            p = info[a["id"]]
            if "secs" in p:
                if not spans(a.get("khuc"), p["secs"]):
                    bad.append(f"{w}: {a['id']} cần `khuc`, ví dụ [[12, 18.5]], trong 0–{p['secs']} giây")
                    continue
                secs, shots = secs + sum(y - x for x, y in a["khuc"]), shots + len(a["khuc"])
                if a.get("xoay", 0) not in (0, 90, -90, 180):
                    bad.append(f"{w}: {a['id']} `xoay` là 90, -90 hoặc 180")
                elif not a.get("vien") and not r.get("video") and (big := blown(p, a.get("xoay", 0))) > BLOWN:
                    bad.append(f"{w}: {a['id']} là clip ngang nhỏ, cắt dọc phải phóng {big:.1f} lần. Ghi `\"vien\": true` để đặt trong khung")
                if a.get("ne_mat") and clash(a["khuc"], [[k["tu"], k["den"]] for k in cut.get(a["id"], []) if k.get("mat_ro")]):
                    bad.append(f"{w}: {a['id']} ghi `ne_mat` nhưng khúc đã chọn đè lên khúc lộ mặt trong catalog")
                bad += [f"{w}: {a['id']} dùng lại khúc của {other}" for other, i, k in taken if i == a["id"] and other != w and clash(a["khuc"], k)]
                taken.append((w, a["id"], a["khuc"]))
            elif a.get("live"):
                if not p.get("motion"):
                    bad.append(f"{w}: {a['id']} không phải Live Photo, bỏ `live`")
                secs, shots = secs + LIVE_SECS, shots + 1
            else:
                secs, shots, still = secs + STILL_SECS, shots + 1, still + 1
        if moving and still > max(1, shots // 5):
            bad.append(f"{w}: {still} ảnh tĩnh trên {shots} cảnh. Ảnh chỉ khoảng 20%: thay bằng clip, Live Photo, hoặc tạm hoãn bài này")
        if type(r.get("dai")) is int and secs * SLOWEST < r["dai"]:
            bad.append(f"{w}: có {secs:.0f} giây tư liệu, không đủ cho video {r['dai']} giây. Rút ngắn, thêm khúc, hoặc gộp với bài khác")
        for before in live[max(0, n - NEAR):n]:
            bad += [f"{w}: `{k}` giống {before.get('id') or before.get('ten')}, đổi kiểu khác" for k in ("kieu_mo", "kieu_ket") if r.get(k) and str(r[k]).strip().lower() == str(before.get(k, "")).strip().lower()]
        if n and r.get("khung") and r["khung"] == live[n - 1].get("khung"):
            bad.append(f"{w}: cùng khung {r['khung']} với bài ngay trước")
    return bad


def look(root, trip, part=""):
    rows, want, bad = read(trip_dir(root, trip) / f"catalog/part-{part}.json"), parts(root, trip)[part], []
    if not isinstance(rows, list):
        raise NotMet("file phải là một danh sách")
    count = Counter(r.get("id") for r in rows)
    long = {p["id"]: p["secs"] for p in photos(root, trip) if p.get("secs", 0) >= CLIP_LONG}
    if missing := [i for i in want if not count[i]]:
        bad.append(f"thiếu {len(missing)} ảnh: {', '.join(missing[:40])}")
    bad += [f"{i}: không thuộc phần này" for i in count if i not in set(want)] + [f"{i}: có {n} dòng" for i, n in count.items() if n > 1]
    for r in rows:
        w = str(r.get("id"))
        bad += need(r, w, co_gi=str, diem=int, nguoi=bool, mat_ro=bool, tre_em=bool, xem_ky=bool, loai_bo=bool)
        if r.get("loai_bo") and (r.get("co_gi") != "không dùng" or r.get("chu_y") or r.get("cam_xuc") or r.get("rieng_tu")):
            bad.append(f"{w}: ảnh `loai_bo` thì `co_gi` phải đúng là \"không dùng\", và để trống chu_y, cam_xuc, rieng_tu. File này công khai")
        if type(r.get("diem")) is int and not 1 <= r["diem"] <= 5:
            bad.append(f"{w}: `diem` ngoài 1–5")
        if w in long and not r.get("loai_bo"):
            k = r.get("khuc")
            if not isinstance(k, list) or not all(isinstance(x, dict) and isinstance(x.get("co_gi"), str) and isinstance(x.get("mat_ro"), bool) for x in k) or not spans([[x.get("tu"), x.get("den")] for x in k], long[w]):
                bad.append(f"{w}: clip dài {long[w]} giây cần `khuc`: danh sách {{tu, den, co_gi, mat_ro}}, giây nằm trong clip")
    fail(bad)


def map_(root, trip, part=""):
    folder = trip_dir(root, trip)
    m, ids = read(folder / "moments.json").get("khoanh_khac"), [p["id"] for p in photos(root, trip)]   # photos.json xếp theo giờ chụp
    if not m:
        raise NotMet("moments.json cần `khoanh_khac` là danh sách không rỗng")
    bad = []
    for n, k in enumerate(m, 1):
        bad += need(k, f"khoảnh khắc {n}", id=str, ten=str, tu_anh=str, ke_gi=str)
        if k.get("tu_anh") not in ids:
            bad.append(f"khoảnh khắc {n}: không có ảnh {k.get('tu_anh')}")
    fail(bad)
    at = [ids.index(k["tu_anh"]) for k in m]
    if at[0] != 0:
        bad.append(f"khoảnh khắc đầu phải bắt đầu từ ảnh đầu tiên theo giờ chụp ({ids[0]})")
    if at != sorted(set(at)):
        bad.append("các khoảnh khắc phải xếp theo giờ chụp, không trùng ảnh bắt đầu")
    if len({k["id"] for k in m}) != len(m):
        bad.append("mã khoảnh khắc bị trùng")
    fail(bad)


def moment_of(root: Path, trip: str) -> dict[str, str]:
    ids = [p["id"] for p in photos(root, trip)]
    starts, now, out = {k["tu_anh"]: k["id"] for k in load(trip_dir(root, trip) / "moments.json")["khoanh_khac"]}, "", {}
    for i in ids:
        now = starts.get(i, now)
        out[i] = now
    return out


def ideas(root, trip, part=""):
    rows, ids, bad = read(trip_dir(root, trip) / f"ideas/{part}.json"), known(root, trip), []
    least = min(10, max(2, len(ids) // 40))
    if not isinstance(rows, list) or len(rows) < least:
        raise NotMet(f"cần một danh sách có ít nhất {least} ý thô. Nghĩ rộng, chưa loại ý nào")
    for n, r in enumerate(rows, 1):
        bad += need(r, f"ý {n}", ten=str, y=str, goc=str, anh=list)
        bad += [f"ý {n}: ảnh {i} không có hoặc đã bị loại" for i in r.get("anh") or [] if i not in ids] + ([] if r.get("anh") else [f"ý {n}: chưa chỉ ra ảnh nào"])
    fail(bad)


def raw_keys(root: Path, trip: str) -> list[str]:
    return [f"{a}-{n}" for a in ANGLES for n in range(1, len(load(trip_dir(root, trip) / f"ideas/{a}.json")) + 1)]


def score_(root, trip, part=""):
    rows, ids, bad = read(trip_dir(root, trip) / "ideas.json").get("y"), known(root, trip), []
    if not rows:
        raise NotMet("ideas.json cần `y` là danh sách không rỗng")
    used = Counter(k for r in rows for k in r.get("tu", []))
    raw = raw_keys(root, trip)
    if lost := [k for k in raw if not used[k]]:
        bad.append(f"ý thô chưa được xét: {', '.join(lost)}")
    bad += [f"không có ý thô {k}" for k in used if k not in raw]
    for n, r in enumerate(rows, 1):
        w = f"ý {n}"
        bad += need(r, w, ten=str, ly_do=str, anh=list, tu=list) + score(r, w)
        bad += [f"{w}: ảnh {i} không có hoặc đã bị loại" for i in r.get("anh") or [] if i not in ids]
        if r.get("quyet") not in ("vao", "du-bi", "bo"):
            bad.append(f"{w}: `quyet` phải là vao, du-bi hoặc bo")
        elif not score(r, w):
            total = sum(r["diem"].values())
            if r["quyet"] == "vao" and (total < PASS or r["diem"]["du_anh"] < ENOUGH_PHOTOS):
                bad.append(f"{w}: {total} điểm, du_anh {r['diem']['du_anh']}: chưa đủ để vào plan (cần {PASS} và {ENOUGH_PHOTOS})")
            if r["quyet"] == "du-bi" and total < SPARE:
                bad.append(f"{w}: {total} điểm, dưới mốc dự bị {SPARE}")
    fail(bad)


def plan(root, trip, part=""):
    folder, all_ = trip_dir(root, trip), photos(root, trip)
    data, ids, bad = read(folder / "plan.json"), known(root, trip), []
    moments = {k["id"] for k in load(folder / "moments.json")["khoanh_khac"]}
    rows = data.get("noi_dung")
    if not rows:
        raise NotMet("plan.json cần `noi_dung` là danh sách không rỗng")
    face, with_face = faces(root, trip), []
    lead, use, live = Counter(), Counter(), [r for r in rows if alive(r)]
    for n, r in enumerate(rows, 1):
        w = r.get("id") or f"nội dung {n}"
        bad += need(r, w, ten=str, y_chinh=str, cam_xuc=str, anh=list, khoanh_khac=list) + score(r, w)
        if not isinstance(r.get("cau_mo"), str) or r.get("loai") != "video" and not r["cau_mo"].strip():   # video không cần chữ thì để rỗng (mục 5.6 luật kênh)
            bad.append(f"{w}: trường `cau_mo` thiếu hoặc sai kiểu")
        if r.get("loai") not in KINDS:
            bad.append(f"{w}: `loai` phải là một trong {', '.join(KINDS)}")
        elif r["loai"] == "mot-anh" and len(r.get("anh") or []) != 1:
            bad.append(f"{w}: loại mot-anh phải có đúng 1 ảnh")
        elif r["loai"] in ("carousel", "bo-anh") and not 3 <= len(r.get("anh") or []) <= 20:
            bad.append(f"{w}: cần từ 3 đến 20 ảnh hoặc clip")
        elif r["loai"] == "video" and not 1 <= len(r.get("anh") or []) <= 30:
            bad.append(f"{w}: video cần từ 1 đến 30 clip hoặc ảnh")
        bad += [f"{w}: không có khoảnh khắc {k}" for k in r.get("khoanh_khac") or [] if k not in moments]
        shown = [a.get("id") if isinstance(a, dict) else None for a in r.get("anh") or []]
        bad += [f"{w}: ảnh {i} không có hoặc đã bị loại" for i in [*shown, *r.get("du_phong", [])] if i not in ids]
        if len(set(shown)) != len(shown):
            bad.append(f"{w}: một ảnh xuất hiện hai lần")
        if r in live and shown:
            lead[shown[0]] += 1
            use.update(shown)
            showing = [a["id"] for a in r["anh"] if isinstance(a, dict) and a.get("id") and not (a.get("ne_mat") is True and a["id"].startswith("v"))]
            bad += too_many_faces(showing, face, w) if showing else []
            with_face += [w] if face & set(showing) else []
    if len(with_face) > (most := -(-len(live) // FACE_POSTS)):
        bad.append(f"{len(with_face)} bài có ảnh lộ mặt ({', '.join(with_face)}), plan {len(live)} bài chỉ được {most}")
    bad += [f"{i}: làm ảnh mở đầu cho {n} nội dung, chỉ được 1" for i, n in lead.items() if n > 1]
    bad += [f"{i}: dùng ở {n} nội dung, tối đa 2" for i, n in use.items() if n > 2]
    if select_episode.config(root).get("chi_video"):
        bad += videos(root, trip, live)
        reason = data.get("clip_bo") or {}
        bad += [f"{p['id']}: clip chưa có trong bài nào, và chưa ghi lý do ở `clip_bo`. Mở strips/{p['id']}.jpg xem lại trước khi bỏ" for p in all_ if "secs" in p and p["id"] in ids and not use[p["id"]] and not str(reason.get(p["id"]) or "").strip()]
    given = [r["id"] for r in rows if r.get("id")]
    if len(set(given)) != len(given):
        bad.append("mã nội dung bị trùng")
    why = data.get("yeu_thich_bo") or {}
    bad += [f"{p['id']}: ảnh yêu thích chưa có trong nội dung nào, và chưa ghi lý do ở `yeu_thich_bo`" for p in all_ if p["fav"] and p["id"] in ids and not use[p["id"]] and not why.get(p["id"])]
    if (folder / "plan.md").is_file():   # mã đã phát thì không được biến mất: bỏ thì đánh dấu, để không dùng lại mã
        from plan_files import statuses
        bad += [f"{i}: đã có trong bảng, không được xoá khỏi plan.json. Muốn bỏ thì đặt \"trang_thai\": \"bo\"" for i in statuses(folder / "plan.md") if i not in given]
    bad += [f"{r.get('id') or r.get('ten')}: loại mot-anh không dùng clip" for r in rows if r.get("loai") == "mot-anh" and str((r.get("anh") or [{}])[0].get("id")).startswith("v")]
    fail(bad)


def review(root, trip, part=""):
    f = trip_dir(root, trip) / "review.md"
    if not f.is_file() or "## Đã kiểm" not in f.read_text(encoding="utf-8"):
        raise NotMet("review.md thiếu, hoặc chưa có mục `## Đã kiểm`")
    plan(root, trip)


SOFT = re.compile(r"chữa lành|\bchill\b|xinh xinh|xinh xắn|nhẹ nhàng|dịu dàng|bình yên đến lạ|yêu thương|[💕💖💗💓🌸🥰😍✨🎀💞🌷]", re.I)
MAX_TEXT, MAX_TAG = 90, 32


def can_make(item: dict) -> bool:
    """Workflow 2 bây giờ làm được bài toàn ảnh. Video, bài thử nghiệm và bài có clip thì chưa."""
    return item.get("loai") in ("carousel", "bo-anh", "mot-anh") and all(a["id"].startswith("p") for a in item["anh"])


def post(root, trip, part=""):
    folder, bad = trip_dir(root, trip), []
    p = read(folder / f"contents/{part}/post.json")
    item = next(c for c in load(folder / "plan.json")["noi_dung"] if c["id"] == part)
    allowed = ({a["id"] for a in item["anh"]} | set(item.get("du_phong", []))) - banned(root, trip)
    bad += need(p, "post.json", ten=str, slides=list, chu_thich=dict, hashtag=list)
    fail(bad)
    slides = p["slides"]
    if item["loai"] == "mot-anh" and len(slides) != 1:
        bad.append("bài một ảnh phải có đúng 1 slide")
    if item["loai"] != "mot-anh" and not 3 <= len(slides) <= 10:
        bad.append("cần từ 3 đến 10 slide")
    if len({s.get("anh") for s in slides}) != len(slides):
        bad.append("một ảnh xuất hiện ở hai slide")
    for n, s in enumerate(slides, 1):
        w = f"slide {n}"
        bad += need(s, w, anh=str, mo_ta=str)
        if s.get("anh") not in allowed:
            bad.append(f"{w}: ảnh {s.get('anh')} không có trong brief (kể cả dự bị) hoặc đã bị loại")
        if s.get("kieu") not in ("cat", "vien"):
            bad.append(f"{w}: `kieu` phải là cat hoặc vien")
        if s.get("vi_tri", "duoi") not in ("tren", "duoi"):
            bad.append(f"{w}: `vi_tri` phải là tren hoặc duoi")
        if len(s.get("chu") or "") > MAX_TEXT or len(s.get("nhan") or "") > MAX_TAG:
            bad.append(f"{w}: `chu` tối đa {MAX_TEXT} ký tự, `nhan` tối đa {MAX_TAG}")
        boxes = [("tam", 2, [s["tam"]] if s.get("tam") else []), ("che", 4, s.get("che") or [])]
        for key, size, rows in boxes:
            if not all(isinstance(r, list) and len(r) == size and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in r) for r in rows):
                bad.append(f"{w}: `{key}` cần {size} số từ 0 đến 1")
        if any(isinstance(r, list) and len(r) == 4 and not (r[2] > 0 and r[3] > 0) for r in s.get("che") or []):
            bad.append(f"{w}: ô `che` phải có rộng và cao lớn hơn 0")
    bad += too_many_faces([s.get("anh") for s in slides], faces(root, trip), "bài")
    if not (slides[0].get("chu") or "").strip():
        bad.append("slide 1 phải có `chu`: đó là câu làm người ta dừng tay")
    bad += need(p["chu_thich"], "chu_thich", instagram=str, facebook=str, tiktok=str)
    if not 2 <= len(p["hashtag"]) <= 6 or not all(isinstance(h, str) and re.fullmatch(r"#\w+", h) for h in p["hashtag"]):
        bad.append("`hashtag` cần 2 đến 6 thẻ, dạng #chuvietlien")
    words = " ".join([p["ten"], *(f"{s.get('chu') or ''} {s.get('nhan') or ''}" for s in slides), *map(str, p["chu_thich"].values())])
    if soft := sorted({m[0].lower() for m in SOFT.finditer(words)}):
        bad.append(f"phạm luật giọng (phần 5 luật kênh): {', '.join(soft)}")
    fail(bad)


def posting(d: dict, clips: dict, stills: set, cut: dict, faces: set, info: dict) -> list[str]:
    """Bộ đăng bài: ba ảnh bìa, ba chú thích, giờ đăng."""
    bad, seen = need(d["dang"], "`dang`", gio=str, ly_do=str), []
    if len(d["chu_thich"]) != 3 or not all(isinstance(x, str) and 0 < len(x.strip()) <= 300 for x in d["chu_thich"]) or len(set(map(str, d["chu_thich"]))) != 3:
        bad.append("`chu_thich` cần đúng 3 phương án khác nhau, mỗi cái là một chuỗi tối đa 300 ký tự")
    if len(d["bia"]) != 3:
        bad.append("`bia` cần đúng 3 ảnh bìa")
    for n, c in enumerate(d["bia"], 1):
        w = f"bìa {n}"
        if not isinstance(c, dict) or bool(c.get("clip")) == bool(c.get("anh")):
            bad.append(f"{w}: cần đúng một trong `clip` hoặc `anh`")
            continue
        at, name = c.get("tu", 0), c.get("clip") or c["anh"]
        bad += boxed(c, info.get(name), w)
        if not isinstance(c.get("chu", ""), str) or len(c.get("chu", "").replace("|", " ").split()) > 7:   # bìa không chữ cũng được (mục 5.6 luật kênh)
            bad.append(f"{w}: `chu` tối đa 7 từ, không cần chữ thì bỏ trường này")
        if type(c.get("y", .4)) not in (int, float) or not .25 <= c.get("y", .4) <= .7:
            bad.append(f"{w}: `y` từ 0,25 đến 0,7, ngoài khoảng đó lưới trang cá nhân cắt mất chữ")
        if c.get("anh"):
            if name not in stills:
                bad.append(f"{w}: ảnh {name} không có trong brief")
            elif name in faces:
                bad.append(f"{w}: ảnh {name} lộ mặt")
        elif type(c.get("tu")) not in (int, float) or not any(x - .1 <= at and at + .5 <= y + .3 for x, y in clips.get(name, [])):
            bad.append(f"{w}: {name} từ giây {at} cần nằm trong khúc của brief, còn ít nhất nửa giây")
        elif clash([[at, at + .5]], [[k["tu"], k["den"]] for k in cut.get(name, []) if k.get("mat_ro")]) or name in faces and not cut.get(name):
            bad.append(f"{w}: khung này lộ mặt")
        if type(at) in (int, float) and any(name == other and abs(at - when) < 1 for other, when in seen):
            bad.append(f"{w}: trùng hình với bìa trước")
        seen.append((name, at if type(at) in (int, float) else 0))
    return bad


def film(root, trip, part=""):
    """Kịch bản dựng của một video (videos/<mã>/video.json) so với plan, luật kênh và luật kết êm."""
    folder, bad = trip_dir(root, trip), []
    d = read(folder / f"videos/{part}/video.json")
    item = next(c for c in load(folder / "plan.json")["noi_dung"] if c["id"] == part)
    fail(need(d, "video.json", ten=str, ngay=str, chu_de=str, kieu_mo=str, kieu_ket=str, canh=list, bia=list, chu_thich=list, dang=dict, hashtag=list) + ([] if d.get("canh") else ["`canh` đang rỗng"]))
    info = {p["id"]: p for p in load(folder / "photos.json")["photos"]}
    cut = {r["id"]: r.get("khuc") or [] for q in parts(root, trip) for r in load(folder / f"catalog/part-{q}.json")}
    clips, still_ok = {}, set()   # clip được dùng: {mã: khúc trong plan, hoặc cả clip}
    for a in [*item["anh"], *({"id": i} for i in item.get("du_phong", []))]:
        p = info[a["id"]]
        if "secs" in p:
            clips[a["id"]] = a.get("khuc") or [[0, p["secs"]]]
        else:
            still_ok.add(a["id"])
            if p.get("motion"):
                clips[p["motion"]] = [[0, info[p["motion"]]["secs"]]]
    bad += outside(d.get("cong_cu", []), "video.json")
    if d.get("mau") != "phim":
        bad.append('`mau` phải là "phim": màu chung của kênh')
    music, songs = d.get("nhac"), {b["file"]: b for b in load(root / "working-space/tools/video/nhac.json")["bai"]}
    if music and music.get("file") not in songs:
        bad.append(f"nhạc {music.get('file')} không có trong nhac.json")
    elif music and songs[music["file"]].get("khi") == "tram" and not music.get("ly_do"):
        bad.append(f"nhạc {music['file']} trầm, trái mục 1.6 luật kênh. Chọn bài có `khi` là vui hoặc hao-hung; chủ kênh yêu cầu nhạc trầm thì ghi `ly_do` trong `nhac`")
    if music:
        used = {(json.loads(f.read_text(encoding="utf-8")).get("nhac") or {}).get("file") for f in (root / "working-space/trips").glob("*/videos/*/video.json") if f.parent.name != part}
        if music.get("file") in used:
            bad.append(f"nhạc {music['file']} đã dùng ở video khác, chọn bài khác hoặc bỏ nhạc")
    beat, long, still, words = ((music or {}).get("phach") or 1), [], 0, []
    for n, s in enumerate(d["canh"], 1):
        w = f"cảnh {n}"
        if not isinstance(s, dict) or bool(s.get("clip")) == bool(s.get("anh")) or s.get("kling"):
            bad.append(f"{w}: cần đúng một trong `clip` hoặc `anh`, và không dùng `kling`")
            continue
        bad += boxed(s, info.get(s.get("clip") or s.get("anh")), w)
        size = s.get("dai", s["phach"] * beat if type(s.get("phach")) in (int, float) else None)
        if type(size) not in (int, float) or not .2 <= size <= 15:
            bad.append(f"{w}: `dai` (giây) hoặc `phach` phải cho ra 0,2 đến 15 giây")
            continue
        long.append(size)
        words += [str(c.get(k) or "") for c in [*s.get("chu", []), *s.get("tua", []), *s.get("sau_cay", [])] for k in ("chu", "tren", "nho")]
        if sound := s.get("tieng"):
            if sound.get("clip") not in clips or type(sound.get("tu")) not in (int, float):
                bad.append(f"{w}: `tieng` cần `clip` có trong brief và `tu`")
        if s.get("anh"):
            still += 1
            if s["anh"] not in still_ok:
                bad.append(f"{w}: ảnh {s['anh']} không có trong brief")
            continue
        c, at = s["clip"], s.get("tu")
        if c not in clips:
            bad.append(f"{w}: clip {c} không có trong brief. Được dùng: {', '.join(clips)}")
            continue
        if type(at) not in (int, float) or at < 0:
            bad.append(f"{w}: thiếu `tu`")
            continue
        marks = s.get("toc_do") or [[0, s.get("nhanh", 1)]]
        speed = sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(marks, marks[1:])) if len(marks) > 1 else marks[0][1]
        end = at + size * speed
        if not any(x - .1 <= at and end <= y + .3 for x, y in clips[c]):
            bad.append(f"{w}: {c} chạy từ giây {at:g} tới {end:.1f} (đã tính tốc độ), ngoài khúc trong plan: {', '.join(f'{x:g}–{y:g}' for x, y in clips[c])}")
        if clash([[at, end]], [[k["tu"], k["den"]] for k in cut.get(c, []) if k.get("mat_ro")]) and n == 1:
            bad.append(f"{w}: cảnh mở đầu lộ mặt")
    bad += posting(d, clips, still_ok, cut, {r["id"] for q in parts(root, trip) for r in load(folder / f"catalog/part-{q}.json") if r.get("mat_ro")}, info)
    fail(bad)
    words += [str(c.get(k) or "") for c in d.get("tua", []) for k in ("chu", "tren", "nho")]
    total, usual = sum(long), sorted(long)[len(long) // 2]
    if not 8 <= total <= 60:
        bad.append(f"video dài {total:.1f} giây, cần 8 đến 60 (plan: khoảng {item.get('dai', 25)})")
    if still > max(1, len(long) // 5):
        bad.append(f"{still} ảnh tĩnh trên {len(long)} cảnh, tối đa khoảng 20%")
    if item.get("khung") != "B" and len(long) > 2:
        if long[-1] < 1.8 * usual:
            bad.append(f"cảnh cuối {long[-1]:.1f} giây, cảnh thường {usual:.1f} giây: kết phải êm, cảnh cuối dài từ 1,8 lần trở lên")
    if not (d.get("ket") or {}).get("hinh") or not (d.get("ket") or {}).get("tieng"):
        bad.append('thiếu `ket`, ví dụ {"hinh": 1.4, "tieng": 1.8}')
    if d.get("toi_dau", 0) > 1.2:
        bad.append("`toi_dau` tối đa 1,2 giây: tối lâu hơn thì người ta lướt qua")
    if not 2 <= len(d["hashtag"]) <= 6 or not all(isinstance(h, str) and re.fullmatch(r"#\w+", h) for h in d["hashtag"]):
        bad.append("`hashtag` cần 2 đến 6 thẻ, dạng #chuvietlien")
    if soft := sorted({m[0].lower() for m in SOFT.finditer(" ".join([d["ten"], *d["chu_thich"], *(str(c.get("chu") or "") for c in d["bia"]), *words]))}):
        bad.append(f"phạm luật giọng (phần 5 luật kênh): {', '.join(soft)}")
    fail(bad)


CHECKS = {"film": film, "film-check": film, "film-fix": film, "write": post, "polish": post, "fix": post, "look": look, "map": map_, "ideas": ideas, "score": score_, "plan": plan, "review": review, "revise": plan}


def merge_catalog(root: Path, trip: str) -> None:
    """Gộp các phần thành catalog.jsonl, mỗi ảnh một dòng, xếp theo giờ chụp, kèm số đo của code."""
    folder, seen = trip_dir(root, trip), {}
    for part in parts(root, trip):
        seen |= {r["id"]: r for r in load(folder / f"catalog/part-{part}.json")}
    keep = ("taken", "group", "rank", "of", "fav", "sharp", "burnt", "secs", "sound", "motion")
    lines = [json.dumps({"id": p["id"]} | {k: p[k] for k in keep if p.get(k) not in (None, False, "")} | ({"doc": True} if "secs" in p and p["h"] > p["w"] else {}) | ({"nho": f"{p['w']}x{p['h']}"} if small(p) else {}) | {k: v for k, v in seen[p["id"]].items() if k != "id" and v not in (False, "")},
                        ensure_ascii=False) for p in photos(root, trip)]
    (folder / "catalog.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
