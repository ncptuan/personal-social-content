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


def chi_video(root, bat):
    f = root / T / "auto/config.json"
    f.write_text(json.dumps(json.loads(f.read_text()) | {"chi_video": bat}, ensure_ascii=False, indent=2))


@pytest.fixture(scope="session")
def mau(tmp_path_factory):
    d = tmp_path_factory.mktemp("mau") / "repo"; d.mkdir()
    for x in (".claude", ".github", "tests", "working-space", "CLAUDE.md", ".gitignore"):
        (shutil.copytree(GOC / x, d / x, ignore=shutil.ignore_patterns("__pycache__", "trips")) if (GOC / x).is_dir() else shutil.copy(GOC / x, d / x))
    chi_video(d, False)   # phần lớn test dùng ảnh tự vẽ và bài ảnh; plan toàn video có test riêng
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


def test_plan_toan_video(repo, tmp_path, monkeypatch):
    """Clip dài có dải khung và khúc; plan chỉ nhận video, đủ tư liệu, không lặp lại, không lộ mặt."""
    d = tmp_path / "phim"
    for n, gio in enumerate(("06", "10", "12")):   # ba bài giả, mỗi bài hai clip và một ảnh
        ve(d / f"A{n}.JPG", n, f"2026:11:01 {gio}:30:00")
    for n, co in enumerate(("360x640", "1280x720", "360x640", "360x640", "640x360", "360x640")):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc=size={co}:rate=5:duration=12", "-metadata", f"creation_time=2026-11-01T0{n}:00:00Z", str(d / f"C{n}.MP4")], check=True)
    monkeypatch.setenv("TRIP_WORK", str(tmp_path / "w4")); chi_video(repo, True); git(repo, "commit", "-qam", "chỉ video")
    nhap(repo, d)
    dai = sorted((tmp_path / "w4" / CH / "strips").glob("*.jpg"))
    assert len(dai) == 6 and all(f.stem.startswith("v") for f in dai)
    ma, ra = chay(repo); assert ma == 0, ra
    git(repo, "checkout", "-q", "main"); ma, ra = chay(repo, "--y-sua", "bỏ bài đầu, thêm một bài"); assert ma == 0, ra
    assert '"doc": true' in (repo / DIR / "catalog.jsonl").read_text() and "**Khung:**" in (repo / DIR / "contents/DL-02/brief.md").read_text()
    r = subprocess.run(["uv", "run", "--script", f"{T}/photo/plan_page.py", CH], cwd=repo, capture_output=True, text=True)
    assert r.returncode == 0 and "khung B" in (tmp_path / "w4" / CH / "plan.html").read_text(), r.stderr
    sys.path.insert(0, str(repo / T / "auto"))
    import checks, plan_files
    v = [p["id"] for p in doc(repo, "photos.json")["photos"] if "secs" in p]; p = [x["id"] for x in doc(repo, "photos.json")["photos"] if "secs" not in x]
    goc = {"loai": "video", "khoanh_khac": ["K1"], "diem": dict.fromkeys(checks.CRITERIA, 4), "y_chinh": "a", "cam_xuc": "b", "cau_mo": "c", "dai": 12, "tieng": "gió", "cong_cu": []}
    def bai(n, **k):
        return goc | {"id": f"DL-0{n}", "ten": f"bài {n}", "khung": "ABCD"[n % 4], "kieu_mo": f"m{n}", "kieu_ket": f"k{n}", "anh": [{"id": v[n], "khuc": [[0, 8]]}]} | k
    cu = [c | {"trang_thai": "bo"} for c in doc(repo, "plan.json")["noi_dung"] if c["id"] not in ("DL-01", "DL-02", "DL-03")]
    quen = False
    def thu(*b):
        plan_files.save(repo / DIR / "plan.json", {"noi_dung": [*b, *cu, *[bai(n, trang_thai="hoan") for n in (1, 2, 3) if f"DL-0{n}" not in {x["id"] for x in b}]], "yeu_thich_bo": {}, "clip_bo": {} if quen else dict.fromkeys(v, "giả")})
        try:
            checks.plan(repo, CH)
        except checks.NotMet as e:
            return str(e)
        return ""
    assert thu(bai(1), bai(2), bai(3)) == ""
    assert thu(bai(1, cau_mo="")) == "" and "`cau_mo`" in thu(bai(1, cau_mo=None))   # video không cần câu mở
    hinh = {"loai": "carousel", "anh": [{"id": i} for i in p], "nhac_goi_y": "vui", "ly_do_anh": "ảnh mạnh"}
    assert "`cau_mo`" in thu(bai(1), bai(2, **hinh, cau_mo=""))
    assert thu(bai(1), bai(2, **hinh), bai(3)) == "" and "phải là video" in thu(bai(1, **hinh)) and "`ly_do_anh`" in thu(bai(1), bai(2, **hinh | {"ly_do_anh": None}))
    mot = hinh | {"loai": "mot-anh", "anh": [{"id": p[1]}]}   # trần 40%: 1 trên 3, 2 trên 5
    assert "2 bài ảnh trên 3 bài, tối đa 1" in thu(bai(1), bai(2, **hinh), bai(3, **mot))
    assert thu(bai(1), bai(2, **hinh), bai(3), bai(0, **mot), bai(5)) == "" and "3 bài ảnh trên 5 bài, tối đa 2" in thu(bai(1), bai(2, **hinh), bai(3, **mot), bai(0, **mot), bai(5))
    assert "chỉ gồm ảnh" in thu(bai(1), bai(2, **hinh | {"anh": [{"id": i} for i in [*p[:2], v[2]]]}))
    assert "cần `khuc`" in thu(bai(1, anh=[{"id": v[1]}])) and "cần `khuc`" in thu(bai(1, anh=[{"id": v[1], "khuc": [[5, 40]]}]))
    assert "không đủ cho video 30" in thu(bai(1, dai=30))
    net = {"viec": "lam-net", "muc": "nen", "so_canh": 2, "giay": 7.5, "de_lam_gi": "a", "thay_the": "b"}
    assert "cần `cong_cu`" in thu(bai(1, cong_cu=None)) and "`viec` là một trong" in thu(bai(1, cong_cu=[net | {"viec": "kling"}])) and "`giay` là số giây" in thu(bai(1, cong_cu=[net | {"giay": "7"}]))
    assert thu(bai(1, cong_cu=[net]), bai(2, cong_cu=[net | {"muc": "can"}])) == ""
    plan_files.render(repo, CH)
    assert "| 1/2 | 1/2 | 4 | 15 | DL-01, DL-02 |" in (repo / DIR / "plan.md").read_text() and "Không có thì: b" in (repo / DIR / "contents/DL-01/brief.md").read_text()
    assert "ảnh tĩnh" in thu(bai(1, anh=[{"id": v[1], "khuc": [[0, 8]]}, {"id": p[0]}, {"id": p[1]}]))
    assert "không phải Live Photo" in thu(bai(1, anh=[{"id": v[1], "khuc": [[0, 8]]}, {"id": p[0], "live": True}]))
    assert "`kieu_ket` giống DL-01" in thu(bai(1), bai(2), bai(3, kieu_ket="K1")) and "cùng khung B" in thu(bai(1), bai(2, khung="B"))
    assert "dùng lại khúc của DL-01" in thu(bai(1), bai(2, anh=[{"id": v[2], "khuc": [[0, 8]]}, {"id": v[1], "khuc": [[6, 12]]}]))
    assert thu(bai(1), bai(2, anh=[{"id": v[2], "khuc": [[0, 8]]}, {"id": v[1], "khuc": [[8, 12]]}])) == ""
    nho = next(x["id"] for x in doc(repo, "photos.json")["photos"] if x.get("secs") and x["h"] == 360)   # clip ngang nhỏ: phải đặt trong khung
    assert "phóng 5.3 lần" in thu(bai(1, anh=[{"id": nho, "khuc": [[0, 8]]}])) and thu(bai(1, anh=[{"id": nho, "khuc": [[0, 8]], "vien": True}])) == ""
    assert "`xoay` là" in thu(bai(1, anh=[{"id": v[1], "khuc": [[0, 8]], "xoay": 45}])) and '"nho": "640x360"' in (repo / DIR / "catalog.jsonl").read_text()
    quen = True; assert "lý do ở `clip_bo`" in thu(bai(1)); quen = False
    thu(bai(1), bai(2, trang_thai="hoan", ly_do_bo="chờ")); plan_files.render(repo, CH); assert re.search(r"DL-02 .*⏸", (repo / DIR / "plan.md").read_text())
    thu(bai(1), bai(2)); plan_files.render(repo, CH); assert re.search(r"DL-02 .*⬜", (repo / DIR / "plan.md").read_text())   # plan mở lại thì bảng mở theo
    f = repo / DIR / "catalog/part-01.json"; c = json.loads(f.read_text())
    f.write_text(json.dumps([r | ({"mat_ro": True, "khuc": [{"tu": 5, "den": 7, "co_gi": "mặt", "mat_ro": True}]} if r["id"] == v[1] else {}) for r in c]))
    assert "đè lên khúc lộ mặt" in thu(bai(1, anh=[{"id": v[1], "khuc": [[0, 8]], "ne_mat": True}]))
    f.write_text(json.dumps([{k: x for k, x in r.items() if k != "khuc"} for r in c]))
    with pytest.raises(checks.NotMet, match="cần `khuc`"):
        checks.look(repo, CH, "01")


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


