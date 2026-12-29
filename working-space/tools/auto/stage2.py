#!/usr/bin/env python3
"""Workflow 2: từ một dòng của plan đã duyệt tới Pull Request có bài hoàn chỉnh (ảnh đã dựng, chữ, chú thích).

    stage2.py pick [--bai AG-01] [--tu-dong]       chọn bài, ghi `id` và `trip` ra $GITHUB_OUTPUT
    stage2.py fetch AG-01                          lấy ảnh gốc của bài từ R2 (bước duy nhất cần khoá trước Claude)
    stage2.py make AG-01 [--y-sua "…"]             viết, dựng, soát, dựng lại, mở Pull Request
    stage2.py share AG-01                          cất bài đã dựng lên R2 và ghi cách mở vào Pull Request

Nhánh auto/<mã bài>, tiến độ ở contents/<mã bài>/stage2.json. Merge Pull Request = duyệt bài, và bài kế tiếp tự chạy.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checks  # noqa: E402
import run_step  # noqa: E402
import select_episode  # noqa: E402
import set_status  # noqa: E402
from plan_files import load, trip_dir  # noqa: E402
from repo import Repo, say  # noqa: E402
from stage1 import Runner, Stop  # noqa: E402

R2 = ["sh", str(HERE.parent / "ci/r2.sh")]


def rows(root: Path):
    """Mọi dòng của các bảng plan, theo thứ tự đăng: (chuyến, trạng thái, nội dung trong plan.json)."""
    for f in select_episode.planning_files(root):
        items = {c["id"]: c for c in load(f.parent / "plan.json")["noi_dung"]}
        for r in select_episode.read_rows(f):
            yield f.parent.name, r["status"], items[r["id"]]


def find(root: Path, ident: str) -> tuple[str, str, dict]:
    for row in rows(root):
        if row[2]["id"] == ident:
            return row
    raise SystemExit(f"Không có bài {ident} trong plan nào trên main")


def pick(root: Path, repo: Repo, ident: str, auto: bool) -> tuple[str, str]:
    if ident:
        trip, status, item = find(root, ident)
        if not checks.can_make(item):
            raise SystemExit(f"{ident} là video hoặc có clip. Workflow này mới làm được bài toàn ảnh")
        if status.startswith("❌"):
            raise SystemExit(f"{ident} đã bị bỏ trong plan")
        return ident, trip
    for trip, status, item in rows(root):
        if status.startswith(select_episode.AVAILABLE) and checks.can_make(item) and not (auto and repo.tip(f"auto/{item['id']}")):
            return item["id"], trip
    say("Không còn bài ảnh nào ⬜ để làm. Bài video và bài có clip đang chờ phần dựng video.")
    return "", ""


def fetch(root: Path, ident: str) -> None:
    trip, _, item = find(root, ident)
    work, want = run_step.WORK / trip, [a["id"] for a in item["anh"]] + item.get("du_phong", [])
    files = {p["id"]: p["file"] for p in checks.photos(root, trip) if p["id"] in want}
    with tempfile.TemporaryDirectory() as t:
        def get(prefix: str, names: list[str], to: Path, must: bool) -> None:
            (Path(t) / "ds.txt").write_text("\n".join(names) + "\n", encoding="utf-8")
            done = subprocess.run([*R2, "fetch", prefix, f"{t}/ds.txt", str(to)], capture_output=True, text=True)
            if done.returncode and must:
                raise SystemExit(f"R2 lỗi: {done.stderr[-300:]}")
        get(f"work/{trip}/previews", [f"{i}.jpg" for i in files], work / "previews", True)
        get(f"trips/{trip}", list(files.values()), Path(t) / "goc", False)   # bạn đã xoá ảnh gốc thì dùng bản xem
        (work / "goc").mkdir(parents=True, exist_ok=True)
        got = 0
        for i, f in files.items():
            if (there := Path(t) / "goc" / f).is_file():
                (work / "goc" / f"{i}{there.suffix.lower()}").write_bytes(there.read_bytes())
                got += 1
    lost = [i for i in files if not (work / "previews" / f"{i}.jpg").is_file()]
    if lost:
        raise SystemExit(f"Thiếu bản xem của {', '.join(lost)}. Chạy lại workflow 1")
    say(f"{len(files)} ảnh cho {ident}, {got} bản gốc")


class Post(Runner):
    def __init__(self, root: Path, repo: Repo, run, trip: str, ident: str, dry: bool):
        self.item, self.folder = ident, trip_dir(root, trip) / "contents" / ident
        rel = f"working-space/trips/{trip}"
        super().__init__(root, repo, run, f"{'dryrun' if dry else 'auto'}/{ident}", trip, self.folder / "stage2.json", [f"{rel}/contents/{ident}", f"{rel}/plan.md"], dry)
        self.table = root / rel / "plan.md"

    def open(self) -> None:
        self.repo.open(self.branch)
        if self.state_file.is_file():
            self.state = load(self.state_file)

    def render(self) -> None:
        done = subprocess.run(["uv", "run", "--script", str(self.root / "working-space/tools/photo/make_post.py"), self.id, self.item], cwd=self.root, capture_output=True, text=True)
        if done.returncode:
            raise Stop(f"dựng ảnh lỗi: {done.stderr.strip()[-300:]}")
        say(f"- {done.stdout.strip()}")

    def run(self, wish: str) -> str:
        try:
            self.do("write", "write", self.item)
            self.render()
            if "polish" not in self.state["done"]:
                self.do("polish", "polish", self.item)
                self.render()
            if wish:
                n = 1 + sum(k.startswith("fix-") for k in self.state["done"])
                self.do(f"fix-{n}", "fix", self.item, f"Ý chủ kênh, thắng mọi góp ý trước:\n{wish}")
                self.state["done"][f"fix-{n}"]["y"] = wish
                self.render()
            # merge nhánh này = duyệt, nên trạng thái trên nhánh là "đã duyệt"
            self.table.write_text(set_status.set_status(self.table.read_text(encoding="utf-8"), self.item, "✅ đã duyệt"), encoding="utf-8")
            self.save("bài hoàn chỉnh")
            return ""
        except Stop as stop:
            return str(stop)

    def report(self, why: str) -> tuple[str, str]:
        _, _, item = find(self.root, self.item)
        tag, out = ("[CHẠY THỬ] " if self.dry else "") + ("[DỞ DANG] " if why else ""), []
        if why:
            out += [f"**Chưa xong, đừng merge.** {why}", ""]
        elif (f := self.folder / "post.json").is_file():
            post = load(f)
            out += ["| Slide | Ảnh | Nhãn | Chữ trên ảnh |", "|---|---|---|---|"]
            out += [f"| {n} | {s['anh']} | {s.get('nhan') or ''} | {(s.get('chu') or '').replace(chr(10), ' ')} |" for n, s in enumerate(post["slides"], 1)]
            for key in ("instagram", "facebook", "tiktok"):
                out += ["", f"**{key.capitalize()}**", "", post["chu_thich"][key]]
            out += ["", " ".join(f"`{h}`" for h in post["hashtag"])]
        for title, items in (("Cần bạn xác nhận", item.get("can_xac_nhan", [])), ("Lưu ý", item.get("canh_bao", []))):
            if items:
                out += ["", f"**{title}:**", *[f"- {x}" for x in items]]
        out += ["", f"**Merge = duyệt bài**, và bài kế tiếp tự chạy. Chưa ưng thì chạy lại workflow \"2. Làm nội dung\" với mã `{self.item}` và gõ vào ô \"Ý muốn sửa\"."]
        return f"{tag}{self.item}: {item['ten']}", "\n".join(out)


def share(root: Path, ident: str) -> None:
    trip = find(root, ident)[0]
    out = run_step.WORK / trip / "out" / ident
    with tempfile.TemporaryDirectory() as t:
        pack = Path(t) / f"{ident}.zip"
        with zipfile.ZipFile(pack, "w") as z:
            for f in sorted(out.iterdir()):
                if f.name != "bang.jpg":
                    z.write(f, f.name)
        for source, name in ((pack, f"{ident}.zip"), (out / "xem.html", f"{ident}.html")):
            subprocess.run([*R2, "put", str(source), f"out/{trip}/{name}"], check=True, capture_output=True)
    # repo public: không để link xem ảnh trong PR
    body = f"Ảnh đã dựng nằm trên R2. Tải về Downloads và mở xem:\n\n```sh\nsh working-space/tools/ci/r2.sh bai {trip} {ident}\n```\n\nLệnh cũng in một link sống 7 ngày để mở trên điện thoại."
    subprocess.run(["gh", "pr", "comment", f"auto/{ident}", "--body", body], cwd=root, check=True, capture_output=True)
    say("Đã cất bài lên R2")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("việc", choices=["pick", "fetch", "make", "share"])
    ap.add_argument("ma", nargs="?", default="")
    ap.add_argument("--bai", default="")
    ap.add_argument("--tu-dong", action="store_true", help="chạy sau khi merge: bỏ qua bài đang có nhánh")
    ap.add_argument("--y-sua", default="")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-remote", action="store_true")
    ap.add_argument("--root", type=Path, default=HERE.parents[2])
    a = ap.parse_args()
    job, root, ident = getattr(a, "việc"), a.root.resolve(), (a.ma or a.bai).strip().upper()
    if ident and not re.fullmatch(r"[A-Z]+-\d+", ident) or (job != "pick" and not ident):
        raise SystemExit("Mã bài có dạng AG-01")
    repo = Repo(root, not a.no_remote)
    if job == "pick":
        found, trip = pick(root, repo, ident, a.tu_dong)
        if found:
            say(f"## {found} ({trip})")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
                f.write(f"id={found}\ntrip={trip}\n")
        return 0
    if job == "fetch":
        fetch(root, ident)
        return 0
    if job == "share":
        share(root, ident)
        return 0
    repo.must_be_clean()
    if a.dry_run:
        import fake_claude
        runner = fake_claude.run
    else:
        runner = run_step.run
    post = Post(root, repo, runner, find(root, ident)[0], ident, a.dry_run)
    post.open()
    why = post.run(a.y_sua.strip())
    if why:
        say(f"\n**Dừng:** {why}")
        post.save("dừng giữa chừng")
    repo.pull_request(post.branch, *post.report(why))
    return 1 if why else 0


if __name__ == "__main__":
    sys.exit(main())
