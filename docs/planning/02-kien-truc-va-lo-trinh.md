# Travel AI Studio: kiến trúc và lộ trình đề xuất

> **Đã đổi hướng cùng ngày.** Phạm vi, lộ trình và lưu trữ nay theo [03-chien-luoc-kenh.md](03-chien-luoc-kenh.md) và [04-luu-tru-va-tu-dong.md](04-luu-tru-va-tu-dong.md).

Ngày: 28/12/2026. Lý do cho các lựa chọn: [01-danh-gia-kha-thi.md](01-danh-gia-kha-thi.md). Đây là đề xuất, chờ bạn duyệt.

## 1. Nguyên tắc

- Chạy trên máy, không cloud. Python cho phần máy làm, skill Claude Code cho phần cần phán đoán, bạn duyệt giữa các bước.
- Mỗi bước đọc file và ghi file, chạy lại được mà không làm lại bước trước.
- Ảnh gốc chỉ đọc.

## 2. Luồng

```
Drive (chỉ đọc) ─► sync ─► SQLite + bản xem 1600px ─► nhúng ảnh, gom ảnh gần giống
                                                              │
ghi chú chuyến đi ──────────────► skill chọn ảnh ◄── tìm kiếm ┘
                                        │  [bạn duyệt ảnh]
                                  skill viết lời
                                        │  [bạn duyệt lời]
                        tải ảnh gốc đã chọn + thu giọng + căn chữ
                                        │
                                  dựng 9:16 và 16:9
                                        │  [bạn duyệt video]
                                  gói đăng (bạn tự đăng)
```

Trung tâm của một video là file `scenes.json`: mỗi cảnh ghi ảnh nguồn, câu đọc, kiểu chuyển động, điểm cắt cho từng khung. Sửa file này rồi dựng lại, không phải gọi AI lại.

## 3. Cấu trúc thư mục

```
.claude/skills/        trip-select, trip-script, trip-review
working-space/
  rules/               luật kênh
  tools/
    library/           sync, exif, thumbnail, embed, dedupe, search
    voice/  align/     chép từ ai-media-content
    render/            dựng từ ảnh
  trips/{TRIP-ID}/     notes.md, shortlist.json, script.vi.txt, scenes.json, review/
  data/                library.db, previews/, originals/   (không commit)
  publish/             video và caption                    (không commit media)
docs/
```

## 4. Công nghệ

| Việc | Chọn | Ghi chú |
|---|---|---|
| Drive | Google Drive API, quyền chỉ đọc | |
| Metadata | `imageMediaMetadata` của Drive; Pillow đọc EXIF khi đã có file | ExifTool chưa cài, chỉ thêm nếu cần trường riêng của Fuji |
| Database | SQLite | Theo các trường ở mục 03 của khung GPT, thêm `phash`, `burst_group`, `embedding` |
| Tìm ảnh | SigLIP 2 chạy trên máy (MPS) | So vector trực tiếp là đủ cho 10.000 ảnh, không cần vector database |
| Chọn ảnh, viết lời | Skill Claude Code | |
| Giọng | VieNeu hoặc giọng bạn thu | |
| Phụ đề | Whisper, từ `tools/align` | |
| Dựng | Python sinh khung hình, đẩy vào FFmpeg | Thử `zoompan` trước; nếu rung thì tự sinh khung |
| Duyệt | Trang HTML tĩnh: lưới ảnh, lời, video | Phản hồi trong chat. Chỉ làm web app khi thấy bất tiện |

## 5. Lộ trình

Qua được tiêu chí mới sang giai đoạn sau.

### Giai đoạn 0: một video, làm thử

- **Vào:** một thư mục 100–300 ảnh tải tay, vài dòng ghi chú chuyến đi.
- **Làm:** thu nhỏ ảnh, Claude đề xuất 12–20 ảnh và lời, thu giọng, dựng video dọc 45–60 giây có phụ đề.
- **Đạt khi:** bạn muốn đăng video đó. Đăng vài video rồi xem phản ứng.
- **Nếu không đạt:** sửa kịch bản và cách dựng, chưa xây gì thêm.

### Giai đoạn 1: thư viện

- **Làm:** OAuth, đồng bộ một thư mục mẫu, metadata, bản xem, checksum, gom ảnh gần giống, SQLite.
- **Đạt khi:** chạy lại lần hai không tải lại và không tạo bản ghi trùng; đăng nhập còn dùng được sau hơn 7 ngày; đo được dung lượng và thời gian để ước lượng cho toàn kho.

### Giai đoạn 2: tìm kiếm

- **Làm:** nhúng ảnh, lệnh tìm theo câu tiếng Việt, trang lưới kết quả.
- **Đạt khi:** thử 20 câu tìm do bạn đặt, ít nhất 16 câu có ảnh đúng trong 20 kết quả đầu.
- Sau đó quét toàn kho.

### Giai đoạn 3: dây chuyền video

- **Làm:** nối thư viện vào giai đoạn 0, thêm khung 16:9, chỉnh điểm cắt, skill và phép kiểm tự động, đồng bộ sáng và màu giữa các cảnh.
- **Đạt khi:** từ tên chuyến đi ra bản nháp cả hai khung, bạn chỉ can thiệp ở ba điểm duyệt.

### Để sau

Preset chỉnh ảnh, dashboard web, image-to-video, tự đăng, chạy theo lịch.

## 6. Bước tiếp theo

Bạn chọn chuyến đi đầu tiên và kiểu giọng (câu 1 và 2 trong tài liệu đánh giá). Có hai thứ đó là bắt đầu giai đoạn 0 được.
