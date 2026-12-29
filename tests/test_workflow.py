"""Chạy khô workflow 1 trên một bản sao của repo, với ảnh tự vẽ và Claude giả."""
import json, os, random, re, shutil, subprocess, sys
from pathlib import Path

import pytest
import yaml
from PIL import Image, ImageDraw

GOC = Path(__file__).resolve().parents[1]
T = "working-space/tools"
CH = "da-lat-2026"
DIR = f"working-space/trips/{CH}"


def git(root, *a):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def ve(f, n, gio, chep=0):
    r = random.Random(n)
    im = Image.new("RGB", (900, 600), tuple(r.randrange(256) for _ in range(3)))
    d = ImageDraw.Draw(im)
    for _ in range(40):
        x, y = r.randrange(900), r.randrange(600)
        d.rectangle([x, y, x + r.randrange(20, 200), y + r.randrange(20, 200)], fill=tuple(r.randrange(256) for _ in range(3)))
    d.point((5 + chep, 5), fill="red")
    ex = im.getexif(); ex[0x0110] = "X-E4"; ex.get_ifd(0x8769)[0x9003] = gio
    ex.get_ifd(0x8825)[1] = "N"
    f.parent.mkdir(parents=True, exist_ok=True)
    im.save(f, exif=ex, quality=95)


@pytest.fixture(scope="session")
def anh(tmp_path_factory):
    """60 ảnh khác nhau, 3 tấm chụp liền, 1 ảnh yêu thích, 1 RAW, 1 file hỏng."""
    d = tmp_path_factory.mktemp("anh")
    for n in range(60):
        ve(d / f"DSCF{n:04d}.JPG", n, f"2026:11:{1 + n // 30:02d} {6 + n % 30 // 3:02d}:{n % 3 * 15:02d}:00")
    for c in (1, 2):
        ve(d / f"DSCF90{c}.JPG", 7, f"2026:11:01 08:15:0{c}", c)
    (d / "yeu-thich").mkdir()
    shutil.copy(d / "DSCF0050.JPG", d / "yeu-thich/DSCF0050.JPG")
    (d / "DSCF0001.RAF").write_bytes(b"raw"); (d / "hong.jpg").write_bytes(b"khong phai anh")
    (d / "notes.txt").write_text("Leo đồi lúc 5 giờ sáng.")
    return d


@pytest.fixture(scope="session")
def mau(tmp_path_factory):
    d = tmp_path_factory.mktemp("mau") / "repo"; d.mkdir()
    for x in (".claude", ".github", "tests", "working-space", "CLAUDE.md", ".gitignore"):
        (shutil.copytree(GOC / x, d / x, ignore=shutil.ignore_patterns("__pycache__", "trips")) if (GOC / x).is_dir() else shutil.copy(GOC / x, d / x))
    git(d, "init", "-q", "-b", "main"); git(d, "add", "-A"); git(d, "commit", "-qm", "gốc")
    return d


@pytest.fixture
def repo(mau, tmp_path, anh, monkeypatch):
    git(tmp_path, "clone", "-q", str(mau), "r")
    monkeypatch.setenv("TRIP_WORK", str(tmp_path / "anh"))
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    nhap(tmp_path / "r", anh)
    return tmp_path / "r"


