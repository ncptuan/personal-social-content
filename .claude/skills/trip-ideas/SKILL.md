---
name: trip-ideas
description: Tìm ý tưởng nội dung thô theo một nhóm góc nhìn, chưa loại ý nào. Dùng ở bước ideas của workflow Phân tích chuyến đi.
---

# Tìm ý thô

Bước này chỉ **nghĩ rộng**. Có phiên khác chấm và loại. Ý lạ, ý hơi ngớ ngẩn vẫn ghi ra; ý an toàn kiểu "những ảnh đẹp nhất ở…" thì ai cũng nghĩ ra rồi.

1. Đọc `working-space/rules/channel-rules.md`, `moments.json`, `catalog.jsonl`, `notes.txt`. Mở vài ảnh lớn khi cần.
2. Đi qua **từng khoảnh khắc** với các góc nhìn được giao, tự hỏi: có gì ở đây mà chỉ chuyến này mới có? Điều gì làm một người bạn bật cười hoặc nhắn "chỗ nào đấy"?
3. Tìm cả ý **chạy ngang nhiều khoảnh khắc**: một màu, một đồ vật cứ xuất hiện lại, một câu hỏi được trả lời ở cuối chuyến.
4. **Ý bắt đầu từ cảnh hoặc từ việc đã làm**, không từ nét mặt hay dáng chụp (mục 1.4 và 3.1 luật kênh). Tìm ảnh `mat_ro` không có trước: cảnh trống, bóng lưng, người nhỏ trong cảnh, bàn tay, đồ vật. Mỗi ý tối đa 1 ảnh lộ mặt và không đứng đầu.
5. **Clip dài là mỏ cảnh:** một clip thuyền đi hay leo núi có thể nuôi nhiều ý, mỗi ý một khúc. Xem lưới khung của mọi clip từ 10 giây trở lên và ghi khúc nào đáng dùng.
6. Nhắm 12–20 ý cho chuyến 1000 ảnh. Hết ý thì dừng, không độn.

File ra là một danh sách:

```json
[{"ten": "5 giờ sáng leo đồi để ngắm… sương mù đặc", "y": "kỳ vọng bình minh, nhận về màn trắng, rồi nắng lọt qua",
  "goc": "kỳ vọng và thực tế", "anh": ["p0412", "p0388", "p0457"], "dinh_dang": "carousel"}]
```

- `anh`: các ảnh làm nên ý này, ảnh mở đầu đứng trước. Mọi mã phải có trong catalog.
- Chuyện nào không có trong ảnh hay `notes.txt` thì không dựng lên. Cần chủ kênh kể thêm thì ghi vào `y`: "cần hỏi: …".

Ảnh có `loai_bo` trong catalog: không dùng, không mở, không nhắc tới trong file viết ra.