def test_workflow_3_chi_chay_khi_merge_nhanh_cua_minh():
    doc_yml = lambda f: yaml.safe_load((GOC / ".github/workflows" / f).read_text())
    w = doc_yml("3-lam-video.yml")["jobs"]["lam"]
    assert all(x in w["if"] for x in ("merged", "'auto/video-'", "'-plan'", "head.repo.full_name == github.repository"))
    assert not [k for b in w["steps"] if b.get("name") == "Làm video" for k in b["env"] if k.startswith("R2_")]
    assert "pull_request" not in doc_yml("2-lam-noi-dung.yml")[True]      # bài ảnh không tự chạy nữa (YAML đọc `on` thành True)


def quay(repo, tmp_path, monkeypatch):
    """Chuyến giả có 6 clip 12 giây, plan video đã merge."""
    d = tmp_path / "phim"
    for n, gio in enumerate(("06", "10", "12")):
        ve(d / f"A{n}.JPG", n, f"2026:11:01 {gio}:30:00")
    for n in range(6):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=30:duration=12", "-f", "lavfi", "-i", "anoisesrc=a=0.02:duration=12", "-metadata", f"creation_time=2026-11-01T0{n}:00:00Z", str(d / f"C{n}.MP4")], check=True)
    monkeypatch.setenv("TRIP_WORK", str(tmp_path / "w5")); chi_video(repo, True); git(repo, "commit", "-qam", "chỉ video")
    nhap(repo, d); ma, ra = chay(repo); assert ma == 0, ra
    git(repo, "checkout", "-q", "main"); git(repo, "merge", "-q", f"dryrun/{CH}-plan")
    work = tmp_path / "w5" / CH; (work / "goc").mkdir()
    for p in doc(repo, "photos.json")["photos"]:
        shutil.copy(d / p["file"], work / "goc" / f"{p['id']}{Path(p['file']).suffix.lower()}")
    return work


