# Thư viện ngoài có thể dùng

Ngày: 29/12/2026. Câu hỏi của chủ kênh: lemo-opuscar, video-shotcraft, Remotion và các thư viện khác có giúp được không? **Có, chủ yếu ở nút 2 "Làm nội dung".** Nút 1 (phân tích) không cần thêm gì.

> Cập nhật 30/12/2026: video thử đầu tiên dựng bằng FFmpeg và Python, chưa cần Remotion. Xem [quy trình video](../../working-space/docs/02-quy-trinh-video.md).
>
> Cập nhật 31/12/2026: thêm phông Lora (chữ có chân, giấy phép OFL) và `pysilero-vad` (MIT, tìm chỗ có người nói trong tiếng nền).

## 1. Thực tế từ chuyến An Giang

Chuyến thử đầu tiên có 87 ảnh và **73 clip** (khoảng 30 phút, clip nào cũng có tiếng; 54 clip ngắn dưới 4 giây). Vì vậy dựng video từ **clip thật** quan trọng hơn mình nghĩ lúc đầu, và là tiêu chí chính để chọn thư viện.

## 2. Đề xuất

| Việc | Dùng | Vì sao | Giấy phép |
|---|---|---|---|
| **Dựng video** từ clip, ảnh, chữ, phụ đề | **Remotion** | Viết video bằng React, ghép clip thật với chữ và chuyển cảnh, chạy được trên GitHub | Miễn phí cho cá nhân và công ty tới 3 người |
| **Công thức cảnh quay**, nhịp, chuyển cảnh | **video-shotcraft** | Bộ skill cho Claude Code, dựng trên Remotion, hơn 100 "thẻ cảnh"; có xuất sang JianYing (CapCut Trung Quốc). Làm cho video quảng cáo sản phẩm, nên mình lấy thẻ hợp du lịch chứ không dùng nguyên bộ | Apache-2.0 |
| **Bài đồ hoạ đặc biệt**: bản đồ hành trình, mở đầu, bài thử nghiệm | **lemo-opuscar** | Bạn đã có và đã quen; 99 phong cách vẽ bằng code. Thế mạnh là hoạt hình, không phải ghép clip | Code MIT; tài liệu CC BY-NC; phim bạn làm ra là của bạn |
| **Màu phim** | File `.cube` tạo từ Fuji-Recipe-Converter, áp bằng FFmpeg hoặc Python | Công thức màu Fuji đổi thành bảng màu, dùng chung cho cả ảnh lẫn clip | MIT |
| **Lời nói trong clip** | Whisper, có sẵn trong `tools/align` của dự án cũ | Biết mọi người nói gì trong clip: câu đùa hay thường nằm ở tiếng, không ở hình. Đồng thời làm phụ đề | Đã dùng |

## 3. Để sau, hoặc không dùng

| Thư viện | Nhận xét |
|---|---|
| DepthFlow | Biến ảnh tĩnh thành chuyển động 2.5D theo chiều sâu, miễn phí, có thể thay một phần Kling. Giấy phép AGPL, bản mới nhất mình thấy từ 2024. Đã thử 02/01/2027, chủ kênh chưa ưng: [kết quả](../../working-space/docs/07-anh-thanh-clip-mien-phi.md) |
| Bảng màu Fujifilm trong open-fuji | CC BY-NC-SA: không dùng cho mục đích thương mại. Kênh bây giờ phi lợi nhuận, nhưng sau này có thể kiếm tiền, nên tránh ngay từ đầu |
| FujifilmCameraProfiles (abpy) | Bảng màu tốt, chưa rõ giấy phép |
| darktable | Dành cho RAW của X-E4, khi có |

## 4. Nguyên tắc

- **Một công cụ dựng chính là Remotion.** Hai bộ dựng song song cho cùng một loại video thì gấp đôi việc sửa.
- Ghim đúng phiên bản, như dự án cũ đã làm với lemo.
- video-shotcraft có nhiều bản sao trên GitHub; chỉ lấy từ repo gốc `Vincentwei1021/video-shotcraft`, và đọc nội dung skill trước khi cài.
- Chốt bằng cách thử: cùng một bài video của An Giang, dựng bằng Remotion và bằng lemo, rồi bạn chọn.

## Nguồn

[Remotion: giấy phép](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) · [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) · [Fuji-Recipe-Converter](https://github.com/sadziu/Fuji-Recipe-Converter) · [open-fuji](https://github.com/rayli09/open-fuji) · [FujifilmCameraProfiles](https://github.com/abpy/FujifilmCameraProfiles) · [DepthFlow](https://pypi.org/project/depthflow/0.8.0/) · lemo-opuscar: file `LICENSE` trong bản trên máy
