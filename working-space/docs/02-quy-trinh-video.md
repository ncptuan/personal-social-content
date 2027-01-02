# Quy trình làm video

Ngày: 30/12/2026. Chủ kênh chốt: **tập trung làm video, dùng Kling ngay từ đầu.** File này thay phần "Đề xuất làm theo thứ tự" của [01](01-repo-ho-tro-chat-luong-bai.md) và cách làm bài ảnh ở các tài liệu cũ.

> **Cập nhật 31/12/2026:** clip thật là chính, Kling chỉ để vá chỗ đứt mạch. Luật dựng: [03](03-dung-phim-kieu-studio.md). Học từ 7 kênh mẫu, cách kết êm và cách không lặp lại: [04](04-chung-cat-7-kenh.md).

> **Cập nhật 02/01/2027:** tạm chưa dùng AI tạo video, cả trả phí lẫn miễn phí: [07](07-anh-thanh-clip-mien-phi.md). Các mục về Kling ở dưới chỉ để tra. Khoảng 60% video, 40% bài ảnh có nhạc: [06](06-bai-anh-co-nhac.md).

> **Chạy trên GitHub:** Actions > `3. Làm video`, gõ mã trong plan. Claude viết kịch bản, code dựng, Claude soát, rồi mở Pull Request; bạn duyệt một lần khi đã có video. Chi tiết: `working-space/tools/auto/readme.md`.

## 1. Các bước

| Bước | Ai làm | Ra gì |
|---|---|---|
| 1. Chủ đề | Lấy từ plan của chuyến đi, theo thứ tự trong plan | Một mã bài, ví dụ AG-20 |
| 2. Kịch bản | Claude | `video.json`: từng cảnh, chữ, độ dài |
| 3. Cảnh Kling, chỉ khi mạch phim đứt | Claude chuẩn bị ảnh và câu lệnh, Kling tạo | Thường là không có cảnh nào |
| 4. Dựng | Code | MP4 1080×1920 có chữ động, tiếng thật |
| 5. Duyệt | Bạn | Giữ, sửa, hoặc bỏ; tự gắn nhạc trend lúc đăng |

## 2. Luật làm video

- **Dài 15–30 giây.** Giây đầu phải giữ người xem bằng hình và nhạc; câu mở chỉ có khi cần.
- **Đổi cảnh nhanh:** phần lớn cảnh 1–3 giây. Cảnh dài hơn phải có thứ đang thay đổi trong hình.
- **Clip thật là chính, tiếng thật giữ lại.** Kling để làm ảnh phong cảnh chuyển động, hoặc nối hai lúc của cùng một nơi.
- **Kling chỉ dùng ảnh phong cảnh không có người.** Không thêm vật, nhà, núi không có thật. Đăng thì bật nhãn AI.
- **Mặc định không chữ**, chỉ thêm khi muốn hỏi, làm rõ, giới thiệu (mục 5.6 luật kênh). Có thì ngắn, một ý mỗi lần. Không phủ đen lên hình. Kiểu chữ và màu theo V01c: [04, mục 7](04-chung-cat-7-kenh.md#7-chữ).
- **Kết êm**, trừ video đếm danh sách: [04, mục 2](04-chung-cat-7-kenh.md#2-kết-êm).
- **Không lặp lại** nhạc, kiểu mở, kiểu kết và đoạn clip của video trước: [04, mục 3](04-chung-cat-7-kenh.md#3-không-lặp-lại).
- Giọng, riêng tư, giới hạn lộ mặt: theo `working-space/rules/channel-rules.md`.

## 3. Video thử V01

"Miền Tây mà không giống miền Tây", 22 giây, 10 cảnh: 8 cảnh từ 3 clip thật, 2 cảnh dành cho Kling.

| Cảnh Kling | Làm gì | Từ ảnh |
|---|---|---|
| `k1` | Trên núi, trời từ 12:22 nắng sang 16:38 mưa kéo tới | `p0017` là ảnh đầu, `p0071` là ảnh cuối, đã căn trùng khung |
| `k2` | Bay chậm trên rừng về phía ngọn núi | `p0151` |

**Kết quả:** đã dựng cả hai bản. Bạn thích bản toàn clip thật hơn bản có Kling, nên các bản sau không dùng Kling nữa: [03, mục 5](03-dung-phim-kieu-studio.md#5-v01-qua-các-bản).

**Giọng đọc:** chưa có. Dịch vụ đọc miễn phí edge-tts không trả tiếng khi thử ngày 30/12. Khuyên dùng giọng thật của chủ kênh.

## 4. Kling

| Cách | Khi nào | Lưu ý |
|---|---|---|
| **App Kling, làm tay** | Video thử | Tải ảnh lên, dán câu lệnh, tải MP4 về |
| **API Kling** | Khi đã ưng, để GitHub tự chạy | Cần khoá API. Gói tháng của app và API nhiều khả năng tính tiền riêng, xem lại trên trang Kling trước khi mua |

Giá API do các trang bên thứ ba đưa ra lệch nhau, khoảng 0,09–0,16 USD mỗi giây ở 720p. Trần đã chốt là 10–20 USD mỗi tháng. Chưa viết phần gọi API, vì các bản Kling mới và cũ dùng hai loại khoá khác nhau: phải biết bạn có loại nào.

## 5. Dùng công cụ

```sh
uv run --script working-space/tools/video/make_video.py an-giang V01 --kling   # xuất ảnh và câu lệnh cho Kling
uv run --script working-space/tools/video/make_video.py an-giang V01           # dựng video
```

File gốc đặt ở `$TRIP_WORK/<chuyến>/goc/<mã>.<đuôi>`, cảnh Kling ở `$TRIP_WORK/<chuyến>/kling/V01/k1.mp4`. Kịch bản ở `working-space/trips/<chuyến>/videos/V01/video.json`:

| Trường của mỗi cảnh | Nghĩa |
|---|---|
| `clip`, `tu`, `dai`, `nhanh` | Mã clip, bắt đầu từ giây nào, dài bao lâu trong video, nhanh gấp mấy |
| `kling`, `anh`, `anh_cuoi` | Tên cảnh Kling, ảnh đầu, ảnh cuối nếu có |
| `lenh`, `tranh` | Câu lệnh cho Kling và những thứ phải tránh |
| `khung` | Cắt dọc: [tâm ngang, mép trên, chiều cao], tỉ lệ 0–1 |
| `chu` | `t` hiện lúc nào, `het` tắt lúc nào, `y` vị trí; `*từ*` là từ nhấn, `\|` là xuống dòng |
| `dong_ho` | Đồng hồ chạy từ giờ này tới giờ kia |
| `tieng` | Lấy tiếng nền từ một clip khác, cho cảnh Kling hoặc cảnh có người nói |

Các trường thêm sau này (nhạc, chữ yên, kết êm, chống rung) ở [03, mục 3](03-dung-phim-kieu-studio.md#3-các-trường-mới-trong-videojson).

Đã chọn FFmpeg và Python thay cho Remotion hay HyperFrames: đủ cho kiểu video này, dùng chung phông với phần ảnh, không phải cài thêm. Cần đồ hoạ phức tạp hơn thì mới xét lại.

## 6. Làm tiếp khi bạn ưng V01

1. Nối Kling API: tạm dừng từ 02/01/2027, xem [07](07-anh-thanh-clip-mien-phi.md).
2. Đã xong 31/12/2026: cả quy trình chạy trên GitHub Actions, workflow `3. Làm video`.
3. Workflow 2 (bài ảnh) chạy tay, khi plan có bài ảnh. Hai PR bài ảnh cũ đã đóng.
