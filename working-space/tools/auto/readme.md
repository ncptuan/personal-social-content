# Workflow

| Nút | Làm gì | Trạng thái |
|---|---|---|
| `1. Phân tích chuyến đi` | Ảnh trên R2 → plan tổng và brief từng nội dung → Pull Request, và trang xem có ảnh trên R2 | Có |
| `3. Làm video` | Lấy một video `⬜` của plan → kịch bản → dựng → soát → MP4 trên R2 và Pull Request | Có |
| `2. Làm bài ảnh` | Chỉ cho bài ảnh, chỉ chạy tay. **Không phải bước trước của 3** | Có |
| `Thử máy chủ` | Chạy khô bằng ảnh giả và Claude giả, không tốn hạn mức | Có |

Thứ tự: **1. Phân tích → merge plan → 3. Làm video**.

## Dùng

1. Đưa ảnh và clip lên R2 vào `trips/<chuyến>/`, tên không dấu, ví dụ `da-lat-2026`. Ảnh quý chép thêm vào `trips/<chuyến>/yeu-thich/`. Viết vài dòng chuyện vui vào `trips/<chuyến>/notes.txt`.
2. Actions → `1. Phân tích chuyến đi` → Run workflow → gõ tên chuyến.
3. Xem plan có ảnh trên máy: `sh working-space/tools/ci/r2.sh plan <chuyến>`. Lệnh cũng in link để mở trên điện thoại. Repo đang public nên link không nằm trong Pull Request. Chưa ưng thì chạy lại, gõ vào ô **Ý muốn sửa**. Ưng thì merge.

**Hỏng hay hết hạn mức giữa chừng:** chạy lại với đúng tên chuyến, máy đi tiếp từ bước dở. Bước lỗi hai lần bị khoá; ghi tên bước vào ô `redo` để mở. `redo` một bước thì các bước sau nó cũng làm lại.

**Thêm ảnh vào chuyến đã phân tích:** chạy lại, chỉ phần có ảnh mới được nhìn. Muốn ảnh mới vào plan thì ghi `redo` là `map`.

**Xoá ảnh gốc trên R2:** plan vẫn sửa được vì bản xem 1600px còn ở `work/`, nhưng bước chỉnh ảnh sẽ cần bản gốc. Chỉ xoá `trips/<chuyến>/` khi đã làm xong các nội dung của chuyến đó.

## Plan toàn video

`chi_video: true` trong `config.json` (từ 31/12/2026): workflow 1 ưu tiên lập plan video. Bài ảnh được vào plan nếu có `nhac_goi_y` và `ly_do_anh`, tối đa một phần năm số bài, không đứng đầu; làm bằng workflow 2, chạy tay.

- Nhập ảnh làm thêm `strips/<mã>.jpg` cho clip dài hơn 4 giây: khung dày, ghi giây. Bước look ghi `khuc` dùng được và khúc lộ mặt.
- Mỗi video trong plan có độ dài, khung, kiểu mở, kiểu kết, tiếng và khúc clip. `checks.py` bắt làm lại khi thiếu tư liệu, quá nhiều ảnh tĩnh, khúc lộ mặt, hoặc lặp khung, mở, kết, khúc.
- **Tư liệu nhỏ** (clip dưới 720p, ảnh cạnh dài dưới 1600px): bảng ảnh có chữ `NHO`, Pull Request báo số lượng, clip ngang nhỏ phải đặt trong khung (`vien`). Cách xử lý: [docs/05](../../docs/05-tu-lieu-chat-luong-kem.md).
- **Không bỏ sót clip:** clip nào không vào bài nào thì plan phải ghi lý do ở `clip_bo`, máy có kiểm.
- Chuyến nhập trước ngày này chưa có `strips/`. Muốn có thì nhập lại từ đầu.

## Công cụ ngoài

Plan ghi mỗi video cần gì từ bên ngoài (tạo cảnh AI, làm nét, nhạc…), mức cần, số cảnh và số giây. Cuối `plan.md` có bảng cộng của chuyến. Cộng mọi chuyến:

```sh
python3 working-space/tools/auto/plan_files.py cong-cu
```

Đây chỉ là ghi nhận để chọn gói: workflow chưa gọi công cụ nào, video vẫn dựng bằng cách thay thế.

## Khoá

GitHub Secrets: `CLAUDE_CODE_OAUTH_TOKEN`, `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET`. Repo cần bật: Settings → Actions → General → "Allow GitHub Actions to create and approve pull requests". Claude chỉ nhận khoá của chính nó.

Trên Mac: chép `tools/ci/r2.env.example` thành `~/.config/personal-social-content/r2.env`, điền, rồi `sh working-space/tools/ci/r2.sh check`.

