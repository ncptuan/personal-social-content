# Kế hoạch hiện tại

Ngày: 28/12/2026. **Đọc file này trước**, rồi tới [plan thực hiện chi tiết](05-plan-thuc-hien.md), [phân tích ảnh, trend, video AI](06-phan-tich-trend-ai-video.md) và [plan tổng thể mỗi chuyến](07-phan-tich-va-plan-tong-the.md). Thư viện ngoài: [08](08-thu-vien-ngoai.md). Các file 01–04 là phần nghiên cứu nền; chỗ nào khác thì theo file 00, 05, 06, 07, 08; file số lớn hơn là bản mới hơn.

> **Đổi hướng 30/12/2026: chỉ làm video, bắt đầu từ chủ đề chủ kênh đưa ra. Từ 31/12: clip thật là chính, Kling chỉ để vá, dồn sức vào [khâu dựng](../../working-space/docs/03-dung-phim-kieu-studio.md).** Đọc [quy trình video](../../working-space/docs/02-quy-trinh-video.md) và [bản chưng cất từ 7 kênh mẫu](../../working-space/docs/04-chung-cat-7-kenh.md) trước; chỗ nào ở dưới nói về bài ảnh thì tạm dừng.

> **Cập nhật 02/01/2027: khoảng 60% video, 40% [bài ảnh có nhạc](../../working-space/docs/06-bai-anh-co-nhac.md). Không bớt video để đạt tỉ lệ. [Tạm chưa dùng AI tạo video](../../working-space/docs/07-anh-thanh-clip-mien-phi.md), cả trả phí lẫn miễn phí.**

## 1. Đã chốt

- **Phi lợi nhuận ở giai đoạn này.** Không tính chuyện tiền; mục tiêu là nội dung đẹp, vui, và nhiều người biết đến kênh.
- Tư liệu: ảnh và trải nghiệm cá nhân. Clip thật là nguồn chính của video. Tạm chưa dùng AI tạo video (chốt 02/01/2027).
- **Ưu tiên phong cảnh, thiên nhiên, trải nghiệm; ít lộ mặt** (chốt lại 29/12/2026 sau khi xem AG-01). Bóng lưng thì thoải mái. Giới hạn cụ thể: mục 1.4 và 3.1 của `working-space/rules/channel-rules.md`.
- Video tươi sáng, truyền động lực, có nhiệt huyết tuổi trẻ; khoảng 60% video, tối đa 40% bài ảnh có nhạc, không bớt video để đạt tỉ lệ (chốt 02/01/2027).
- Mỗi video kết êm, và không lặp lại nhạc hay nội dung của video trước (chốt 31/12/2026).
- Tiếng Việt.
- AI làm hết sức: phân tích, chọn, chỉnh, dàn trang, viết. **Bạn duyệt một lần ở cuối** rồi tự đăng.

## 2. Có nên mua action camera?

**Chưa.** Action camera hợp quay chuyển động (lặn, xe máy, leo núi) với góc rất rộng, không hợp kiểu ảnh đẹp, tĩnh. Khi muốn thử clip, dùng điện thoại hoặc X-E4 quay vài đoạn 3–5 giây. Chỉ mua khi đã nhiều lần thấy thiếu một loại cảnh mà hai thiết bị đó không quay được.

## 3. Chụp từ giờ

- Đặt X-E4 chụp **RAW+JPG** (FINE+RAW). RAW cứu được cháy sáng, thiếu sáng, lệch màu.
- JPG vẫn là nguồn chính; chỉ mở RAW cho ảnh đinh bị lỗi sáng. RAW nặng hơn nhiều (khoảng 25–55MB một tấm) nên cần chú ý thẻ nhớ và dung lượng.
- Mỗi cảnh chụp thêm: một khung dọc, một ảnh chi tiết, một ảnh rộng, một ảnh có bạn trong cảnh.
- Cuối ngày ghi 3–5 dòng: đi đâu, chuyện gì vui. Đây là chất liệu cho chú thích, AI không tự bịa được.

## 4. Dây chuyền

Ảnh đi qua cloud, không gửi trong chat.

```
Bạn: tạo thư mục chuyến đi trên R2 (trips/{tên-chuyến}/), đưa toàn bộ ảnh vào,
     thêm notes.txt nếu muốn, rồi bấm "Run workflow" trên GitHub
AI:  lọc ảnh mờ, ảnh trùng → chọn ảnh đẹp → chỉnh màu, cắt khung
     → xếp thành bài (carousel, ảnh đơn, video dọc từ ảnh) → viết chú thích
     → gói thành một trang xem trước
Bạn: giữ, bỏ, hoặc yêu cầu sửa → tự đăng
```

