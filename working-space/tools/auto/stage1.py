#!/usr/bin/env python3
"""Workflow 1: từ ảnh đã nhập của một chuyến tới Pull Request có plan tổng và brief của từng nội dung.

    stage1.py --chuyen da-lat-2026 [--y-sua "bỏ DL-03, …"] [--dry-run] [--no-remote] [--stop-after BƯỚC] [--redo BƯỚC,BƯỚC]

Chạy photo/ingest.py trước: script này chỉ đọc kết quả của nó ở $TRIP_WORK/<chuyến>, và không cần khoá R2.
Tiến độ nằm ở trips/<chuyến>/auto/stage1.json trên nhánh auto/<chuyến>-plan, được đẩy lên sau từng bước, nên dừng giữa chừng
thì chạy lại với đúng tên chuyến là đi tiếp. Merge Pull Request = duyệt plan.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checks  # noqa: E402
import plan_files  # noqa: E402
import run_step  # noqa: E402
import select_episode  # noqa: E402
from repo import Repo, say  # noqa: E402
from run_step import StepFailed  # noqa: E402

ORDER = ["look", "map", "ideas", "score", "plan", "review"]


class Stop(Exception):
    """Việc đã lưu, lần chạy dừng ở đây."""


class Runner:
    """Chạy từng bước, kiểm, ghi tiến độ và lưu. Chép từ ai-media-content."""

    def __init__(self, root: Path, repo: Repo, run, branch: str, ident: str, state_file: Path | None, paths: list[str], dry: bool):
        self.root, self.repo, self.call, self.branch, self.id, self.dry = root, repo, run, branch, ident, dry
        self.state_file, self.paths = state_file, paths
        self.claude = select_episode.config(root)["claude"]
        self.private = Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()) / f"trip-{ident}"
        self.state: dict = {"id": ident, "dry_run": dry, "done": {}, "failed": {}}

    def save(self, message: str) -> None:
        if self.state_file:
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            self.state_file.write_text(json.dumps(self.state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        if stray := self.repo.save(self.branch, self.paths, f"{self.id}: {message}"):
            say(f"  - trả lại file ngoài phạm vi: {', '.join(stray[:6])}")

    def do(self, key: str, step: str, part: str = "", note: str = "") -> dict:
        """Chạy một bước một lần. Bước đã xong thì trả kết quả cũ."""
        done, failed = self.state["done"], self.state["failed"]
        if key in done:
            return done[key]
        if failed.get(key, 0) >= 2:
            raise Stop(f"bước {key} đã lỗi 2 lần chạy. Xem lý do rồi chạy lại với redo={key}")
        extra = note
        for attempt in (1, 2):
            try:
                ran = self.call(self.root, step, self.id, self.claude, self.private / f"{key}-{attempt}.jsonl", part, extra)
                found = checks.CHECKS[step](self.root, self.id, part) or {}
                break
            except checks.NotMet as exc:
                kind, why = "check", str(exc)
                extra = f"{note}\n\nBước này vừa chạy xong nhưng chưa qua phép kiểm dưới đây. Đọc những gì đã có và chỉ sửa đúng chỗ đó:\n{why}"
            except StepFailed as exc:
                kind, why = exc.kind, str(exc)
            if attempt == 2 or kind in ("quota", "auth", "other"):
                if kind not in ("quota", "auth"):   # hết hạn mức hay hết đăng nhập không phải lỗi của bước
                    failed[key] = failed.get(key, 0) + 1
                self.save(f"dừng ở {key}")
                raise Stop(f"bước {key} dừng ({kind}): {why}")
            say(f"  - {key}: chưa đạt ({kind}), làm lại một lần. Lý do: {' '.join(why.split())[:300]}")
        failed.pop(key, None)
        done[key] = found | {k: ran[k] for k in ("turns", "secs") if k in ran}
        say(f"- {key}: xong · {ran.get('turns', 0)} lượt, {ran.get('secs', 0)} giây" + (f" · bị chặn quyền: {', '.join(ran['denied'])}" if ran.get("denied") else ""))
        self.save(key)
        return done[key]


class Trip(Runner):
    def __init__(self, root: Path, repo: Repo, run, trip: str, dry: bool, stop_after: str, redo: list[str]):
        self.folder, self.work = plan_files.trip_dir(root, trip), run_step.WORK / trip
        self.stop_after, self.redo = stop_after, redo
        super().__init__(root, repo, run, f"{'dryrun' if dry else 'auto'}/{trip}-plan", trip, self.folder / "auto/stage1.json",
                         [f"working-space/trips/{trip}"], dry)

    def open(self) -> None:
        """Sang nhánh, lấy tiến độ cũ, rồi chép kết quả nhập ảnh vào repo (chỉ số đo: ảnh và notes.txt ở ngoài git)."""
        self.repo.open(self.branch)
        if self.state_file.is_file():
            self.state = json.loads(self.state_file.read_text(encoding="utf-8"))
        self.folder.mkdir(parents=True, exist_ok=True)
        shutil.copy(self.work / "photos.json", self.folder / "photos.json")
        done, failed = self.state["done"], self.state["failed"]
        for name in self.redo:   # làm lại một bước thì các bước sau nó cũng phải làm lại
            step = name.split("-")[0]
            if step not in ORDER:
                raise SystemExit(f"redo: không có bước {name}. Các bước: {', '.join(ORDER)}")
            after = ORDER[ORDER.index(step) + 1:]
            for k in [*done, *failed]:
                if k == name or (name == step and k.startswith(f"{step}-")) or k.split("-")[0] in after:
                    done.pop(k, None)
                    failed.pop(k, None)

    def reached(self, name: str) -> None:
        if name == self.stop_after and name != ORDER[-1]:
            raise Stop(f"dừng sau {name} theo yêu cầu")

    def look(self) -> None:
        """Mỗi phiên nhìn 200 ảnh. Thêm ảnh mới thì chỉ phần có ảnh mới bị nhìn lại."""
        done, sheets = self.state["done"], json.loads((self.folder / "photos.json").read_text(encoding="utf-8"))["sheets"]
        for part, ids in checks.parts(self.root, self.id).items():
            key, mark = f"look-{part}", hashlib.sha1(" ".join(ids).encode()).hexdigest()[:10]
            if key in done and done[key].get("anh") != mark:
                done.pop(key)
            first = (int(part) - 1) * checks.SHEETS_PER_PART
            mine = [f"sheet-{n + 1:02d}.jpg ({s[0]} đến {s[-1]}, {len(s)} ảnh)" for n, s in enumerate(sheets)][first:first + checks.SHEETS_PER_PART]
            self.do(key, "look", part, "Các bảng của phần này:\n- " + "\n- ".join(mine))
            if done[key].get("anh") != mark:
                done[key]["anh"] = mark
                self.save(key)
        checks.merge_catalog(self.root, self.id)
        self.save("gộp catalog")

    def publish(self, why: str) -> None:
        plan_files.render(self.root, self.id)
        self.save(why)

    def told(self) -> str:
        """Điều chủ kênh đã trả lời ở các lần sửa trước, để làm lại plan mà không hỏi lại hay mất sự thật."""
        said = [v["y"] for k, v in self.state["done"].items() if k.startswith("revise-") and v.get("y")]
        return ("\n\nChủ kênh đã nói ở các lần trước. Lấy những gì là sự thật về chuyến đi; phần nói về bài, ảnh, thứ tự cũ mà trái luật kênh hiện tại thì theo luật kênh:\n- "
                + "\n- ".join(said)) if said else ""

    def run(self, wish: str) -> str:
        """Trả lý do dừng, hoặc chuỗi rỗng khi làm xong hết."""
        try:
            self.look()
            self.reached("look")
            self.do("map", "map")
            self.reached("map")
            for angle, what in checks.ANGLES.items():
                self.do(f"ideas-{angle}", "ideas", angle, f"Góc nhìn của phiên này: {what}.{self.told()}")
            self.reached("ideas")
            self.do("score", "score")
            self.reached("score")
            self.do("plan", "plan", note=self.told())
            self.publish("bảng plan")
            self.reached("plan")
            self.do("review", "review", note=self.told())
            self.publish("bảng plan sau phản biện")
            if wish:
                n = 1 + sum(k.startswith("revise-") for k in self.state["done"])
                before = (self.folder / "plan.json").read_text(encoding="utf-8")
                try:
                    self.do(f"revise-{n}", "revise", note=f"Ý chủ kênh, thắng mọi góp ý trước:\n{wish}")
                except Stop:   # sửa hỏng thì plan cũ vẫn nguyên
                    (self.folder / "plan.json").write_text(before, encoding="utf-8")
                    self.save("trả lại plan trước khi sửa")
                    raise
                self.state["done"][f"revise-{n}"]["y"] = wish   # để chuyến sau học gu của chủ kênh
                self.publish(f"sửa theo ý chủ kênh lần {n}")
            return ""
        except Stop as stop:
            return str(stop)

    def report(self, why: str) -> tuple[str, str]:
        rel, tag = f"working-space/trips/{self.id}", ("[CHẠY THỬ] " if self.dry else "") + ("[DỞ DANG] " if why else "")
        n = len(checks.photos(self.root, self.id))
        out = [f"**Chuyến {self.id}**: {n} ảnh và clip", ""]
        clips = [p for p in checks.photos(self.root, self.id) if "secs" in p]
        if tiny := sum(map(checks.small, clips)):
            out += [f"**{tiny}/{len(clips)} clip là bản nhỏ (dưới 720p).** Còn bản gốc thì đưa lên R2 trước khi merge. Không còn thì vẫn làm được: máy tự khử vỡ khối và đặt clip ngang trong khung.", ""]
        count = 0
        if why:
            out += [f"**Chưa xong.** {why}", ""]
        if (table := self.folder / "plan.md").is_file():
            plan = json.loads((self.folder / "plan.json").read_text(encoding="utf-8"))
            live = [c for c in plan["noi_dung"] if plan_files.alive(c)]
            count = len(live)
            out += [line for line in table.read_text(encoding="utf-8").replace("](contents/", f"](https://github.com/{os.environ.get('GITHUB_REPOSITORY', '')}/blob/{self.branch}/{rel}/contents/").split("## Công cụ ngoài")[0].splitlines() if line.startswith("|")]
            if "## Công cụ ngoài" in (text := table.read_text(encoding="utf-8")):
                out += ["", "**" + text.split("## ")[-1].replace("\n", "**\n", 1).strip()]
            if asks := [f"- {c.get('id') or c.get('ten')}: {a}" for c in live for a in c.get("can_xac_nhan", [])]:
                out += ["", "**Cần bạn xác nhận:**", *asks]
        out += ["", "**Merge = duyệt plan.** Chưa ưng thì chạy lại workflow với cùng tên chuyến và gõ vào ô \"Ý muốn sửa\". "
                f"Xem lý do chọn và bỏ: `{rel}/ideas.json`, `{rel}/review.md`."]
        return f"{tag}Plan {self.id}: {count} nội dung", "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--chuyen", required=True, help="tên thư mục trong trips/ trên R2")
    ap.add_argument("--y-sua", default="", help="điều muốn sửa ở plan đã có")
    ap.add_argument("--dry-run", action="store_true", help="dùng Claude giả")
    ap.add_argument("--no-remote", action="store_true", help="không đẩy nhánh, không mở PR")
    ap.add_argument("--stop-after", default="", choices=["", *ORDER])
    ap.add_argument("--redo", default="", help="làm lại từ các bước này, cách nhau bằng dấu phẩy")
    ap.add_argument("--root", type=Path, default=HERE.parents[2])
    a = ap.parse_args()
    root, trip = a.root.resolve(), a.chuyen.strip()
    if not re.fullmatch(r"[a-z0-9]+([-_][a-z0-9]+)*", trip):
        raise SystemExit("Tên chuyến chỉ gồm chữ thường không dấu, số, gạch nối và gạch dưới, ví dụ da-lat-2026")
    if not (run_step.WORK / trip / "photos.json").is_file():
        raise SystemExit("Chưa nhập ảnh. Chạy photo/ingest.py trước")
    repo = Repo(root, not a.no_remote)
    repo.must_be_clean()
    if a.dry_run:
        import fake_claude
        runner = fake_claude.run
    else:
        runner = run_step.run
    job = Trip(root, repo, runner, trip, a.dry_run, a.stop_after, [s.strip() for s in a.redo.split(",") if s.strip()])
    job.open()
    say(f"## Phân tích {trip}")
    why = job.run(a.y_sua.strip())
    if why:
        say(f"\n**Dừng:** {why}")
    asked_to_stop = bool(a.stop_after) and "theo yêu cầu" in why
    repo.pull_request(job.branch, *job.report(why))
    return 1 if why and not asked_to_stop else 0


if __name__ == "__main__":
    sys.exit(main())
