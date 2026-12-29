# Lưu trữ tập trung và chạy tự động bằng GitHub

Ngày: 28/12/2026. Đề xuất, chờ duyệt. Thay cho phần "chỉ chạy trên máy" trong [02](02-kien-truc-va-lo-trinh.md).

## 1. Lưu trữ: Cloudflare R2

| Phương án | Đọc tự động từ GitHub | Nhận xét |
|---|---|---|
| **Cloudflare R2** | Dễ, khoá S3 | **Chọn.** Bạn đã dùng ở các repo kia; không tính phí tải ra |
| Google Drive | Được, OAuth dễ hết hạn | Đang lẫn nhiều tài liệu, đúng thứ bạn muốn thoát |
| Google Photos | Không | Từ 31/03/2025 API chỉ đọc được ảnh do chính app tạo |
| Backblaze B2 | Được | Chưa tra giá trong lượt này |

**Giá R2:** 10GB đầu miễn phí, sau đó 0,015 USD/GB mỗi tháng. 120GB ảnh gốc (ước lượng 10.000 ảnh) khoảng **1,7 USD/tháng**. Chỉ đưa ảnh đã lọc lên thì ít hơn nhiều.

> **Giá sắp tăng:** 0,015 lên 0,0185 USD/GB mỗi tháng. Đăng ký trả theo lượng mới: từ 01/01/2027. Đăng ký đang có (trường hợp của mình): giữ giá cũ đến 15/03/2027. Với giá mới, 120GB khoảng 2 USD/tháng.

**Cách tổ chức**, một bucket riêng cho dự án này:

```
inbox/{chuyến}/       bạn thả ảnh, clip mới vào đây
originals/{chuyến}/   bản gốc, không sửa
previews/{chuyến}/    bản 1600px
renders/{bài}/        ảnh đã grade, video
music/  luts/         tài nguyên dùng chung
```

- **Đưa ảnh lên:** từ Mac bằng `rclone` (đã cài), theo từng chuyến, không đổ cả Drive sang.
- **R2 không phải bản sao lưu duy nhất.** Vẫn giữ ảnh gốc ở Drive.

## 2. Luồng tự động

```
Bạn thả ảnh vào inbox/
      │
[Workflow 1: nhập]      EXIF, bản xem, gom ảnh giống, nhúng tìm kiếm
      │
[Workflow 2: soạn]      Claude chọn ảnh, viết chú thích, đề xuất lịch ─► Pull Request
      │                 bạn duyệt trên điện thoại: merge là duyệt
[Workflow 3: dựng]      grade, cắt khung, video, giọng ─► renders/
      │
[Workflow 4: đăng]      theo lịch ─► nền tảng; sau đó lấy số liệu về
```

Giống cách hai giai đoạn, hai lần duyệt của `ai-media-content`.

| Phần | Đặt ở đâu |
|---|---|
| Code, luật, kịch bản, danh sách bài, lịch | Git (repo **private**) |
| Ảnh, video, database | R2 |
| Khoá | GitHub Secrets |

Lưu ý kỹ thuật:

- Database SQLite trên R2 dễ bị hai workflow ghi đè nhau: cho các workflow ghi chung một `concurrency group`.
- Ảnh xem trong Pull Request cần link có chữ ký, có hạn.
- Nhập toàn kho lần đầu nên chạy trên Mac; GitHub chỉ xử lý ảnh mới.
- Repo private có giới hạn phút chạy miễn phí; video dài tốn phút. Kiểm lại hạn mức của gói trước khi dựng.
- Xoá toạ độ GPS khỏi mọi file đăng công khai.

## 3. Đăng tự động đến đâu

| Nền tảng | Qua API | Cách làm lúc đầu |
|---|---|---|
| Facebook Page | Được, cần Page | Lên lịch bằng Meta Business Suite |
| Instagram | Được với tài khoản Professional, có giới hạn số bài/ngày | Như trên |
| YouTube | Được; các nguồn nói trái nhau việc project chưa kiểm duyệt có bị ép private không | Thử một lần để biết |
| TikTok | App chưa được duyệt chỉ đăng được private; đẩy vào hộp nháp thì được | Workflow đẩy nháp, bạn bấm đăng |

Đích thực tế: **tự động đến khâu nháp hoặc lên lịch**, đăng hẳn tự động mở dần khi app được duyệt. Nhạc trend trên TikTok và Instagram thường chỉ thêm được trong app, nên bước bấm tay còn có ích.

## 4. Grade ảnh

- Mỗi phong cách là một file LUT (`.cube`) và vài thông số (hạt, viền, chữ), lưu trong git.
- Trước khi áp LUT: cân sáng và cân trắng từng ảnh để cả bộ đồng màu.
- Python làm được toàn bộ, chạy được trên GitHub. Bạn xem trước và chỉnh cường độ khi duyệt.

Phần chỉnh ảnh trước đây mình đề nghị hoãn; vì bạn đặt chất lượng hình ảnh lên đầu nên nó thành phần lõi.

## 5. Chi phí dự kiến

| Khoản | Mức |
|---|---|
| R2 | 0 đến khoảng 2 USD/tháng |
| GitHub Actions | 0 nếu trong hạn mức miễn phí |
| Claude Code | Gói đang dùng |
| Nhạc bản quyền, giọng trả phí | Tuỳ chọn |

## Nguồn

- [Giá Cloudflare R2](https://developers.cloudflare.com/r2/pricing/)
- [Google Photos API: thay đổi](https://developers.google.com/photos/support/updates)
- [TikTok Content Posting API: bị ép private khi chưa duyệt](https://www.amzuconsulting.ca/insights/tiktok-api-posts-publishing-as-private/)
- [Instagram Graph API: giới hạn đăng](https://preflight.social/guides/instagram-graph-api-publishing)
