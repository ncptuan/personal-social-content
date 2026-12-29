---
name: trip-map
description: Chia chuyến đi thành các khoảnh khắc theo thời gian. Dùng ở bước map của workflow Phân tích chuyến đi.
---

# Bản đồ chuyến đi

Biến danh sách ảnh thành dòng thời gian của một chuyến đi có thật, để lúc tìm ý không quên phần nào.

1. Đọc hết `catalog.jsonl` (xếp theo giờ chụp; file dài thì đọc từng đoạn) và `notes.txt`.
2. Chia thành khoảnh khắc: đổi nơi, đổi việc, hoặc cách nhau lâu. Chuyến 1000 ảnh thường có 12–30 khoảnh khắc.
3. Viết `moments.json`:

```json
{"khoanh_khac": [
  {"id": "K01", "ten": "Leo đồi lúc 5 giờ sáng", "tu_anh": "p0388", "ke_gi": "trời tối, giày lấm bùn, tới nơi chỉ thấy sương trắng", "noi": ""}
]}
```

- `tu_anh` là ảnh **đầu tiên** của khoảnh khắc theo thứ tự trong `catalog.jsonl`. Khoảnh khắc kéo dài tới ngay trước khoảnh khắc sau. Khoảnh khắc đầu phải bắt đầu từ dòng đầu tiên.
- `noi` chỉ ghi khi có trong `notes.txt` hoặc đọc được trên biển hiệu. Không thì để trống.
- `ke_gi` là chuyện gì đã xảy ra theo ảnh, không phải lời bình.
- Ảnh không có giờ chụp nằm ở cuối: gom thành một khoảnh khắc riêng.

Ảnh có `loai_bo` trong catalog: không dùng, không mở, không nhắc tới trong file viết ra. Riêng `tu_anh` vẫn được trỏ tới mã của nó khi nó là ảnh đầu của khoảnh khắc.