def test_lam_video_tu_plan_toi_pr(repo, tmp_path, monkeypatch):
    work = quay(repo, tmp_path, monkeypatch)
    def lam3(*a, **env):
        r = subprocess.run([sys.executable, "-B", f"{T}/auto/stage3.py", *a, "--no-remote"], cwd=repo, capture_output=True, text=True, env=os.environ | env)
        return r.returncode, r.stdout + r.stderr
    chon = tmp_path / "out.txt"
    assert lam3("pick", GITHUB_OUTPUT=str(chon))[0] == 0 and "id=DL-01\n" in chon.read_text()
    r = subprocess.run(["uv", "run", "--script", f"{T}/video/make_video.py", CH, "DL-01", "--soi"], cwd=repo, capture_output=True, text=True)
    assert r.returncode == 0 and list((work / "khuc").glob("v*_0-*.jpg")) and " giây " in (work / "yen.txt").read_text(), r.stdout + r.stderr
    ma, ra = lam3("make", "DL-01", "--dry-run", FAKE_BREAK="film")
    assert ma == 0 and "thiếu `ket`" in ra and "- check-1: xong" in ra and "Merge = duyệt video" in ra and "Câu mở" in ra, ra
    assert (work / "out/DL-01/DL-01.mp4").is_file() and (work / "out/DL-01/soi-01.jpg").is_file()
    assert len(list((work / "out/DL-01").glob("bia-*.jpg"))) == 3 and "Bộ đăng bài" in ra and "2. Bìa 1" in ra and "/bia-2.jpg" in ra and "giả ba" in ra and "không cần, video không có cảnh AI" in ra
    assert not git(repo, "status", "--porcelain") and re.search(r"\| DL-01 .*✅ đã duyệt", (repo / DIR / "plan.md").read_text())
    assert [Path(f).name for f in git(repo, "ls-files", "*.jpg", "*.JPG", "*.mp4", "*.png").splitlines()] == ["bia-1.jpg", "bia-2.jpg", "bia-3.jpg"]
    git(repo, "checkout", "-q", "main"); git(repo, "merge", "-q", "dryrun/video-DL-01")
    ma, ra = lam3("make", "DL-01", "--dry-run", "--y-sua", "đổi câu mở")      # sửa video đã merge: không viết lại từ đầu
    assert ma == 0 and "- film: xong" not in ra and "fix-1: xong" in ra and "Chữ đã sửa" in ra, ra
    git(repo, "checkout", "-q", "main"); chon.write_text("")
    lam3("pick", GITHUB_OUTPUT=str(chon)); assert "id=DL-02\n" in chon.read_text()
    # phép kiểm kịch bản, và cảnh ảnh tĩnh
    sys.path.insert(0, str(repo / T / "auto"))
    import checks
    f = repo / DIR / "videos/DL-01/video.json"; goc = json.loads(f.read_text()); c = goc["canh"]
    def thu(**k):
        f.write_text(json.dumps(goc | k))
        try:
            checks.film(repo, CH, "DL-01")
        except checks.NotMet as e:
            return str(e)
        return ""
    assert thu() == ""
    assert "ngoài khúc trong plan" in thu(canh=[*c[:2], c[2] | {"tu": 6, "nhanh": 2}]) and "không có trong brief" in thu(canh=[c[0] | {"clip": "v9999"}, *c[1:]])
    assert "kết phải êm" in thu(canh=[c[2], c[1], c[0] | {"dai": 3}]) and "không có trong nhac.json" in thu(nhac={"file": "la.mp3", "phach": .5})
    info = {"id": "v1", "w": 568, "h": 320, "secs": 9}
    assert "Dùng `vien`" in checks.boxed({"clip": "v1", "khung": [.5, 0, 1]}, info, "a")[0] and checks.boxed({"clip": "v1", "vien": True}, info, "a") == [] == checks.boxed({"clip": "v1", "khung": [.5, 0, 1], "xoay": 90}, info, "a")
    assert checks.boxed({"clip": "v1", "vien": {"nen": "đỏ"}}, info, "a") and checks.boxed({"anh": "p1", "vien": True}, None, "a") and checks.boxed({"clip": "v1", "vien": True, "am_hon": 3}, info, "a")
    assert "chữa lành" in thu(chu_thich=["một ngày chữa lành", "b", "c"]) and "tối lâu hơn" in thu(toi_dau=3)
    assert "trầm" in thu(nhac={"file": "594.mp3", "phach": .5}) and thu(nhac={"file": "594.mp3", "phach": .5, "ly_do": "chủ kênh muốn"}) == "" == thu(nhac={"file": "13.mp3", "phach": .5})
    b = goc["bia"]
    assert thu(canh=[{k: v for k, v in x.items() if k != "chu"} for x in c], bia=[{k: v for k, v in x.items() if k != "chu"} for x in b]) == ""   # không chữ nào vẫn đạt
    assert "tối đa 7 từ" in thu(bia=[b[0] | {"chu": "a b c d e f g h"}, *b[1:]])
    assert "đúng 3 phương án" in thu(chu_thich=["a", "a", "b"]) and "đúng 3 ảnh bìa" in thu(bia=b[:2]) and "trùng hình" in thu(bia=[b[0], b[0], b[2]])
    assert "không có trong brief" in thu(bia=[{"anh": "p9999", "khung": [.5, 0, 1], "chu": "a"}, *b[1:]]) and "nằm trong khúc" in thu(bia=[b[0] | {"tu": 99}, *b[1:]]) and "`y` từ" in thu(bia=[b[0] | {"y": .9}, *b[1:]])
    anh = next(a["id"] for a in next(x for x in doc(repo, "plan.json")["noi_dung"] if x["id"] == "DL-01")["anh"] if a["id"].startswith("p"))
    assert thu(canh=[c[0], c[1], {"anh": anh, "dai": 4, "khung": [.5, 0, 1]}]) == ""
    assert thu(canh=[c[0], c[1] | {"tieng": False}, {"anh": anh, "dai": 4, "khung": [.5, 0, 1]}]) == ""
    r = subprocess.run(["uv", "run", "--script", f"{T}/video/make_video.py", CH, "DL-01"], cwd=repo, capture_output=True, text=True)
    assert r.returncode == 0 and "8.0 giây, 3 cảnh" in r.stdout and "CHƯA CÓ KLING" not in r.stdout, r.stdout + r.stderr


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


