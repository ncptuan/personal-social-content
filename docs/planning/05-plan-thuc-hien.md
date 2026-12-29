# Plan thực hiện chi tiết

Ngày: 28/12/2026. Mục tiêu và những điều đã chốt: [00-ke-hoach-hien-tai.md](00-ke-hoach-hien-tai.md). File này trả lời: làm gì, theo thứ tự nào, lấy lại gì từ dự án cũ, cần bạn trả lời gì. Chưa có dòng code nào được viết.

> Cách phân tích chuyến đi ~1000 ảnh, cách lấy trend và chỗ dùng video AI: [06](06-phan-tich-trend-ai-video.md). Chỗ nào khác thì theo 06.
>
> **Công đoạn phân tích và plan tổng thể (~25 nội dung mỗi chuyến): [07](07-phan-tich-va-plan-tong-the.md).** Bước 1–4 ở mục 5 dưới đây thuộc nút "Phân tích chuyến đi", bước 5–9 thuộc nút "Làm nội dung".

## 1. Việc cần quyết trước tiên: repo đang public

> **Đã chốt 29/12/2026: giữ public**, để không tốn phút GitHub Actions. Workflow đã đổi theo: ảnh, `notes.txt` và link xem ảnh không nằm trong git hay Pull Request. Phần còn công khai: bảng plan, brief, mô tả ảnh bằng chữ, giờ chụp.
>
> Thư viện ngoài (Remotion, video-shotcraft, lemo-opuscar…): [08](08-thu-vien-ngoai.md).

`ncptuan/personal-social-content` hiện là **public** (và còn trống, chưa đẩy gì lên). Dự án này khác ba dự án cũ: Pull Request sẽ chứa ghi chú chuyến đi, chú thích chưa đăng và link xem ảnh cá nhân. Để public thì ai cũng mở được các link đó khi chúng còn hạn.

**Đề xuất lúc đầu (chủ kênh không chọn): đổi sang private trước lần push đầu tiên.** Đổi lại, repo private có giới hạn phút GitHub Actions miễn phí mỗi tháng (repo public thì không). Dây chuyền ảnh nhẹ hơn dựng hoạt hình nhiều nên mình nghĩ đủ, nhưng sẽ đo ở chặng 5.

## 2. Bức tranh khi xong

```
Bạn, trên MacBook                      GitHub Actions                          Bạn, trên điện thoại hoặc máy
─────────────────                      ──────────────                          ─────────────────────────────
trips/da-lat-2026/ lên R2   ─►   bấm "Run workflow", gõ da-lat-2026
(ảnh + notes.txt)                 1 nhập ảnh        (code)
                                  2 gom, lọc        (code)
                                  3 chọn ảnh        (Claude nhìn ảnh)
                                  4 lên ý tưởng bài (Claude, có tra trend)
                                  5 chỉnh ảnh       (Claude chọn thông số, code chỉnh)
                                  6 dàn trang       (code)
                                  7 viết chú thích  (Claude)
                                  8 soát lại        (phiên Claude khác + phép kiểm bằng code)
                                  9 đóng gói   ────────────────────────►   mở link xem trước
                                                                            giữ / bỏ / yêu cầu sửa
                                  chạy lại đúng phần cần sửa  ◄────────     gõ ý sửa vào workflow
                                                                            merge = duyệt, rồi tự đăng
```

Nguyên tắc: **code làm việc đo đếm và xử lý ảnh, Claude làm việc cần mắt nhìn và câu chữ.** Claude không tự vẽ lại ảnh; nó nhìn ảnh rồi quyết thông số. Vì vậy ảnh luôn là ảnh thật của bạn, và dựng lại lúc nào cũng ra y hệt. Ngoại lệ duy nhất là vài clip chuyển động bằng AI, luôn được ghi chú để gắn nhãn (06, mục 5).

## 3. Lấy lại được gì từ dự án cũ

Nguồn chính là `ai-media-content`, bản mới nhất trong ba repo. Đường dẫn dưới đây tính từ `working-space/tools/`.

### Chép sang, sửa ít

| File | Làm gì | Phải sửa |
|---|---|---|
| `ci/r2.sh`, `ci/r2.env.example` | Đẩy, tải, liệt kê R2, tạo link xem 7 ngày | **Đường dẫn khoá đang trỏ vào `~/.config/ai-media-content/r2.env`.** Không đổi thì sẽ ghi ảnh vào bucket của dự án kia |
| `auto/run_step.py` | Chạy một bước bằng một phiên Claude riêng, giấu khoá, phân loại lỗi | Đường dẫn chuyến đi, danh sách công cụ được dùng |
| `auto/rescue.py`, `ci/save_logs.py` | Cứu phần dở khi hỏng; cất nhật ký | Đường dẫn, tên thư mục |
| `ci/setup-env.sh` | Cài máy GitHub | Giữ `system`, `claude`, `rclone`; bỏ `lemo`, `align`, `voice`; thêm ExifTool và trình duyệt để dàn trang |
| `.github/workflows/1-noi-dung.yml` | Khung workflow: khoá phiên bản, giới hạn giờ, không để khoá lộ | Tên bước, thêm bước tải ảnh từ R2 |

