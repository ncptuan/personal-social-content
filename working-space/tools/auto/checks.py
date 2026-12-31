"""Kiểm kết quả của từng bước. Script kiểm, không phải Claude tự nhận là xong.

CHECKS[bước](root, chuyến, phần) không trả gì khi đạt, và ném NotMet kèm lý do khi chưa đạt.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import select_episode
from plan_files import FRAMES, KINDS, alive, load, trip_dir

SHEETS_PER_PART = 8   # 8 bảng = 200 ảnh mỗi phiên, để phiên không phải mang theo cả nghìn ảnh
CRITERIA = ("dung_luot", "cam_xuc", "rieng", "du_anh", "khac")
PASS, SPARE, ENOUGH_PHOTOS = 17, 13, 3
CLIP_LONG, LIVE_SECS, STILL_SECS, SLOWEST = 10, 2.5, 2, 2   # clip từ 10 giây phải ghi khúc; một Live Photo, một ảnh tĩnh đáng bao nhiêu giây; làm chậm tối đa 2 lần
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


def clash(a: list, b: list) -> bool:
    """Hai danh sách khúc đè lên nhau hơn nửa giây."""
    return any(min(x[1], y[1]) - max(x[0], y[0]) > 0.5 for x in a for y in b)


def videos(root: Path, trip: str, live: list[dict]) -> list[str]:
    """Luật của plan toàn video: đủ chuyển động, đủ dài, không lộ mặt, không lặp lại. `live` xếp theo thứ tự làm."""
    info, bad, taken = {p["id"]: p for p in photos(root, trip)}, [], []
    cut = {r["id"]: r.get("khuc") or [] for part in parts(root, trip) for r in load(trip_dir(root, trip) / f"catalog/part-{part}.json")}
    moving = any("secs" in p or p.get("motion") for p in info.values())
    for n, r in enumerate(live):
        w = r.get("id") or f"nội dung {n + 1}"
        if r.get("loai") != "video":
            bad.append(f"{w}: kênh chỉ làm video (`chi_video` trong config.json). Chuyển thành video, gộp vào bài khác, hoặc đặt `bo`")
            continue
        bad += need(r, w, dai=int, khung=str, kieu_mo=str, kieu_ket=str, tieng=str)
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
        bad += need(r, w, ten=str, y_chinh=str, cam_xuc=str, cau_mo=str, anh=list, khoanh_khac=list) + score(r, w)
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


CHECKS = {"write": post, "polish": post, "fix": post, "look": look, "map": map_, "ideas": ideas, "score": score_, "plan": plan, "review": review, "revise": plan}


def merge_catalog(root: Path, trip: str) -> None:
    """Gộp các phần thành catalog.jsonl, mỗi ảnh một dòng, xếp theo giờ chụp, kèm số đo của code."""
    folder, seen = trip_dir(root, trip), {}
    for part in parts(root, trip):
        seen |= {r["id"]: r for r in load(folder / f"catalog/part-{part}.json")}
    keep = ("taken", "group", "rank", "of", "fav", "sharp", "burnt", "secs", "sound", "motion")
    lines = [json.dumps({"id": p["id"]} | {k: p[k] for k in keep if p.get(k) not in (None, False, "")} | ({"doc": True} if "secs" in p and p["h"] > p["w"] else {}) | {k: v for k, v in seen[p["id"]].items() if k != "id" and v not in (False, "")},
                        ensure_ascii=False) for p in photos(root, trip)]
    (folder / "catalog.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