def test_dung_video(repo, tmp_path):
    """Một clip thật, một cảnh Kling chưa có rồi có: ra đúng khổ, đúng độ dài, có tiếng, và báo cảnh còn thiếu."""
    work = tmp_path / "anh" / CH; (work / "goc").mkdir(parents=True, exist_ok=True)
    ve(work / "goc/p0001.jpg", 1, "2026:11:01 06:00:00")
    def clip(f, size):
        f.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc=size={size}:rate=30:duration=3", "-f", "lavfi", "-i", "sine=duration=3", "-pix_fmt", "yuv420p", str(f)], check=True)
    clip(work / "goc/v0002.mp4", "1280x720")
    f = repo / DIR / "videos/V01/video.json"; f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"canh": [
        {"clip": "v0002", "tu": 0, "dai": .5, "nhanh": 1.5, "khung": [.5, 0, 1], "chu": [{"t": 0, "chu": "Một *hai ba* bốn|năm"}]},
        {"kling": "k1", "anh": "p0001", "khung": [.5, 0, 1], "dai": .5, "tieng": {"clip": "v0002", "tu": 1}, "lenh": "clouds", "tranh": "people"}]}))
    def dung(*a):
        r = subprocess.run(["uv", "run", "--script", f"{T}/video/make_video.py", CH, "V01", *a], cwd=repo, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
        return r.stdout
    assert "CHƯA CÓ KLING: k1" in dung()
    ra = work / "out/V01/V01.mp4"
    do = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(ra)], capture_output=True, text=True).stdout)
    v = next(s for s in do["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"], v["nb_frames"]) == (1080, 1920, "30") and any(s["codec_type"] == "audio" for s in do["streams"])
    dung("--kling"); assert (work / "out/V01/kling/k1-dau.png").is_file() and "clouds" in (work / "out/V01/kling/cau-lenh.txt").read_text()
    clip(work / "kling/V01/k1.mp4", "720x1280")
    assert "CHƯA CÓ KLING" not in dung()
    (work.parent / "nhac").mkdir()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=200:duration=4", str(work.parent / "nhac/n.wav")], check=True)
    f.write_text(json.dumps({"mau": "phim", "nhac": {"file": "n.wav", "tu": 0, "phach": .25}, "canh": [   # cắt theo phách, đổi tốc độ, chữ sau cây, hiệu ứng tiếng
        {"clip": "v0002", "tu": 0, "phach": 2, "toc_do": [[0, 1], [1, 5]], "khung": [.5, 0, 1], "giat": .05, "am": [{"loai": "vut", "t": .5}, {"loai": "dap", "t": 0}]},
        {"clip": "v0002", "tu": 1, "phach": 2, "khung": [.5, 0, 1], "nhac_duc": True, "sau_cay": [{"t": 0, "y": .2, "chu": "ABC"}]}]}))
    assert "1.0 giây, 2 cảnh" in dung()
    clip(work / "goc/v0003.mp4", "568x320"); clip(work / "goc/v0004.mp4", "320x568")   # clip nhỏ: đặt trong khung, xoay, làm ấm
    f.write_text(json.dumps({"mau": "phim", "canh": [{"clip": "v0003", "tu": 0, "dai": .5, "vien": {"nen": "#FF0000"}}, {"clip": "v0004", "tu": 0, "dai": .5, "xoay": -90, "vien": True, "muot": .2, "am_hon": .5}]}))
    assert "1.0 giây, 2 cảnh" in dung()
    diem = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ra), "-frames:v", "1", "-vf", "crop=20:20:500:100,scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    assert diem[0] > 220 and diem[1] < 40                              # nền màu ở trên, clip ở giữa


