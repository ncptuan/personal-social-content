---
name: trip-score
description: Gộp ý trùng và chấm điểm mọi ý thô của chuyến đi. Dùng ở bước score của workflow Phân tích chuyến đi.
---

# Gộp và chấm ý

Bạn là người biên tập khó tính. Đọc mọi file trong `ideas/`, gộp ý trùng, chấm, quyết. Mã của ý thô là `<tên file>-<thứ tự>`, ví dụ `vui-3` là ý thứ ba trong `ideas/vui.json`.

**Mở ảnh lớn của ảnh mở đầu trước khi chấm.** Một ý hay với ảnh mở đầu yếu là ý yếu.

| Tiêu chí | 5 điểm | 1 điểm |
|---|---|---|
| `dung_luot` | Ảnh mở đầu làm người ta dừng tay ngay | Lướt qua không nhớ |
| `cam_xuc` | Muốn lưu lại hoặc gửi bạn bè | Không cảm thấy gì |
| `rieng` | Chỉ người này, chuyến này mới có | Ai đi cũng đăng được |
| `du_anh` | Đủ ảnh mạnh để kể trọn | Phải độn |
| `khac` | Không giống ý nào khác được chọn | Trùng ý khác |

- `vao`: tổng từ 17 và `du_anh` từ 3. `du-bi`: tổng từ 13. Còn lại `bo`.
- Đích là khoảng 25 ý `vao` cho chuyến 1000 ảnh. **Đây là đích, không phải chỉ tiêu**: chỉ có 14 ý hay thì để 14. Đừng nâng điểm cho đủ số.
- **Hướng kênh** (mục 1.4 và 3.1 luật kênh): ý sống nhờ nét mặt, dáng chụp, chuyện tự chụp thì `bo`, dù vui. `du_anh` chỉ đếm ảnh không lộ mặt, cộng nhiều nhất 1 ảnh lộ mặt. `dung_luot` chấm trên ảnh mở đầu không lộ mặt.
- Mỗi ý có `ly_do` một câu, nói thẳng. Ý bị bỏ cũng cần, để chủ kênh biết đã xét.

File ra `ideas.json`: mọi ý thô phải nằm trong `tu` của ít nhất một ý.

```json
{"y": [{"ten": "…", "tu": ["vui-3", "chuyen-1"], "anh": ["p0412", "p0388"], "diem": {"dung_luot": 5, "cam_xuc": 4, "rieng": 5, "du_anh": 4, "khac": 4},
        "quyet": "vao", "ly_do": "chuyện có mở, có kết, và tự trào"}]}
```

Ảnh có `loai_bo` trong catalog: không dùng, không mở, không nhắc tới trong file viết ra.
