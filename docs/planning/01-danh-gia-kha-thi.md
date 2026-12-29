# Travel AI Studio: đánh giá khả thi

> Viết cho phạm vi ban đầu (chủ yếu video, chạy trên máy). Các khuyến nghị hoãn Photo Editor và không dùng GitHub, R2 đã được thay bằng [03](03-chien-luoc-kenh.md) và [04](04-luu-tru-va-tu-dong.md).

Ngày: 28/12/2026. Đầu vào: [khung sơ bộ](../idea/Khung_so_bo_Travel_AI_Studio.pdf), ba repo `ai_postcast_english_learning`, `ai-media-content`, `ai-historical-video`, và một lượt tra cứu web.

## 1. Kết luận

**Làm được.** Không có phần nào cần huấn luyện mô hình, cloud hay công nghệ chưa có sẵn. Máy M3 Pro 18GB đủ dùng.

Khung của GPT đúng hướng ở các nguyên tắc: không đè ảnh gốc, phân tích một lần rồi lưu, người duyệt trước khi xuất. Mình đề nghị đổi 6 điểm (mục 3), quan trọng nhất là **làm thử một video trước khi xây thư viện ảnh**.

| Chức năng | Khả thi | Độ khó | Ghi chú |
|---|---|---|---|
| Đồng bộ Drive, lập chỉ mục | Cao | Thấp đến vừa | Vướng nhất là đăng nhập OAuth (mục 4) |
| Tìm ảnh bằng tiếng Việt | Cao | Vừa | Chạy được trên máy; chất lượng tiếng Việt phải đo |
| Chỉnh ảnh | Làm được, giá trị thấp | Vừa | Ảnh JPG đã qua giả lập phim của Fuji |
| Video kể chuyện 9:16 và 16:9 | Cao | Vừa | Tái dùng được nhiều từ ba repo |
| Video đủ hay để có người xem | **Chưa biết** | | Rủi ro lớn nhất, chỉ đăng thử mới biết |

## 2. Lấy lại được gì từ ba repo

| Phần | Nguồn | Cách dùng |
|---|---|---|
| Mỗi bước một skill Claude Code, kết quả ghi ra file, người duyệt giữa các bước | cả ba | Giữ nguyên cách làm |
| Luật kênh trong một file, bảng planning, mã tập | `ai-media-content/working-space/rules`, `channel_planning` | Viết luật mới cho kênh du lịch |
| Giọng đọc tiếng Việt chạy trên máy (VieNeu) | `ai-media-content/working-space/tools/voice` | Chép sang, dùng gần như nguyên |
| Mốc thời gian từng chữ để làm phụ đề (Whisper) | `tools/align` | Chép sang |
| Trộn tiếng, chỉnh âm lượng, ghép đoạn | `tools/render/build_part.py`, `mix_part.py` | Lấy ý, viết lại cho ảnh |
| Phép kiểm tự động sau mỗi bước | `tools/auto/checks.py`, lệnh `kiem` của `toon/dung.py` | Lấy ý: kiểm chữ tràn khung, thiếu ảnh, sai thời lượng |

**Không nên lấy:**

- **GitHub Actions và R2.** Ảnh cá nhân nằm ở máy bạn và Drive, đưa lên máy chủ GitHub chỉ thêm rủi ro và việc.
- **Bộ vẽ hoạt hình Lemo-Opuscar.** Nó vẽ nhân vật; video của bạn dựng từ ảnh thật.

**Điểm khác lớn nhất so với khung GPT:** ba repo của bạn gọi AI qua Claude Code (gói thuê bao), không viết code gọi API. Làm y như vậy thì việc chọn ảnh và viết kịch bản không phát sinh phí API, chỉ tốn hạn mức của gói.

## 3. Sáu điểm nên đổi so với khung GPT

### 3.1. Làm một video trước, xây thư viện sau