### Lấy khung, viết lại ruột

| File | Giữ | Viết mới |
|---|---|---|
| `auto/stage1.py` | Chạy từng bước, lưu tiến độ, chạy tiếp từ chỗ dở, thử lại 2 lần | Danh sách bước |
| `auto/repo.py` | Nhánh, commit, Pull Request | Bỏ phần bảng planning (`row`, `mark`) |
| `auto/checks.py` | Cách kiểm: code kiểm, Claude không tự nhận là xong | Phép kiểm cho ảnh |
| `auto/fake_claude.py`, `tests/auto` | Chạy khô không tốn hạn mức | Chuyến đi mẫu |
| `docs/templates/owner-review.md` | Cách bạn ghi ý sửa theo mục | Mục theo từng bài |
| Skill `viewer-review`, `honesty-check`, `apply-review`, `publish-pack` | Người soát là phiên khác, không phải người viết | Nội dung cho ảnh và chú thích |
| `rules/channel-rules.md` | Cách viết luật; mục "không bịa rồi kể như thật" | Luật kênh mới |

### Để dành, chưa dùng

Giọng VieNeu (`voice/`) và căn chữ (`align/`): chỉ cần khi có video kể chuyện.

### Không dùng

Bộ vẽ hoạt hình Lemo và `render/toon`, `stage2.py`, `evidence/`, các skill tìm tập và nghiên cứu truyện, toàn bộ phần dạy tiếng Anh.

### Phải làm mới hoàn toàn

Đọc và lọc ảnh, chỉnh màu, dàn trang carousel, trang xem trước, skill chọn ảnh. **Đây là phần quyết định đẹp hay không**, và ba dự án cũ không có gì tương đương.

## 4. Tổ chức

**R2, bucket `personal-social-content`:**

```
trips/da-lat-2026/          bạn đưa lên; hệ thống chỉ đọc, không sửa, không xoá
  *.JPG  *.RAF  *.HEIC  notes.txt
work/da-lat-2026/           bản xem nhỏ, để chạy lại không phải tải ảnh gốc
out/da-lat-2026/
  xem-truoc.html            một file, mở trên điện thoại được
  bai-01/ 01.jpg 02.jpg … caption.txt
```

**Git (không chứa ảnh):**

```
CLAUDE.md
.claude/skills/
  photo-curate/  post-plan/  photo-edit/  caption-write/  post-review/  trend-scan/
.github/workflows/  1-noi-dung.yml   thu-may-chu.yml
working-space/
  rules/channel-rules.md
  style/            look.json, *.cube, mẫu dàn trang, font
  tools/  photo/    layout/   auto/   ci/
  trips/da-lat-2026/
    photos.json  catalog.json  ideas.json  posts.json  edits.json  review.md  auto/state.json
  trends/2027-01.md
tests/
```

`.gitignore` chặn mọi đuôi ảnh, video, `.env` ngay từ commit đầu; thêm một test báo lỗi nếu có ảnh lọt vào git.

## 5. Từng bước làm gì