- **Chỉnh ảnh:** sáng, màu, cắt khung, nắn thẳng, hạt phim; chỉnh da nhẹ. Không bóp mặt, dáng, không ghép bạn vào nơi chưa đến.
- **Người khác trong ảnh:** trang xem trước đánh dấu ảnh có mặt người lạ để bạn quyết.
- **Trend:** trước mỗi đợt, AI tra định dạng và cách viết đang được chuộng; phong cách màu giữ cố định.
- **Phong cách đề xuất:** "phim điện ảnh tĩnh" (ấm, xanh trầm, hạt nhẹ), giọng viết vui, gần gũi. Chốt bằng mắt bạn ở bước thử.

## 5. Lộ trình

Bản chi tiết, chia 6 chặng: [05](05-plan-thuc-hien.md#6-các-chặng).

| Bước | Làm | Xong khi |
|---|---|---|
| 1. Kho trên cloud | Bucket R2, cách đưa ảnh lên, một chuyến đi đầu tiên | Hệ thống đọc được thư mục chuyến đi |
| 2. Thử phong cách | 12 ảnh lấy từ R2, 3 kiểu chỉnh đặt cạnh nhau | Bạn chọn được một kiểu |
| 3. Đợt nội dung đầu | Một chuyến: 3–5 bài hoàn chỉnh | Bạn muốn đăng |
| 4. Tự động | GitHub Actions như [04](04-luu-tru-va-tu-dong.md) | Bấm một nút là ra trang duyệt, không cần mở máy |

## 6. Lưu trữ và AI

- **Lưu trữ: R2** (chốt 28/12), tài khoản đang có, lớp **Standard**, thêm một bucket riêng cho dự án này. Không có gói phải mua: 10GB đầu miễn phí cho cả tài khoản, sau đó 0,015 USD/GB mỗi tháng đến hết ngày 15/03/2027, rồi lên 0,0185 USD (theo thông báo trên dashboard R2, xem 28/12/2026). Dự kiến dưới 100GB, xoá bớt hằng tuần; đưa ảnh lên từ MacBook.
- **AI: chỉ Claude.** Chưa mua gói Google AI: gói đó không bao gồm API cho workflow tự động, theo nguồn đã tra chỉ kèm một ít tín dụng hằng tháng.
- Nếu muốn thử Gemini: dùng API trả theo lượng, so trên cùng 50 ảnh rồi quyết. Không gửi ảnh cá nhân qua gói API miễn phí, vì Google dùng dữ liệu gói đó để cải thiện sản phẩm.

Chưa biết: chỉnh ảnh bằng code đẹp tới đâu so với chỉnh tay. Bước 2 trả lời câu này; nếu chưa đạt thì đổi công cụ (ví dụ darktable, hoặc preset Lightroom) trước khi đi tiếp.

## Tiến độ 29/12/2026

- Workflow 1 đã chạy thật với chuyến An Giang; plan 14 bài đã duyệt.
- Workflow 2 làm được bài toàn ảnh, tự chạy sau mỗi lần merge. Cách dùng: `working-space/tools/auto/readme.md`.
- Kiểu màu đã chốt: `nang-gat` (Nắng gắt), thay cho "phim điện ảnh tĩnh" đề xuất lúc đầu.

## Tiến độ 31/12/2026

- Chủ kênh chưa ưng AG-01 và AG-03: kiểu bài ảnh đã cũ. Dừng làm bài ảnh.
- Có bộ dựng video `working-space/tools/video/make_video.py`, dùng FFmpeg và Python thay cho Remotion.
- V01 (An Giang): chủ kênh thích bản không Kling hơn, đủ mức đăng nhưng chưa "wow". Bản V01b dựng kiểu studio được 8/10, kết còn cụt và có lỗi nên không đăng. V01c và V01d sửa phần đó; **chủ kênh chọn V01c** (31/12/2026). Video sau làm theo plan của chuyến đi, không chọn đề tài tuỳ hứng.
- Plan An Giang đổi thành toàn video: V01c đã xong, 5 video chờ làm, bắt đầu từ AG-20 (leo Núi Cấm). AG-10 tạm hoãn.
- Workflow 1 ưu tiên plan video, bài ảnh tối đa một phần năm (`chi_video` trong `config.json`), có dải khung dày để chọn khúc clip.
- Workflow `3. Làm video` dựng video trên GitHub Actions. Workflow 2 chỉ cho bài ảnh, chạy tay.
- Chưa có: gọi Kling tự động, giọng đọc.

## Tiến độ 02/01/2027

- Chủ kênh chốt tỉ lệ khoảng 60% video, 40% bài ảnh có nhạc, thay mức một phần năm. Đã đối chiếu nguồn ngoài và ảnh thật của hai chuyến. Máy kiểm trần 40% cho mỗi plan.
- Tạm chưa dùng AI tạo video. DepthFlow (miễn phí) đã thử, chủ kênh xem hai clip và chưa ưng.
- Plan `an-giang-2025`: 5 video giữ nguyên, thêm hai bài ảnh AGB-08 (bồ câu Trà Sư) và AGB-09 (cả hội nhìn từ sau lưng).