def nhap(root, src):
    r = subprocess.run(["uv", "run", "--script", f"{T}/photo/ingest.py", CH, "--src", str(src)], cwd=root, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def chay(root, *a, **env):
    r = subprocess.run([sys.executable, "-B", f"{T}/auto/stage1.py", "--dry-run", "--no-remote", "--chuyen", CH, *a], cwd=root, capture_output=True, text=True, env=os.environ | env)
    return r.returncode, r.stdout + r.stderr


def doc(root, ten):
    return json.loads((root / DIR / ten).read_text())


def test_nhap_anh(repo, anh):
    work = Path(os.environ["TRIP_WORK"]) / CH
    d = json.loads((work / "photos.json").read_text()); p = {x["file"]: x for x in d["photos"]}
    assert len(p) == 62 and [len(s) for s in d["sheets"]] == [25, 25, 12]
    assert p["DSCF0050.JPG"]["fav"] and sum(x["fav"] for x in p.values()) == 1
    lien = [p[f"DSCF{n}.JPG"] for n in ("0007", "901", "902")]
    assert len({x["group"] for x in lien}) == 1 and sorted(x["rank"] for x in lien) == [1, 2, 3]
    assert max(x["of"] for x in p.values()) == 3                       # ảnh khác nhau không bị gom
    assert {s["file"] for s in d["skipped"]} == {"DSCF0001.RAF", "hong.jpg", "yeu-thich/DSCF0050.JPG"}
    with Image.open(work / "previews/p0001.jpg") as im:
        assert not im.getexif()                                        # bản xem không còn GPS
    # thêm một ảnh chụp sớm nhất và xoá một ảnh: mã cũ không đổi, ảnh đã xoá vẫn giữ
    them = work.parent / "them"; shutil.copytree(anh, them)
    ve(them / "MOI.JPG", 999, "2026:10:01 00:00:00"); (them / "DSCF0003.JPG").unlink()
    assert "2 mới" in nhap(repo, them)                                 # ảnh mới, và file hỏng được thử lại
    d2 = json.loads((work / "photos.json").read_text()); q = {x["file"]: x for x in d2["photos"]}
    assert q["MOI.JPG"]["id"] == "p0063" and d2["photos"][0]["id"] == "p0063" and q["DSCF0003.JPG"]["gone"]
    assert all(q[f]["id"] == x["id"] for f, x in p.items()) and d2["sheets"][:2] == d["sheets"][:2]


def test_clip(repo, tmp_path):
    d = tmp_path / "clip"
    ve(d / "A.JPG", 1, "2026:11:01 06:00:00"); ve(d / "B.JPG", 1, "2026:11:01 06:00:10", 1)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=10:duration=5", "-metadata", "creation_time=2026-10-31T23:00:05Z", str(d / "C.MP4")], check=True)
    (d / "D.MOV").write_bytes(b"hong")
    env = os.environ | {"TRIP_WORK": str(tmp_path / "w2")}
    r = subprocess.run(["uv", "run", "--script", f"{T}/photo/ingest.py", CH, "--src", str(d)], cwd=repo, capture_output=True, text=True, env=env)
    assert "Đã nhập 2 ảnh và 1 clip" in r.stdout and "1 file không mở được" in r.stdout, r.stdout + r.stderr
    p = json.loads((tmp_path / "w2" / CH / "photos.json").read_text())["photos"]
    assert [x["id"] for x in p] == ["p0001", "v0002", "p0003"]          # giờ UTC của clip được đổi sang giờ Việt Nam
    assert p[0]["group"] == p[2]["group"] and p[1]["of"] == 1            # clip chen giữa không cắt đôi loạt ảnh
    assert p[1]["secs"] == 5.0 and not p[1]["sound"]


def test_live_photo_va_anh_bi_loai(repo, tmp_path, monkeypatch):
    d = tmp_path / "live"
    for n in range(4):
        ve(d / f"IMG_{n}.JPG", n, f"2026:11:01 0{6 + n}:00:00")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=10:duration=2", "-metadata", "creation_time=2026-10-31T23:00:00Z", str(d / "IMG_0.MP4")], check=True)
    monkeypatch.setenv("TRIP_WORK", str(tmp_path / "w3"))
    assert "4 ảnh và 0 clip (1 Live Photo" in nhap(repo, d)
    p = json.loads((tmp_path / "w3" / CH / "photos.json").read_text()); live = next(x for x in p["photos"] if "live_of" in x)
    still = next(x for x in p["photos"] if x["id"] == live["live_of"])
    assert still["file"] == "IMG_0.JPG" and still["motion"] == live["id"] and live["id"] not in p["sheets"][0] and len(p["sheets"][0]) == 4
    assert "0 mới" in nhap(repo, d)
    sys.path.insert(0, str(repo / T / "auto"))
    import checks
    f = repo / DIR; (f / "catalog").mkdir(parents=True); shutil.copy(tmp_path / "w3" / CH / "photos.json", f)
    row = {"co_gi": "x", "diem": 3, "nguoi": False, "mat_ro": False, "tre_em": False, "xem_ky": False, "loai_bo": False}
    rows = [row | {"id": i} for i in p["sheets"][0]]; rows[1] |= {"loai_bo": True}
    (f / "catalog/part-01.json").write_text(json.dumps(rows))
    with pytest.raises(checks.NotMet, match="không dùng"):
        checks.look(repo, CH, "01")
    rows[1]["co_gi"] = "không dùng"; (f / "catalog/part-01.json").write_text(json.dumps(rows)); checks.look(repo, CH, "01")
    (f / "ideas").mkdir(); y = {"ten": "a", "y": "b", "goc": "c", "anh": [rows[1]["id"]]}
    (f / "ideas/vui.json").write_text(json.dumps([y, y]))
    with pytest.raises(checks.NotMet, match="đã bị loại"):
        checks.ideas(repo, CH, "vui")


def test_tu_anh_toi_plan_roi_sua_theo_y(repo):
    ma, ra = chay(repo)
    assert ma == 0, ra
    bang = (repo / DIR / "plan.md").read_text()
    assert "| DL-01 | 1 | 20 |" in bang and "DL-03" in bang and "tên quán?" in ra
    assert (repo / DIR / "contents/DL-02/brief.md").is_file()
    assert len((repo / DIR / "catalog.jsonl").read_text().splitlines()) == 62
    assert not (repo / T / "rac.txt").exists() and not git(repo, "status", "--porcelain")
    assert not [f for f in git(repo, "ls-files").splitlines() if re.search(r"\.(jpe?g|png|heic|raf|mp4|mov)$|notes\.txt$", f, re.I)]
    # bạn sửa tay một trạng thái, rồi yêu cầu sửa: trạng thái giữ nguyên, mã cũ không dùng lại
    (repo / DIR / "plan.md").write_text(bang.replace("⬜ chưa làm | [brief](contents/DL-02", "⏸ tạm hoãn | [brief](contents/DL-02"))
    git(repo, "commit", "-qam", "tay"); git(repo, "checkout", "-q", "main")
    ma, ra = chay(repo, "--y-sua", "bỏ DL-01, thêm một bài một ảnh")
    assert ma == 0 and "- look-01: xong" not in ra and "revise-1: xong" in ra, ra
    st = dict(re.findall(r"^\| (DL-\d+) .*\| (\S+) [^|]*\| \[brief", (repo / DIR / "plan.md").read_text(), re.M))
    assert st == {"DL-01": "❌", "DL-02": "⏸", "DL-03": "⬜", "DL-04": "⬜"}
    r = subprocess.run([sys.executable, "-B", f"{T}/auto/select_episode.py"], cwd=repo, capture_output=True, text=True)
    assert json.loads(r.stdout)["id"] == "DL-03"                       # workflow 2 sẽ lấy đúng dòng này
    r = subprocess.run(["uv", "run", "--script", f"{T}/photo/plan_page.py", CH], cwd=repo, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    trang = (Path(os.environ["TRIP_WORK"]) / CH / "plan.html").read_text()
    assert "DL-04" in trang and "data:image/jpeg" in trang and "Suýt được chọn" in trang


def test_het_han_muc_thi_di_tiep(repo):
    ma, ra = chay(repo, FAKE_FAIL="score:quota")
    assert ma == 1 and "score dừng (quota)" in ra and "[DỞ DANG]" in ra
    assert doc(repo, "auto/stage1.json")["failed"] == {}
    git(repo, "checkout", "-q", "main")
    ma, ra = chay(repo)
    assert ma == 0 and "- map: xong" not in ra and "- score: xong" in ra


@pytest.mark.parametrize("buoc,loi", [("look", "thiếu 1 ảnh"), ("plan", "chỉ được 1")])
def test_lam_sai_thi_bat_lam_lai(repo, buoc, loi):
    ma, ra = chay(repo, FAKE_BREAK=buoc)
    assert ma == 0 and "chưa đạt (check), làm lại một lần" in ra and loi in ra, ra


def test_redo_va_dung_giua_chung(repo):
    ma, ra = chay(repo, "--stop-after", "map")
    assert ma == 0 and "ideas-dep" not in ra
    git(repo, "checkout", "-q", "main"); assert chay(repo)[0] == 0
    git(repo, "checkout", "-q", "main"); ma, ra = chay(repo, "--redo", "ideas")
    assert "- map: xong" not in ra and "- ideas-dep: xong" in ra and "- score: xong" in ra


def test_khoa_khong_toi_claude(monkeypatch):
    sys.path.insert(0, str(GOC / T / "auto"))
    import run_step
    for k in ("R2_SECRET_ACCESS_KEY", "GH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN"):
        monkeypatch.setenv(k, "x")
    env = run_step.environment()
    assert "CLAUDE_CODE_OAUTH_TOKEN" in env and not {"R2_SECRET_ACCESS_KEY", "GH_TOKEN"} & set(env)
    for step, spec in run_step.STEPS.items():
        assert (GOC / ".claude/skills" / spec["skill"] / "SKILL.md").is_file(), step


@pytest.mark.parametrize("private", ["true", "false"])
def test_link_xem_anh_chi_vao_pr_cua_repo_private(tmp_path, monkeypatch, private):
    monkeypatch.syspath_prepend(str(GOC / T / "photo"))
    import plan_page
    goi = []
    def run(cmd, **k):
        goi.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout="https://bi-mat" if "link" in cmd else "nhanh")
    (tmp_path / CH).mkdir()
    monkeypatch.setenv("TRIP_WORK", str(tmp_path)); monkeypatch.setenv("PRIVATE", private)
    monkeypatch.setattr(plan_page, "build", lambda *a: "x"); monkeypatch.setattr(plan_page.subprocess, "run", run)
    monkeypatch.setattr(sys, "argv", ["x", CH, "--share"])
    assert plan_page.main() == 0
    assert ("https://bi-mat" in goi[-1][-1]) == (private == "true")


def test_workflow_dung_yaml_va_r2_dung_du_an():
    for f in (GOC / ".github/workflows").glob("*.yml"):
        w = yaml.safe_load(f.read_text())
        for job in w["jobs"].values():
            for s in job["steps"]:
                assert "${{" not in s.get("run", ""), f"{f.name}: chữ người dùng gõ phải đi qua env"
    buoc = next(s for s in yaml.safe_load((GOC / ".github/workflows/1-phan-tich.yml").read_text())["jobs"]["phan-tich"]["steps"] if s.get("name") == "Phân tích")
    assert not [k for k in buoc["env"] if k.startswith("R2_")]
    assert "personal-social-content/r2.env" in (GOC / T / "ci/r2.sh").read_text() and "ai-media-content" not in (GOC / T / "ci/r2.sh").read_text()


def lam(root, viec, *a, **env):
    r = subprocess.run([sys.executable, "-B", f"{T}/auto/stage2.py", viec, "--no-remote", *a], cwd=root, capture_output=True, text=True, env=os.environ | env)
    return r.returncode, r.stdout + r.stderr


def test_lam_noi_dung_tu_plan_toi_bai(repo, tmp_path):
    assert chay(repo)[0] == 0
    git(repo, "checkout", "-q", "main"); git(repo, "merge", "-q", f"dryrun/{CH}-plan")
    chon = tmp_path / "out.txt"
    assert lam(repo, "pick", GITHUB_OUTPUT=str(chon))[0] == 0 and "id=DL-01\n" in chon.read_text()
    ma, ra = lam(repo, "make", "DL-01", "--dry-run", FAKE_BREAK="write")
    assert ma == 0 and "slide 1 phải có `chu`" in ra and "Merge = duyệt bài" in ra, ra
    out = Path(os.environ["TRIP_WORK"]) / CH / "out/DL-01"
    with Image.open(out / "01.jpg") as im:
        assert im.size == (1080, 1350) and not im.getexif()
    assert len(list(out.glob("0*.jpg"))) == 3 and "Instagram" in (out / "chu-thich.txt").read_text()
    assert not git(repo, "status", "--porcelain") and "| ✅ đã duyệt |" in (repo / DIR / "plan.md").read_text()
    git(repo, "checkout", "-q", "main"); git(repo, "merge", "-q", "dryrun/DL-01")
    ma, ra = lam(repo, "make", "DL-01", "--dry-run", "--y-sua", "đổi câu mở")          # sửa bài đã merge: không viết lại từ đầu
    assert ma == 0 and "- write: xong" not in ra and "fix-1: xong" in ra and "Chữ đã sửa" in ra, ra
    git(repo, "checkout", "-q", "main"); chon.write_text("")
    lam(repo, "pick", GITHUB_OUTPUT=str(chon)); assert "id=DL-02\n" in chon.read_text()  # merge xong thì tới bài kế


def test_bai_video_va_luat_giong(repo):
    sys.path.insert(0, str(GOC / T / "auto"))
    import checks
    assert not checks.can_make({"loai": "video", "anh": [{"id": "v0001"}]}) and not checks.can_make({"loai": "bo-anh", "anh": [{"id": "p0001"}, {"id": "v0002"}]})
    assert chay(repo)[0] == 0 and lam(repo, "make", "DL-01", "--dry-run")[0] == 0
    f = repo / DIR / "contents/DL-01/post.json"; p = json.loads(f.read_text())
    p["chu_thich"]["tiktok"] = "một ngày chữa lành"; p["slides"][1]["anh"] = "p0060"; f.write_text(json.dumps(p))
    with pytest.raises(checks.NotMet) as loi:
        checks.post(repo, CH, "DL-01")
    assert "chữa lành" in str(loi.value) and "không có trong brief" in str(loi.value)


def test_workflow_2_chi_chay_khi_merge_nhanh_cua_minh():
    w = yaml.safe_load((GOC / ".github/workflows/2-lam-noi-dung.yml").read_text())["jobs"]["lam"]
    assert all(x in w["if"] for x in ("merged", "startsWith", "head.repo.full_name == github.repository"))
    assert not [k for s in w["steps"] if s.get("name") == "Làm bài" for k in s["env"] if k.startswith("R2_")]


def test_mau_khong_lam_toi_anh(tmp_path):
    """Ảnh lớn cỡ thật, có ICC: bản dựng trên máy GitHub từng tối còn một phần tư."""
    code = f'''import sys, io, numpy as np; sys.path.insert(0, {str(GOC / T / "photo")!r})
import make_post as m
from pathlib import Path
from PIL import Image, ImageCms
w = Path({str(tmp_path)!r}); (w / "goc").mkdir()
x = np.linspace(20, 235, 3000)[None, :, None] * np.ones((2250, 1, 3)); x[..., 2] *= .8
Image.fromarray(x.astype("uint8")).save(w / "goc/p0001.jpg", icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
im = m.open_photo(w, "p0001"); base = np.asarray(im.convert("L")).mean()
for n in m.LOOKS:
    got = np.asarray(m.grade(im, n).convert("L")).mean(); print(n, base, got, m.tone(im, n)[1]); assert abs(got - base) < 30
'''
    r = subprocess.run(["uv", "run", "--python", "3.12", "--no-project", "--with", "pillow==11.3.0", "--with", "pillow-heif==1.1.0", "--with", "numpy==2.2.6", "python", "-c", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_script_anh_ghim_phien_ban_python():
    for f in (GOC / T / "photo").glob("*.py"):
        assert '# requires-python = "==3.12.*"' in f.read_text(), f.name


def test_han_che_lo_mat(repo):
    """Mục 3.1 luật kênh: không mở đầu bằng mặt, mỗi bài tối đa 1 ảnh lộ mặt, tối đa 1/4 số bài."""
    sys.path.insert(0, str(GOC / T / "auto"))
    import checks
    assert chay(repo)[0] == 0
    f = repo / DIR / "catalog/part-01.json"; goc = json.loads(f.read_text())
    bai = [[a["id"] for a in c["anh"]] for c in doc(repo, "plan.json")["noi_dung"]]
    def thu(*mat):
        f.write_text(json.dumps([r | {"mat_ro": r["id"] in mat} for r in goc]))
        try:
            checks.plan(repo, CH)
        except checks.NotMet as e:
            return str(e)
        return ""
    assert thu() == "" and thu(bai[0][1]) == ""
    assert "mở đầu" in thu(bai[0][0])
    assert "2 ảnh lộ mặt" in thu(*bai[0][1:3])
    assert "2 bài có ảnh lộ mặt" in thu(bai[0][1], bai[1][1])


def test_lam_lai_plan_van_nho_loi_chu_kenh(repo):
    assert chay(repo)[0] == 0
    git(repo, "checkout", "-q", "main"); assert chay(repo, "--y-sua", "ngọn núi là Núi Cấm")[0] == 0
    git(repo, "checkout", "-q", "main"); ma, ra = chay(repo, "--redo", "ideas")
    assert ma == 0 and "- plan: xong" in ra, ra
    sys.path.insert(0, str(GOC / T / "auto"))
    import stage1
    job = stage1.Trip.__new__(stage1.Trip); job.state = doc(repo, "auto/stage1.json")
    assert "Núi Cấm" in job.told()
