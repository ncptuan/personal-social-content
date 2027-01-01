#!/usr/bin/env python3
"""Workflow 3: từ một dòng video trong plan tới Pull Request có video dựng xong.

    stage3.py pick [--bai AG-20] [--tu-dong]     chọn video, ghi id và trip vào GITHUB_OUTPUT
    stage3.py fetch AG-20                        tải clip gốc và nhạc từ R2 (bước có khoá R2), rồi soi clip
    stage3.py make AG-20 [--y-sua "…"]           Claude viết kịch bản → dựng → Claude soát → dựng lại → PR
    stage3.py share AG-20                        cất MP4 lên R2 (bước có khoá R2)

Tiến độ nằm ở trips/<chuyến>/videos/<mã>/stage3.json trên nhánh auto/video-<mã>, nên dừng giữa chừng thì chạy lại là đi tiếp.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_step  # noqa: E402
import select_episode  # noqa: E402
import set_status  # noqa: E402
from plan_files import JOBS, LEVELS, alive, load, trip_dir  # noqa: E402
from repo import Repo, say  # noqa: E402
from stage1 import Runner, Stop  # noqa: E402
from stage2 import R2, find, rows  # noqa: E402

MAKE = "working-space/tools/video/make_video.py"
POSTING = ("bia", "chu_thich", "hashtag", "dang", "cong_cu")   # đổi mấy mục này thì không phải dựng lại video
NOTES = ("HÌNH NHẢY", "TRÙNG", "CÓ TIẾNG NÓI", "CHƯA CÓ KLING", "TỐI", "TIẾNG LẶP")
ROUNDS = 2   # số lượt Claude soát bản dựng; lượt sau chỉ chạy khi máy còn báo lỗi


def branch(ident: str, dry: bool = False) -> str:
    return f"{'dryrun' if dry else 'auto'}/video-{ident}"


def pick(root: Path, repo: Repo, ident: str, auto: bool) -> tuple[str, str]:
    if ident:
        trip, status, item = find(root, ident)
        if item["loai"] != "video":
            raise SystemExit(f"{ident} không phải video")
        if item.get("video"):
            raise SystemExit(f"{ident} đã dựng tay ở videos/{item['video']}, không làm lại bằng workflow")
        if status.startswith(("❌", "⏸")) or not alive(item):
            raise SystemExit(f"{ident} đang bị bỏ hoặc tạm hoãn trong plan")
        return ident, trip
    for trip, status, item in rows(root):
        if status.startswith(select_episode.AVAILABLE) and item["loai"] == "video" and alive(item) and not item.get("video") and not (auto and repo.tip(branch(item["id"]))):
            return item["id"], trip
    say("Không còn video nào ⬜ để làm.")
    return "", ""


def needed(root: Path, trip: str, item: dict) -> dict[str, str]:
    """{mã: file trên R2} của clip, ảnh và phần chuyển động của Live Photo."""
    info, out = {p["id"]: p for p in load(trip_dir(root, trip) / "photos.json")["photos"]}, {}
    for i in [*(a["id"] for a in item["anh"]), *item.get("du_phong", [])]:
        for p in (info[i], info.get(info[i].get("motion"))):
            if p:
                out[p["id"]] = p["file"]
    return out


def prepare(root: Path, trip: str, ident: str) -> None:
    done = subprocess.run(["uv", "run", "--script", str(root / MAKE), trip, ident, "--soi"], cwd=root, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"soi clip lỗi: {done.stderr.strip()[-400:]}")
    say(f"- {done.stdout.strip()}")


def fetch(root: Path, ident: str) -> None:
    trip, _, item = find(root, ident)
    work, files = run_step.WORK / trip, needed(root, trip, item)
    (work / "goc").mkdir(parents=True, exist_ok=True)

    def get(prefix: str, names: list[str], to: Path) -> None:
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "ds.txt").write_text("\n".join(names) + "\n", encoding="utf-8")
            done = subprocess.run([*R2, "fetch", prefix, f"{t}/ds.txt", str(to)], capture_output=True, text=True)
        if done.returncode:
            raise SystemExit(f"R2 lỗi: {done.stderr[-300:]}")
    raw = work / "tai"
    get(f"trips/{trip}", list(files.values()), raw)
    lost = [i for i, f in files.items() if not (raw / f).is_file()]
    if lost:
        raise SystemExit(f"Không thấy bản gốc của {', '.join(lost)} trên R2. Video cần clip gốc, bản xem nhỏ không đủ")
    for i, f in files.items():   # dời, không chép: clip gốc có khi hơn 1 GB
        (raw / f).replace(work / "goc" / f"{i}{Path(f).suffix.lower()}")
    get(f"work/{trip}/previews", [f"{i}.jpg" for i in files], work / "previews")
    get(f"work/{trip}/strips", [f"{i}.jpg" for i in files], work / "strips")   # chuyến nhập trước 31/12/2026 chưa có, lát nữa tự làm
    get("nhac", [b["file"] for b in load(root / "working-space/tools/video/nhac.json")["bai"]], run_step.WORK / "nhac")
    say(f"{len(files)} file gốc cho {ident}, {len(list((run_step.WORK / 'nhac').glob('*')))} bài nhạc")
    prepare(root, trip, ident)


class Film(Runner):
    def __init__(self, root: Path, repo: Repo, run, trip: str, ident: str, dry: bool):
        rel = f"working-space/trips/{trip}"
        self.item, self.folder, self.table, self.notes, self.made = ident, root / rel / "videos" / ident, root / rel / "plan.md", [], ("", "")
        super().__init__(root, repo, run, branch(ident, dry), trip, self.folder / "stage3.json", [f"{rel}/videos/{ident}", f"{rel}/plan.md"], dry)

    def open(self) -> None:
        self.repo.open(self.branch)
        if self.state_file.is_file():
            self.state = load(self.state_file)
            self.state["failed"] = {}   # chạy lại bằng tay là đồng ý thử tiếp

    def render(self) -> None:
        """Dựng khi kịch bản đã đổi. Máy dựng chê kịch bản (chữ quá dài, nhạc quá ngắn…) thì cho Claude sửa một lần."""
        for attempt in (1, 2):
            d = load(self.folder / "video.json")
            mark = tuple(hashlib.sha1(json.dumps(x, sort_keys=True).encode()).hexdigest() for x in ({k: v for k, v in d.items() if k not in POSTING}, d["bia"]))
            if mark == self.made:
                return
            only = ["--bia"] if mark[0] == self.made[0] else []   # chỉ ảnh bìa đổi
            done = subprocess.run(["uv", "run", "--script", str(self.root / MAKE), self.id, self.item, *only], cwd=self.root, capture_output=True, text=True)
            if done.returncode == 0:
                break
            why = done.stderr.strip()[-500:]
            if attempt == 2:
                raise Stop(f"dựng video lỗi: {why}")
            self.do(f"repair-{1 + sum(k.startswith('repair-') for k in self.state['done'])}", "film-fix", self.item, f"Máy dựng không chạy được kịch bản này và báo:\n{why}\nSửa đúng chỗ gây lỗi.")
        self.made, lines = mark, done.stdout.strip().splitlines()
        if only:
            say("- làm lại ảnh bìa")
            return
        self.notes = [x for x in lines if x.startswith(NOTES)]
        say(f"- dựng xong: {lines[-1].split(': ', 1)[-1]}" + (f" Máy báo {len(self.notes)} điều." if self.notes else " Máy không báo gì."))

    def told(self) -> str:
        return ("Máy dựng báo những điều dưới đây, phải sửa cho hết:\n- " + "\n- ".join(self.notes)) if self.notes else "Máy dựng không báo lỗi nào."

    def look(self, key: str) -> None:
        self.do(key, "film-check", self.item, self.told())
        self.render()

    def run(self, wish: str) -> str:
        try:
            self.do("film", "film", self.item)
            self.render()
            for n in range(1, ROUNDS + 1):
                if f"check-{n}" not in self.state["done"] and (n == 1 or self.notes) and not (wish and n > 1):
                    self.look(f"check-{n}")
            if wish:
                n = 1 + sum(k.startswith("fix-") for k in self.state["done"])
                self.do(f"fix-{n}", "film-fix", self.item, f"Ý chủ kênh, thắng mọi góp ý trước:\n{wish}")
                self.state["done"][f"fix-{n}"]["y"] = wish
                self.render()
                self.look(f"recheck-{n}")
            for f in sorted((run_step.WORK / self.id / "out" / self.item).glob("bia-*.jpg")):   # repo public: ảnh bìa chỉ vào git sau khi đã soát
                shutil.copy(f, self.folder / f.name)
            # merge nhánh này = duyệt, nên trạng thái trên nhánh là "đã duyệt"
            self.table.write_text(set_status.set_status(self.table.read_text(encoding="utf-8"), self.item, "✅ đã duyệt"), encoding="utf-8")
            self.save("video hoàn chỉnh")
            return ""
        except Stop as stop:
            return str(stop)

    def covers(self, items: list[dict]) -> list[str]:
        """Ba ảnh bìa đặt cạnh nhau. Link theo mã commit, để sửa ảnh thì PR không hiện ảnh cũ trong bộ nhớ đệm."""
        base = f"https://github.com/{os.environ.get('GITHUB_REPOSITORY', '')}/raw/{self.repo.git('rev-parse', 'HEAD')}/{self.folder.relative_to(self.root).as_posix()}"
        said = [(c.get("chu") or "không chữ").replace("|", " ").replace("*", "") for c in items]
        return ["| " + " | ".join(f"{n}. {x}" for n, x in enumerate(said, 1)) + " |", "|" + "---|" * len(said),
                "| " + " | ".join(f'<img src="{base}/bia-{n}.jpg" width="220">' for n in range(1, len(said) + 1)) + " |"]

    def report(self, why: str) -> tuple[str, str]:
        _, _, item = find(self.root, self.item)
        tag, out = ("[CHẠY THỬ] " if self.dry else "") + ("[DỞ DANG] " if why else "[CẦN XEM] " if self.notes else ""), []
        if why:
            out += [f"**Chưa xong, đừng merge.** {why}", ""]
        elif (f := self.folder / "video.json").is_file():
            d = load(f)
            beat, at = (d.get("nhac") or {}).get("phach") or 1, 0.0
            if self.notes:
                out += ["**Máy còn báo, xem kỹ trước khi đăng:**", *[f"- {x}" for x in self.notes], ""]
            out += ["| Giây | Tư liệu | Dài | Chữ |", "|---|---|---|---|"]
            for s in d["canh"]:
                long = s.get("dai") or s["phach"] * beat
                said = " / ".join(str(c.get("chu", "")).replace("|", " ").replace("*", "") for c in [*s.get("chu", []), *s.get("tua", [])])
                out.append(f"| {at:.1f} | {s.get('clip') or s.get('anh')} | {long:.1f} | {said} |")
                at += long
            song = (d.get("nhac") or {}).get("ten") or (d.get("nhac") or {}).get("file") or "không có, chỉ tiếng thật"
            out += ["", f"**Nhạc:** {song}", "", "## Bộ đăng bài", "", "**Ảnh bìa**, chọn một (bấm vào ảnh để tải):", "", *self.covers(d["bia"]),
                    "", "**Chú thích**, chọn một:", *[x for c in d["chu_thich"] for x in ("", "```text", c.replace("```", ""), "", " ".join(d["hashtag"]), "```")],
                    "", f"**Giờ đăng gợi ý:** {d['dang']['gio']}. {d['dang']['ly_do']}",
                    "", "**Nhãn AI:** " + ("có cảnh AI, **phải bật nhãn nội dung AI** khi đăng." if any(s.get("kling") for s in d["canh"]) else "không cần, video không có cảnh AI."), "", "Claude không nghe được: bạn nghe lại tiếng và nhạc một lần trước khi đăng."]
        if needs := [*item.get("cong_cu", []), *(load(self.folder / "video.json").get("cong_cu", []) if (self.folder / "video.json").is_file() else [])]:
            out += ["", "**Công cụ ngoài có thể làm video này đẹp hơn** (bản này chưa dùng):", *[f"- {JOBS[t['viec']]}, {LEVELS[t['muc']]}: {t['de_lam_gi']}" for t in needs]]
        for title, items in (("Cần bạn xác nhận", item.get("can_xac_nhan", [])), ("Lưu ý", item.get("canh_bao", []))):
            if items:
                out += ["", f"**{title}:**", *[f"- {x}" for x in items]]
        out += ["", f"**Merge = duyệt video**, và video kế tiếp tự chạy. Chưa ưng thì chạy lại workflow \"3. Làm video\" với mã `{self.item}` và gõ vào ô \"Ý muốn sửa\"."]
        return f"{tag}Video {self.item}: {item['ten']}", "\n".join(out)


def share(root: Path, ident: str) -> None:
    trip = find(root, ident)[0]
    subprocess.run([*R2, "put", str(run_step.WORK / trip / "out" / ident / f"{ident}.mp4"), f"out/{trip}/{ident}.mp4"], check=True, capture_output=True)
    # repo public: không để link xem video trong PR
    body = f"Video nằm trên R2. Tải về Downloads và mở xem:\n\n```sh\nsh working-space/tools/ci/r2.sh video {trip} {ident}\n```\n\nLệnh cũng in một link sống 7 ngày để mở trên điện thoại."
    subprocess.run(["gh", "pr", "comment", branch(ident), "--body", body], cwd=root, check=True, capture_output=True)
    say("Đã cất video lên R2")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("việc", choices=["pick", "fetch", "make", "share"])
    ap.add_argument("ma", nargs="?", default="")
    ap.add_argument("--bai", default="")
    ap.add_argument("--tu-dong", action="store_true", help="chạy sau khi merge: bỏ qua video đang có nhánh")
    ap.add_argument("--y-sua", default="")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-remote", action="store_true")
    ap.add_argument("--root", type=Path, default=HERE.parents[2])
    a = ap.parse_args()
    job, root, ident = getattr(a, "việc"), a.root.resolve(), (a.ma or a.bai).strip().upper()
    if ident and not re.fullmatch(r"[A-Z]+-\d+", ident) or (job != "pick" and not ident):
        raise SystemExit("Mã video có dạng AG-20")
    repo = Repo(root, not a.no_remote)
    if job == "pick":
        found, trip = pick(root, repo, ident, a.tu_dong)
        if found:
            say(f"## Video {found} ({trip})")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
                f.write(f"id={found}\ntrip={trip}\n")
        return 0
    if job in ("fetch", "share"):
        (fetch if job == "fetch" else share)(root, ident)
        return 0
    repo.must_be_clean()
    if a.dry_run:
        import fake_claude
        runner = fake_claude.run
    else:
        runner = run_step.run
    film = Film(root, repo, runner, find(root, ident)[0], ident, a.dry_run)
    film.open()
    why = film.run(a.y_sua.strip())
    if why:
        say(f"\n**Dừng:** {why}")
        film.save("dừng giữa chừng")
    repo.pull_request(film.branch, *film.report(why))
    return 1 if why else 0


if __name__ == "__main__":
    sys.exit(main())
