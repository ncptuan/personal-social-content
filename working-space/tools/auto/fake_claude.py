"""Đứng thay run_step.run khi chạy khô: viết kết quả giả nhưng đúng dạng, để thử cả chuỗi mà không tốn hạn mức.

FAKE_FAIL="score:quota"   cho một bước hỏng kiểu đó
FAKE_BREAK="plan"         lần đầu làm ra kết quả sai, để xem máy có bắt làm lại không
"""
from __future__ import annotations

import os
from pathlib import Path

import checks
import select_episode
from plan_files import load, save, trip_dir
from run_step import WORK, StepFailed, prompt

seen: dict[str, int] = {}


def marks(*values: int) -> dict:
    return dict(zip(checks.CRITERIA, values))


def film(root: Path, trip: str, n: int, items: list[dict]) -> dict:
    """Phần dựng của một video giả."""
    info = {p["id"]: p for p in checks.photos(root, trip)}
    return {"dai": 10, "khung": "ABCD"[n % 4], "kieu_mo": f"mở {n}", "kieu_ket": f"kết {n}", "tieng": "giả",
            "cong_cu": [{"viec": "tao-canh", "muc": "nen", "so_canh": 1, "giay": 5, "de_lam_gi": "giả", "thay_the": "giả"}] if n == 0 else [],
            "anh": [a | ({"khuc": [[0, info[a["id"]]["secs"]]], "vien": checks.blown(info[a["id"]]) > checks.BLOWN} if "secs" in info[a["id"]] else {"live": True} if info[a["id"]].get("motion") else {}) for a in items]}