| # | Bước | Ai | Chi tiết | Kiểm bằng code |
|---|---|---|---|---|
| 1 | Nhập | Code | Tải từng ảnh từ R2, đọc EXIF (gồm giả lập phim Fuji đã dùng), xoay đúng chiều, tạo bản 1600px, xoá bản gốc khỏi máy chạy để không đầy ổ | Đủ số ảnh, không ảnh nào hỏng mà không báo |
| 2 | Gom, lọc | Code | Đo độ nét, cháy sáng, tối đen; gom ảnh chụp liền nhau bằng thời gian và độ giống; xếp hạng trong nhóm, không loại hẳn ảnh nào; dò có mặt người hay không (không nhận diện là ai) | Đủ số ảnh trong danh sách; ảnh bị xếp dưới có lý do |
| 3 | Chọn | Claude `photo-curate` | Nhìn đủ mọi ảnh qua bảng ảnh nhỏ có đánh số, xem kỹ khoảng 150, ghi `catalog.json` và kho ý tưởng `ideas.json`. Làm một lần cho mỗi chuyến | Mã ảnh có thật; khoảnh khắc nào cũng có đại diện hoặc lý do |
| 4 | Lên bài | Claude `post-plan` | Lấy từ kho ý tưởng, đọc ghi chú và file trend, làm 3–5 bài mỗi đợt: một ý chính, ảnh nào, thứ tự, ảnh mở đầu, định dạng | Không dùng một ảnh ở hai bài; đủ số ảnh |
| 5 | Chỉnh | Claude `photo-edit` + code | Claude ghi thông số từng ảnh; code chỉnh; Claude nhìn trước/sau, sửa tối đa 3 vòng | Không cháy thêm vùng sáng, màu trong một bài đồng đều |
| 6 | Dàn trang | Code | Ảnh, chữ, khung theo mẫu; xuất carousel dọc và khung 9:16; tuỳ chọn video từ ảnh | Đúng kích thước, chữ không tràn, không che mặt |
| 7 | Chú thích | Claude `caption-write` | Tiếng Việt, theo giọng đã chốt; một bản cho mỗi nền tảng; hashtag | Độ dài, không dùng câu trong danh sách tránh |
| 8 | Soát | Claude `post-review`, phiên mới | Nhìn thành phẩm như người lướt mạng: có dừng lại không, chỗ nào xấu, câu nào nhạt, chi tiết nào không có trong ghi chú | Hết lỗi nặng, tối đa 2 vòng sửa |
| 9 | Đóng gói | Code | Xoá GPS và EXIF riêng tư, đẩy `out/`, làm trang xem trước, mở Pull Request | Không còn GPS trong file xuất |

**Chỉnh ảnh gồm:** đưa về cùng mặt bằng sáng và cân trắng → bảng màu của kênh → chỉnh riêng (vùng tối, trời, da) → nắn thẳng, cắt → hạt phim. Ảnh đã chụp bằng giả lập phim khác nhau (ví dụ Classic Chrome và Provia) phải bù khác nhau, nếu không áp chung một bảng màu sẽ ra lệch.

**Trend:** Claude chỉ đọc được những gì có trên web, **không lướt được feed TikTok hay Instagram**. Bài nào bạn thấy hay thì dán link hoặc mô tả vào `trends/`, đó là nguồn tốt hơn.

**Lời kể:** không có trong ảnh, EXIF hay `notes.txt` thì không viết như thật. Không đoán địa danh; chỗ nào không chắc thì để dấu hỏi trên trang xem trước.

## 6. Các chặng

Sau mỗi chặng mình dừng lại cho bạn xem.

> **Tiến độ 29/12/2026:** đổi thứ tự theo ý chủ kênh: dựng khung workflow trước, rồi chạy và sửa thẳng trên workflow. Đã có: khung chép từ `ai-media-content`, workflow `1. Phân tích chuyến đi`, `Thử máy chủ`. Đã thử bằng ảnh giả và Claude giả, **chưa chạy với ảnh thật, R2 thật hay trên GitHub**. Chưa có: workflow `2. Làm nội dung` (chờ chọn phong cách). Cách dùng: `working-space/tools/auto/readme.md`.

### Chặng 1. Nền móng

- **Bạn:** tạo bucket và khoá riêng; điền file khoá theo mẫu; đưa một chuyến đi lên.
- **Mình:** khung thư mục, `.gitignore`, `CLAUDE.md`, chép và sửa `r2.sh`.
- **Xong khi:** `r2.sh check` đạt trên đúng bucket mới, và liệt kê được ảnh chuyến đi.

### Chặng 2. Phân tích và plan tổng thể

- **Mình:** toàn bộ nút "Phân tích chuyến đi" theo [07](07-phan-tich-va-plan-tong-the.md), chạy trên MacBook với ảnh thật.
- **Bạn:** tự chọn trước 20 ảnh thích nhất để so.
- **Xong khi:** đạt ba mốc ở mục 9 của 07, và bạn duyệt xong plan tổng của chuyến đầu.

### Chặng 3. Tìm phong cách (quan trọng nhất)

- **Mình:** chọn 12 ảnh đa dạng (nắng gắt, tối, có người, phong cảnh, đồ ăn), chỉnh theo 3 kiểu, đặt cạnh ảnh gốc. Kiểu 1 là "phim điện ảnh tĩnh", kiểu 2 trong và sáng, kiểu 3 đậm và tương phản. Kèm một carousel mẫu cho kiểu bạn thích nhất.
- **Xong khi:** bạn chọn được một kiểu.
- **Nếu cả ba đều chưa đẹp:** thử darktable hoặc bảng màu làm từ Lightroom trước khi đi tiếp. Không xây chặng 4 trên một phong cách chưa ưng.

### Chặng 4. Làm 3–5 nội dung đầu của plan, chạy tay trên MacBook