GPT đặt Photo Manager làm MVP, video ở giai đoạn 4. Như vậy phải xây xong ba tầng mới biết video có đáng xem không. Một video đầu tiên chỉ cần một thư mục ảnh tải tay, không cần Drive API, database hay giao diện.

### 3.2. Tìm ảnh bằng mô hình chạy trên máy, không caption toàn bộ qua API

GPT đề xuất gửi từng ảnh qua Vision API để mô tả và gắn tag. Cách tốt hơn:

- Dùng mô hình nhúng ảnh và chữ (ví dụ SigLIP 2, đa ngôn ngữ) chạy trên máy. Ảnh không rời máy, không tốn phí.
- Chỉ cho Claude xem ảnh nhỏ của khoảng 50–150 ảnh đã lọc khi chọn ảnh cho một video.

SigLIP 2 được huấn luyện trên dữ liệu 109 ngôn ngữ nhưng khoảng 90% là tiếng Anh, và mình không tìm thấy số đo riêng cho tiếng Việt. Cần thử trên ảnh của bạn. Nếu kém thì để Claude dịch câu tìm sang tiếng Anh trước khi tìm.

### 3.3. Không tải ảnh gốc khi chỉ cần lập chỉ mục

Máy còn trống **85GB**. Với 8–15MB một ảnh (ước lượng cho JPG X-E4), 10.000 ảnh là 80–150GB, **có thể không vừa**.

Drive API có sẵn `md5Checksum`, `thumbnailLink` và `imageMediaMetadata` (thông số chụp). Vậy chỉ cần lưu bản xem cỡ 1600px (khoảng vài GB cho 10.000 ảnh), và chỉ tải ảnh gốc của những ảnh được chọn vào video. Cần kiểm ở bước đầu: các trường nào thực sự có dữ liệu với ảnh của bạn, và ảnh nhỏ lấy được tới cỡ nào.

### 3.4. Lọc ảnh gần giống, không chỉ ảnh trùng byte

Checksum chỉ bắt được file giống hệt. Ảnh chụp liên tiếp một cảnh sẽ lọt hết vào danh sách chọn. Cần thêm: gom theo thời gian chụp và so độ giống hình (perceptual hash), rồi giữ ảnh nét nhất mỗi nhóm.

### 3.5. Ảnh ngang đưa vào khung dọc là bài toán riêng

Ảnh X-E4 tỉ lệ 3:2. Cắt thẳng sang 9:16 chỉ còn khoảng **38% chiều ngang**. Mỗi cảnh cần chọn một trong ba cách: chọn điểm cắt, lia ngang qua ảnh, hoặc đặt ảnh giữa nền mờ. Người duyệt phải chỉnh được điểm cắt. Khung GPT chưa nhắc tới.

### 3.6. Hoãn Photo Editor

Ảnh JPG đã được máy ảnh áp màu, dư địa chỉnh thêm hẹp hơn RAW. Công cụ sẵn có (Lightroom, app Fujifilm, Photos) làm việc này tốt hơn thứ tự viết bằng Pillow. Trong video chỉ cần đồng bộ sáng và màu giữa các cảnh. Nếu bạn vẫn cần preset riêng thì làm sau.

## 4. Rủi ro và cách xử lý