def test_dung_video_ket_em(repo, tmp_path):
    """Kết êm: nối hai khúc nhạc, tan cảnh, chữ hiện dần, chống rung, hình và tiếng tắt dần. Máy báo hình tự nhảy và nội dung đã dùng ở video khác."""
    goc, nhac = tmp_path / "anh" / CH / "goc", tmp_path / "anh/nhac"; goc.mkdir(parents=True, exist_ok=True); nhac.mkdir()
    def ff(*a): return subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True, capture_output=True).stdout
    ff("-f", "lavfi", "-i", "testsrc=size=640x360:rate=60:duration=1", "-f", "lavfi", "-i", "smptebars=size=640x360:rate=60:duration=2", "-f", "lavfi", "-i", "sine=duration=3",
       "-filter_complex", "[0][1]concat=n=2:v=1,format=yuv420p", "-map", "2:a", str(goc / "v0002.mp4"))   # hình tự nhảy ở giây 1
    ff("-f", "lavfi", "-i", "sine=frequency=200:duration=4", str(nhac / "n.wav"))
    def viet(ten, **k):
        f = repo / DIR / f"videos/{ten}/video.json"; f.parent.mkdir(parents=True); f.write_text(json.dumps({"kieu_mo": "câu đố", "nhac": {"file": "n.wav", "phach": .25, "doan": [[0, 4], [2, 8]], "tat": 1}, **k}))
    canh = [{"clip": "v0002", "tu": .5, "phach": 4, "khung": [.5, 0, 1], "muot": .2},
            {"clip": "v0002", "tu": 1.2, "phach": 8, "nhanh": .5, "khung": [.5, 0, 1], "mo": .4, "tua": [{"t": .3, "chu": "TRÀ SƯ", "nho": "Rừng tràm", "phong": "chan", "nen": .5}]}]
    viet("V01", canh=canh, ngay="2026-01-01"); viet("V01b", canh=canh, ngay="2026-01-02")
    viet("V02", canh=canh, ngay="2026-01-03", mau="sau", ket={"hinh": .8, "tieng": .8}, tua=[{"t": 0, "het": .8, "hien": .1, "chu": "Đây là đâu?"}])
    r = subprocess.run(["uv", "run", "--script", f"{T}/video/make_video.py", CH, "V02"], cwd=repo, capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr
    assert "3.0 giây, 2 cảnh" in r.stdout and "HÌNH NHẢY ở giây 0.5" in r.stdout and r.stdout.count("HÌNH NHẢY") == 1
    assert "nhạc n.wav đã dùng ở" in r.stdout and "clip v0002 giây 0.5–1.5 đã dùng ở V01" in r.stdout and "kiểu mở “câu đố” giống" in r.stdout
    ra = str(tmp_path / "anh" / CH / "out/V02/V02.mp4")
    hinh = ff("-i", ra, "-vf", "scale=9:16", "-f", "rawvideo", "-pix_fmt", "gray", "-"); khung = [sum(hinh[i:i + 144]) / 144 for i in range(0, len(hinh), 144)]
    assert len(khung) == 90 and khung[-1] < 20 < khung[60] and khung[-1] < khung[-8] < khung[-16]   # tắt dần, không cụt
    tieng = memoryview(ff("-i", ra, "-ac", "1", "-ar", "8000", "-f", "s16le", "-")).cast("h"); to = lambda a, b: sum(abs(x) for x in tieng[int(a * 8000):int(b * 8000)]) / ((b - a) * 8000)
    assert to(2.8, 2.95) < to(1.4, 1.9) / 4
    f = repo / DIR / "videos/V01c/video.json"; f.parent.mkdir(); f.write_text(json.dumps({"canh": canh, "nhac": {"file": "n.wav", "phach": .25, "doan": [[0, 4]]}}))
    r = subprocess.run(["uv", "run", "--script", f"{T}/video/make_video.py", CH, "V01c", "--tieng"], cwd=repo, capture_output=True, text=True); assert r.returncode and "Các khúc nhạc dài 1.0 giây, video dài 3.0 giây" in r.stderr
    r = subprocess.run(["uv", "run", "--script", f"{T}/video/make_video.py", CH, "v0002", "--yen"], cwd=repo, capture_output=True, text=True); assert r.returncode == 0 and "Traceback" not in r.stderr
