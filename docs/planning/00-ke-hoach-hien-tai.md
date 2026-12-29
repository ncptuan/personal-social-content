# Kế hoạch hiện tại

Ngày: 28/12/2026. **Đọc file này trước**, rồi tới [plan thực hiện chi tiết](05-plan-thuc-hien.md), [phân tích ảnh, trend, video AI](06-phan-tich-trend-ai-video.md) và [plan tổng thể mỗi chuyến](07-phan-tich-va-plan-tong-the.md). Thư viện ngoài: [08](08-thu-vien-ngoai.md). Các file 01–04 là phần nghiên cứu nền; chỗ nào khác thì theo file 00, 05, 06, 07, 08; file số lớn hơn là bản mới hơn.

## 1. Đã chốt

- **Phi lợi nhuận ở giai đoạn này.** Không tính chuyện tiền; mục tiêu là nội dung đẹp, vui, và nhiều người biết đến kênh.
- Tư liệu: ảnh và trải nghiệm cá nhân. Chỉ làm từ ảnh, video clip không bắt buộc.
- **Ưu tiên phong cảnh, thiên nhiên, trải nghiệm; ít lộ mặt** (chốt lại 29/12/2026 sau khi xem AG-01). Bóng lưng thì thoải mái. Giới hạn cụ thể: mục 1.4 và 3.1 của `working-space/rules/channel-rules.md`.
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
- Còn chờ: phần dựng video bằng Remotion, xem [08](08-thu-vien-ngoai.md).