| Rủi ro | Chi tiết | Xử lý |
|---|---|---|
| **Đăng nhập Drive hết hạn 7 ngày** | `drive.readonly` là quyền bị hạn chế. App ở trạng thái "Testing" thì token hết hạn sau 7 ngày | Chuyển sang "In production" (không xác minh). Các nguồn nói trái nhau việc này có hết lỗi không, nên phải thử. Phương án lùi: đăng nhập lại mỗi tuần, hoặc Google Drive for desktop |
| Thư mục chia sẻ | Tài khoản chính có thể chỉ có quyền xem | Vì cả hai tài khoản là của bạn, có thể đăng nhập thẳng tài khoản chứa ảnh |
| Lộ dữ liệu riêng | Ảnh, database, token OAuth, toạ độ GPS | Repo để private; `.gitignore` ảnh, cache, database, token ngay từ commit đầu |
| Thiếu GPS | X-E4 chỉ có vị trí nếu ghép với app điện thoại lúc chụp | Gán địa điểm theo thư mục chuyến đi, bạn xác nhận |
| AI kể sai chuyện | Đoán địa điểm, bịa cảm xúc, bịa sự kiện | Bạn viết vài dòng ghi chú cho mỗi chuyến; AI chỉ kể từ ghi chú, metadata và những gì thấy trong ảnh |
| Người lạ trong ảnh | Đăng công khai mặt người khác | Bạn duyệt từng ảnh trước khi đăng; không nhận diện khuôn mặt |
| Bản quyền nhạc | Nhạc không rõ quyền có thể bị tắt tiếng | Chỉ dùng nhạc có giấy phép, hoặc thêm nhạc ngay trong TikTok |
| Nhãn AI | TikTok yêu cầu gắn nhãn nội dung AI trông như thật; nguồn bên thứ ba nói giọng máy đọc thông thường chưa bắt buộc | Vẫn ghi "Giọng đọc tạo bằng máy (VieNeu-TTS)"; xem lại chính sách trước khi đăng |
| Quyền dùng giọng VieNeu | Ghi chú trong repo: Apache-2.0, theo lời tác giả, chưa có nguồn thứ hai | Chấp nhận, hoặc **dùng giọng thu của chính bạn** (hợp kênh cá nhân hơn) |
| Người xem không hứng thú | Video ghép ảnh tĩnh rất phổ biến | Giai đoạn 0 đăng thử; điểm khác biệt nên là câu chuyện và giọng của bạn |

## 5. Chi phí

| Khoản | Chi phí |
|---|---|
| Drive API, SQLite, FFmpeg, mô hình tìm ảnh, VieNeu, Whisper | Không tốn phí |
| Claude Code (chọn ảnh, viết kịch bản) | Nằm trong gói đang dùng, tốn hạn mức |
| Vision API để caption toàn bộ kho | Không cần theo hướng đề xuất |
| TTS trả phí, nhạc bản quyền | Tuỳ chọn |

Chạy Claude Code tự động không người trông (`claude -p`) tính hạn mức thế nào thì các nguồn đang nói khác nhau. Ở dự án này bạn chạy tay và duyệt trực tiếp nên không bị ảnh hưởng.

## 6. Câu hỏi cần bạn trả lời

Các câu này không chặn giai đoạn 0, trừ câu 1 và 2.

1. Chuyến đi nào làm video đầu tiên? Tải khoảng 100–300 ảnh về một thư mục trên máy.
2. Giọng đọc: giọng bạn thu, hay VieNeu?
3. Mục đích: lưu kỷ niệm, hay xây kênh có người xem và kiếm tiền? Câu trả lời quyết định đầu tư bao nhiêu vào kịch bản và nhịp dựng.
4. Ngôn ngữ video: tiếng Việt, hay cả tiếng Anh?
5. Ảnh trên Drive đang chia thư mục thế nào (theo chuyến, năm, hay chung)?
6. Bạn có thật sự cần chỉnh ảnh trong hệ thống này không?

## Nguồn đã tra

- [Drive API: files](https://developers.google.com/drive/v3/reference/files)
- [Quyền truy cập Drive API](https://developers.google.com/workspace/drive/api/guides/api-specific-auth)
- [Google: màn hình app chưa xác minh và phạm vi quyền](https://support.google.com/cloud/answer/13807380?hl=en)
- [Diễn đàn rclone: token Drive hết hạn sau 7 ngày](https://forum.rclone.org/t/7-day-reconnect-of-google-drive-oauth/50148/3.md)
- [SigLIP 2 (arXiv 2502.14786)](https://arxiv.org/abs/2502.14786)
- [TikTok: nội dung do AI tạo](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content)
- [Hootsuite: chính sách nhãn AI của TikTok](https://blog.hootsuite.com/ai-disclosure-policy-for-tiktok/)