def run(root: Path, step: str, ident: str, claude: dict, transcript: Path, part: str = "", note: str = "") -> dict:
    prompt(step, ident, part, note)
    seen[step] = seen.get(step, 0) + 1
    bad, _, kind = os.environ.get("FAKE_FAIL", "").partition(":")
    if bad == step:
        raise StepFailed(kind or "other", "lỗi giả")
    broken = os.environ.get("FAKE_BREAK") == step and seen[step] == 1
    folder = trip_dir(root, ident)
    ids = [p["id"] for p in checks.photos(root, ident)]
    if step == "look":
        rows = [{"id": i, "co_gi": "ảnh giả", "diem": 3, "nguoi": False, "mat_ro": False, "tre_em": False, "xem_ky": False, "loai_bo": False} for i in checks.parts(root, ident)[part]]
        secs = {p["id"]: p["secs"] for p in checks.photos(root, ident) if p.get("secs", 0) >= checks.CLIP_LONG}
        rows = [r | ({"khuc": [{"tu": 0, "den": secs[r["id"]], "co_gi": "giả", "mat_ro": False}]} if r["id"] in secs else {}) for r in rows]
        save(folder / f"catalog/part-{part}.json", rows[1:] if broken else rows)
        (root / "working-space/tools/rac.txt").write_text("một bước không được để lại file này\n")
    elif step == "map":
        half = ids[len(ids) // 2]
        save(folder / "moments.json", {"khoanh_khac": [{"id": "K1", "ten": "Buổi sáng", "tu_anh": ids[0], "ke_gi": "giả"}, {"id": "K2", "ten": "Buổi chiều", "tu_anh": half, "ke_gi": "giả"}]})
    elif step == "ideas":
        n = min(10, max(2, len(ids) // 40))
        save(folder / f"ideas/{part}.json", [{"ten": f"Ý {part} {k}", "y": "giả", "goc": part, "anh": ids[k:k + 3]} for k in range(n)])
    elif step == "score":
        raw = checks.raw_keys(root, ident)
        first = [{"ten": f"Ý hay {k}", "tu": [r], "anh": ids[k * 3:k * 3 + 3], "diem": marks(4, 4, 4, 4, 4), "quyet": "vao", "ly_do": "giả"} for k, r in enumerate(raw[:3])]
        save(folder / "ideas.json", {"y": first + [{"ten": "Ý suýt", "tu": raw[3:4], "anh": ids[:2], "diem": marks(3, 3, 3, 3, 3), "quyet": "du-bi", "ly_do": "hơi giống ý 1"},
                                                  {"ten": "Ý yếu", "tu": raw[4:], "anh": ids[:1], "diem": marks(2, 2, 2, 2, 2), "quyet": "bo", "ly_do": "nhạt"}]})
    elif step == "plan":
        rows = [{"ten": y["ten"], "loai": "carousel", "khoanh_khac": ["K1"], "diem": y["diem"], "y_chinh": "giả", "cam_xuc": "vui", "cau_mo": "Câu mở giả",
                 "anh": [{"id": i, "vai_tro": "giả"} for i in y["anh"]], "can_xac_nhan": ["tên quán?"]} for y in load(folder / "ideas.json")["y"] if y["quyet"] == "vao"]
        if select_episode.config(root).get("chi_video"):
            rows = [r | {"loai": "video"} | film(root, ident, n, r["anh"]) for n, r in enumerate(rows)]
        if broken:
            rows[1]["anh"][0]["id"] = rows[0]["anh"][0]["id"]
        used = {a["id"] for r in rows for a in r["anh"]}
        old = load(folder / "plan.json")["noi_dung"] if (folder / "plan.json").is_file() else []   # làm lại: bài cũ ở lại, đánh dấu bỏ
        rows += [c | {"trang_thai": "bo"} for c in old]
        save(folder / "plan.json", {"noi_dung": rows, "yeu_thich_bo": {p["id"]: "giả" for p in checks.photos(root, ident) if p["fav"] and p["id"] not in used},
                                       "clip_bo": {p["id"]: "giả" for p in checks.photos(root, ident) if "secs" in p and p["id"] not in used}})
    elif step == "review":
        (folder / "review.md").write_text("# Chạy khô\n\n## Đã kiểm\n", encoding="utf-8")
    elif step == "write":
        item = next(c for c in load(folder / "plan.json")["noi_dung"] if c["id"] == part)
        save(folder / f"contents/{part}/post.json", {"ten": item["ten"], "slides": [{"anh": a["id"], "kieu": "vien" if n % 2 else "cat", "tam": [.5, .4], "chu": "" if broken else f"Chữ giả {n}", "nhan": "giây 0", "mo_ta": "giả"}
             for n, a in enumerate(item["anh"])], "chu_thich": {"instagram": "giả", "facebook": "giả", "tiktok": "giả"}, "hashtag": ["#thu", "#giả"], "nhac": ""})
    elif step == "film":
        item = next(c for c in load(folder / "plan.json")["noi_dung"] if c["id"] == part)
        clip = next(a for a in item["anh"] if a.get("khuc"))
        at = clip["khuc"][0][0]
        save(folder / f"videos/{part}/video.json", {"ten": item["ten"], "ngay": "2026-01-01", "chu_de": "giả", "kieu_mo": item["kieu_mo"], "kieu_ket": item["kieu_ket"], "mau": "phim", "toi_dau": .3,
             "ket": {} if broken else {"hinh": .5, "tieng": .5}, "chu_thich": ["giả một", "giả hai", "giả ba"], "hashtag": ["#thu", "#giả"], "dang": {"gio": "tối", "ly_do": "giả"},
             "bia": [{"clip": clip["id"], "tu": at + n * 2, "khung": [.5, 0, 1], "vien": clip.get("vien", False), "chu": f"Bìa *{n}*"} for n in range(3)],
             "canh": [{"clip": clip["id"], "tu": at + n * 2, "dai": d, "khung": [.5, 0, 1], "vien": clip.get("vien", False), **({"chu": [{"t": 0, "chu": "Câu *mở*"}]} if n == 0 else {})} for n, d in enumerate((2, 2, 4))]})
    elif step == "film-check":
        assert (WORK / ident / "out" / part / "soi-01.jpg").is_file(), "phải dựng xong mới soát"
    elif step == "film-fix":
        data = load(folder / f"videos/{part}/video.json")
        data["canh"][0]["chu"][0]["chu"] = "Chữ đã sửa"
        save(folder / f"videos/{part}/video.json", data)
    elif step == "polish":
        assert (WORK / ident / "out" / part / "bang.jpg").is_file(), "phải dựng xong mới soát"
    elif step == "fix":
        data = load(folder / f"contents/{part}/post.json")
        data["slides"][0]["chu"] = "Chữ đã sửa"
        save(folder / f"contents/{part}/post.json", data)
    elif step == "revise":
        data = load(folder / "plan.json")
        data["noi_dung"][0]["trang_thai"] = "bo"
        more = {"ten": "Ý chủ kênh thêm", "loai": "mot-anh", "anh": [{"id": ids[-1], "vai_tro": "giả"}]}
        if select_episode.config(root).get("chi_video"):
            more |= {"loai": "video"} | film(root, ident, len(data["noi_dung"]), data["noi_dung"][0]["anh"])
        data["noi_dung"].append({k: v for k, v in data["noi_dung"][1].items() if k != "id"} | more)
        save(folder / "plan.json", data)
    return {"turns": 0, "secs": 0, "denied": []}
