# Workflow

| Nút | Làm gì | Trạng thái |
|---|---|---|
| `1. Phân tích chuyến đi` | Ảnh trên R2 → plan tổng và brief từng nội dung → Pull Request, và trang xem có ảnh trên R2 | Có |
| `2. Làm nội dung` | Lấy dòng `⬜` đầu tiên của plan → chỉnh ảnh, dàn trang, chú thích | Có, tạm dừng từ 30/12/2026 để tập trung làm video |
| `Thử máy chủ` | Chạy khô bằng ảnh giả và Claude giả, không tốn hạn mức | Có |

**Video** hiện dựng trên máy, chưa có nút: xem `working-space/docs/02-quy-trinh-video.md`.

## Dùng

1. Đưa ảnh và clip lên R2 vào `trips/<chuyến>/`, tên không dấu, ví dụ `da-lat-2026`. Ảnh quý chép thêm vào `trips/<chuyến>/yeu-thich/`. Viết vài dòng chuyện vui vào `trips/<chuyến>/notes.txt`.
2. Actions → `1. Phân tích chuyến đi` → Run workflow → gõ tên chuyến.
3. Xem plan có ảnh trên máy: `sh working-space/tools/ci/r2.sh plan <chuyến>`. Lệnh cũng in link để mở trên điện thoại. Repo đang public nên link không nằm trong Pull Request. Chưa ưng thì chạy lại, gõ vào ô **Ý muốn sửa**. Ưng thì merge.

**Hỏng hay hết hạn mức giữa chừng:** chạy lại với đúng tên chuyến, máy đi tiếp từ bước dở. Bước lỗi hai lần bị khoá; ghi tên bước vào ô `redo` để mở. `redo` một bước thì các bước sau nó cũng làm lại.

**Thêm ảnh vào chuyến đã phân tích:** chạy lại, chỉ phần có ảnh mới được nhìn. Muốn ảnh mới vào plan thì ghi `redo` là `map`.

**Xoá ảnh gốc trên R2:** plan vẫn sửa được vì bản xem 1600px còn ở `work/`, nhưng bước chỉnh ảnh sẽ cần bản gốc. Chỉ xoá `trips/<chuyến>/` khi đã làm xong các nội dung của chuyến đó.

## Plan toàn video

`chi_video: true` trong `config.json` (từ 31/12/2026): workflow 1 chỉ lập plan video.

- Nhập ảnh làm thêm `strips/<mã>.jpg` cho clip từ 10 giây: khung dày, ghi giây. Bước look ghi `khuc` dùng được và khúc lộ mặt.
- Mỗi video trong plan có độ dài, khung, kiểu mở, kiểu kết, tiếng và khúc clip. `checks.py` bắt làm lại khi thiếu tư liệu, quá nhiều ảnh tĩnh, khúc lộ mặt, hoặc lặp khung, mở, kết, khúc.
- Chuyến nhập trước ngày này chưa có `strips/`. Muốn có thì nhập lại từ đầu.

## Khoá

GitHub Secrets: `CLAUDE_CODE_OAUTH_TOKEN`, `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET`. Repo cần bật: Settings → Actions → General → "Allow GitHub Actions to create and approve pull requests". Claude chỉ nhận khoá của chính nó.

Trên Mac: chép `tools/ci/r2.env.example` thành `~/.config/personal-social-content/r2.env`, điền, rồi `sh working-space/tools/ci/r2.sh check`.

## Chạy trên máy

```sh
uv run --script working-space/tools/photo/ingest.py da-lat-2026 --src ~/Anh/DaLat   # nhập từ thư mục trên máy
python3 working-space/tools/auto/stage1.py --chuyen da-lat-2026 --no-remote         # phân tích thật, tốn hạn mức; cần thư mục git sạch
uv run --script working-space/tools/photo/plan_page.py da-lat-2026                  # trang xem plan
python3 working-space/tools/auto/run_step.py look da-lat-2026 01                    # xem lời giao việc của một bước
uv run --no-project --with pytest,pillow,pyyaml python -m pytest -q tests           # test
```

## File

`steps.json` lời giao việc · `config.json` model từng bước · `run_step.py` mở một phiên Claude · `checks.py` phép kiểm sau mỗi bước · `stage1.py` cả workflow 1 · `plan_files.py` plan.json → bảng và brief · `repo.py` git và PR · `rescue.py` cứu phần dở · `select_episode.py`, `set_status.py` đọc và đổi trạng thái trong bảng (cho workflow 2) · `fake_claude.py` Claude giả · `probe_shell.py` thử quyền và việc giấu khoá · `../photo/ingest.py` nhập ảnh · `../photo/plan_page.py` trang xem.

## Workflow 2: Làm nội dung

- **Tự chạy** khi một Pull Request từ nhánh `auto/…` được merge: merge plan thì làm bài ⬜ đầu tiên, merge một bài thì làm bài kế. Mỗi lần một bài. Đóng PR mà không merge thì không chạy gì.
- **Chạy tay:** Actions > 2. Làm nội dung > gõ mã bài, và ô "Ý muốn sửa" nếu muốn sửa bài đã có.
- **Các bước:** `stage2.py pick` → `fetch` (ảnh gốc từ R2) → `make` (Claude viết `post.json` → code dựng → Claude soát ảnh đã dựng → code dựng lại) → `share` (R2 `out/<chuyến>/<mã>.zip`).
- **Xem bài:** `sh working-space/tools/ci/r2.sh bai an-giang AG-01`
- **Đổi màu cả kênh:** `mau` trong `config.json`, rồi chạy lại bài. Không tốn Claude cho phần đã viết.
- **Chưa làm:** video, bài thử nghiệm, bài có clip. `pick` bỏ qua chúng, trạng thái vẫn ⬜.