- **Mình:** luật kênh, 6 skill, dàn trang, trang xem trước. Chạy bước 5–9 cho các dòng đầu của plan tổng.
- **Xong khi:** có 3–5 bài và bạn muốn đăng ít nhất 2 bài mà không phải sửa nhiều. Ý bạn sửa được ghi ngược vào luật và skill.

### Chặng 4b. Thử video AI

- **Mình:** 3 ảnh phong cảnh qua Kling và Muse, đặt cạnh bản zoom nhẹ miễn phí. Chỉ chạy khi bạn đồng ý chi phí.
- **Xong khi:** bạn quyết dùng hay bỏ.

### Chặng 5. Đưa lên GitHub Actions

- **Mình:** workflow, chạy tiếp từ chỗ dở, ô "ý muốn sửa", chạy khô bằng Claude giả rồi chạy thật.
- **Bạn:** thêm khoá vào GitHub Secrets.
- **Xong khi:** chuyến thứ hai đi từ thư mục R2 tới trang xem trước mà không mở MacBook; đo được số phút và hạn mức Claude mỗi chuyến.

### Chặng 6. Đăng thật và học

- **Bạn:** đăng, ghi lại bài nào được lưu và chia sẻ nhiều.
- **Mình:** cập nhật luật theo kết quả, thêm video từ ảnh nếu cần.

Chưa làm: tự đăng, tự chạy theo lịch, tìm kiếm toàn kho ảnh, video có giọng đọc.

## 7. Rủi ro chính

| Rủi ro | Cách xử lý |
|---|---|
| Chỉnh bằng code chưa đủ đẹp | Chặng 3 kiểm sớm, có phương án đổi công cụ |
| AI chọn ảnh không hợp gu bạn | Trang xem trước có mục "suýt được chọn"; ảnh bạn đổi được ghi lại làm ví dụ cho lần sau |
| Chú thích nghe như AI | Lấy 5–10 câu bạn tự viết làm mẫu giọng; phiên soát riêng |
| Hạn mức Claude dùng chung với ba dự án kia | Bấm chạy tay, tránh giờ các dự án kia chạy theo lịch; code lọc bớt ảnh trước khi Claude nhìn |
| Xoá R2 hằng tuần làm mất ảnh gốc | Giữ bản gốc ở nơi khác; hệ thống không bao giờ tự xoá `trips/` |
| Lộ nơi ở, lịch đi lại | Xoá GPS; đăng sau khi đã về; đánh dấu ảnh có biển số, số nhà, giấy tờ |

## 8. Câu hỏi cần bạn trả lời

Trả lời ngắn cũng được. Câu nào bỏ trống thì mình dùng phương án mặc định.

### Cần có để bắt đầu chặng 1

1. ~~Đổi repo sang private được không?~~ Đã trả lời 29/12/2026: giữ public.
2. **Chuyến đi đầu tiên là chuyến nào, khoảng bao nhiêu ảnh?** Nên là chuyến bạn thích nhất; cỡ 1000 ảnh cũng được.
3. **Tạo bucket `personal-social-content` và khoá riêng cho nó chưa?** Đừng dán khoá vào chat.

### Cần có trước chặng 3

4. **Gu của bạn:** 3–5 tài khoản hoặc ảnh bạn thấy đẹp. *Mặc định: mình tự đề xuất 3 kiểu.*
5. **X-E4 đang dùng giả lập phim nào?** *Mặc định: đọc từ file ảnh.*
6. **Có ảnh điện thoại lẫn vào không?** *Mặc định: có, nhận cả HEIC.*

### Cần có trước chặng 4

7. **Tên kênh**, và có muốn chữ ký nhỏ trên ảnh không? *Mặc định: chưa có tên, không đóng dấu.*
8. **Giọng viết:** xưng gì (mình, tôi, tớ), hài tới mức nào? Dán 5–10 câu bạn từng đăng thì tốt nhất. *Mặc định: "mình", vui nhẹ, tự trào.*
9. **Chữ trên ảnh:** thích có, hay để ảnh sạch? *Mặc định: chỉ ảnh đầu có chữ.*
10. **Bạn bè, người thân, trẻ em trong ảnh có được đăng không?** *Mặc định: luôn đánh dấu để bạn quyết, không chọn ảnh có trẻ em làm ảnh chính.*
11. **Nền tảng đăng trước?** *Mặc định: Instagram và Facebook, rồi TikTok dạng ảnh.*
12. **Mỗi tuần muốn đăng mấy bài?** *Mặc định: 3.*

### Khi nào nghĩ ra cũng được

13. **Xoá R2 hằng tuần:** xoá cả `out/` hay chỉ `trips/`? *Mặc định: chỉ xoá `trips/`; phần còn lại nhẹ.*
14. **Có chuyện hay kỷ niệm nào bạn đặc biệt muốn kể, hoặc điều gì tuyệt đối không muốn nhắc tới?**