## Chạy trên máy

```sh
uv run --script working-space/tools/photo/ingest.py da-lat-2026 --src ~/Anh/DaLat   # nhập từ thư mục trên máy
python3 working-space/tools/auto/stage1.py --chuyen da-lat-2026 --no-remote         # phân tích thật, tốn hạn mức; cần thư mục git sạch
uv run --script working-space/tools/photo/plan_page.py da-lat-2026                  # trang xem plan
python3 working-space/tools/auto/run_step.py look da-lat-2026 01                    # xem lời giao việc của một bước
uv run --no-project --with pytest,pytest-xdist,pillow,pyyaml python -m pytest -q -n 5 tests   # test, khoảng 1,5 phút
```

## File

`steps.json` lời giao việc · `config.json` model từng bước · `run_step.py` mở một phiên Claude · `checks.py` phép kiểm sau mỗi bước · `stage1.py` cả workflow 1 · `plan_files.py` plan.json → bảng và brief · `repo.py` git và PR · `rescue.py` cứu phần dở · `select_episode.py`, `set_status.py` đọc và đổi trạng thái trong bảng (cho workflow 2 và 3) · `stage3.py` cả workflow 3 · `../video/make_video.py` dựng video · `fake_claude.py` Claude giả · `probe_shell.py` thử quyền và việc giấu khoá · `../photo/ingest.py` nhập ảnh · `../photo/plan_page.py` trang xem.

## Workflow 3: Làm video

- **Chạy tay:** Actions > 3. Làm video > gõ mã, ví dụ `AG-20`. Để trống thì lấy video ⬜ đầu tiên. Muốn sửa video đã có: cùng mã, gõ vào ô "Ý muốn sửa".
- **Tự chạy** khi merge Pull Request của plan (`auto/<chuyến>-plan`) hoặc của một video (`auto/video-<mã>`): làm video kế tiếp. Đóng PR mà không merge thì không chạy gì.
- **Các bước:** `stage3.py pick` → `fetch` (clip gốc và nhạc từ R2, rồi tách khung và tìm khoảng không ai nói) → `make` (Claude viết `videos/<mã>/video.json` → code dựng → Claude soát từng tờ khung → dựng lại, tối đa hai lượt) → `share` (R2 `out/<chuyến>/<mã>.mp4`).
- **Bộ đăng bài** đi kèm mỗi video: 3 ảnh bìa (`videos/<mã>/bia-1.jpg`… trong git, hiện sẵn trong Pull Request; chỉ commit sau khi Claude soát xong), 3 chú thích kèm hashtag, giờ đăng gợi ý và nhắc nhãn AI (trong Pull Request). Chỉ đổi bìa hay chú thích thì chạy lại với "Ý muốn sửa", cảnh trong video giữ nguyên.
- **Xem video:** `sh working-space/tools/ci/r2.sh video an-giang AG-20`
- **Máy còn báo lỗi sau hai lượt soát** thì tên PR có `[CẦN XEM]` và liệt kê từng điều.
- **Nhạc:** file ở R2 `nhac/`, danh sách ở `../video/nhac.json`. Thêm bài: `sh working-space/tools/ci/r2.sh put bai.mp3 nhac/bai.mp3`, rồi thêm một dòng vào danh sách.
- **Máy tự báo khi dựng:** `TỐI` (cảnh u tối), `TIẾNG LẶP` (một đoạn tiếng phát lại nhiều lần), `HÌNH NHẢY`, `CÓ TIẾNG NÓI`, `TRÙNG`. Tiếng va đập chói được tự hạ xuống. Nhạc `khi: tram` bị chặn, trừ khi ghi `ly_do`.
- **Cần clip gốc:** đừng xoá `trips/<chuyến>/` trên R2 khi còn video chưa làm.

## Workflow 2: Làm bài ảnh

- **Chạy tay:** Actions > 2. Làm bài ảnh > gõ mã bài, và ô "Ý muốn sửa" nếu muốn sửa bài đã có.
- **Các bước:** `stage2.py pick` → `fetch` (ảnh gốc từ R2) → `make` (Claude viết `post.json` → code dựng → Claude soát ảnh đã dựng → code dựng lại) → `share` (R2 `out/<chuyến>/<mã>.zip`).
- **Xem bài:** `sh working-space/tools/ci/r2.sh bai an-giang AG-01`
- **Đổi màu cả kênh:** `mau` trong `config.json`, rồi chạy lại bài. Không tốn Claude cho phần đã viết.
- **Chưa làm:** video, bài thử nghiệm, bài có clip. `pick` bỏ qua chúng, trạng thái vẫn ⬜.
