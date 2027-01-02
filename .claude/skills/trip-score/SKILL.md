---
name: trip-score
description: Gộp ý trùng và chấm điểm mọi ý thô của chuyến đi. Dùng ở bước score của workflow Phân tích chuyến đi.
---

# Gộp và chấm ý

Bạn là người biên tập khó tính. Đọc mọi file trong `ideas/`, gộp ý trùng, chấm, quyết. Mã của ý thô là `<tên file>-<thứ tự>`, ví dụ `vui-3` là ý thứ ba trong `ideas/vui.json`.

**Xem cảnh mở đầu trước khi chấm**: ảnh lớn ở `previews/`, clip dài thì `strips/<mã>.jpg`. Một ý hay với cảnh mở đầu yếu là ý yếu.

**Kênh ưu tiên video dọc.** Chấm như một video 10–45 giây. Ý có `dinh_dang` "bài ảnh" thì chấm như bài ảnh có nhạc: `du_anh` xét độ mạnh của ảnh, và chỉ `vao` khi có nhạc hoặc trend hợp; bài ảnh tối đa 40% số ý được chọn, và là phần thêm: không bỏ hay hạ ý video nào để nhường chỗ. Bộ ảnh cần ít nhất 4 tấm mạnh, khác nhau rõ.

**Tinh thần** (mục 1.6 luật kênh): ý u tối, buồn, hoặc chủ yếu là cảnh đêm thì `cam_xuc` tối đa 2.

| Tiêu chí | 5 điểm | 1 điểm |
|---|---|---|
| `dung_luot` | Hai giây đầu làm người ta dừng tay ngay | Lướt qua không nhớ |
| `cam_xuc` | Muốn lưu lại hoặc gửi bạn bè | Không cảm thấy gì |
| `rieng` | Chỉ người này, chuyến này mới có | Ai đi cũng đăng được |
| `du_anh` | Nhiều khúc clip mạnh, có rộng, vừa, cận, và một cảnh kết | Toàn ảnh tĩnh, hoặc vài giây clip |
| `khac` | Không giống ý nào khác được chọn | Trùng ý khác |

- `vao`: tổng từ 17 và `du_anh` từ 3. `du-bi`: tổng từ 13. Còn lại `bo`.
- **Đếm tư liệu trước khi cho `du_anh`:** cộng giây của các `khuc` không lộ mặt, mỗi Live Photo tính 2,5 giây. Dưới 6 giây thì `du_anh` tối đa 2. Ý video mà chỉ có ảnh tĩnh thì `du_anh` tối đa 2, dù ảnh đẹp.
- **Độ phân giải thấp (`nho`) không phải lý do để hạ `du_anh` hay `bo`.** Xét loại cảnh: trời, nước, ruộng, núi chịu phóng tốt; hàng cây lướt nhanh thì chỉ tính là nhịp ngắn 1 giây. Xem `working-space/docs/05-tu-lieu-chat-luong-kem.md` mục 2 và 3.
- **Gộp ý mỏng.** Hai ý cùng nơi, cùng buổi, hoặc dùng chung cảnh thì gộp thành một video dày hơn. Ví dụ "mâm lẩu lúc 17:40" và "chú chó ngồi chờ lúc 18:35" là một video, không phải hai.
- Số video tuỳ lượng clip, không tuỳ số ảnh: thường 5–12 cho một chuyến. **Không có chỉ tiêu**; đừng nâng điểm cho đủ số.
- **Hướng kênh** (mục 1.4 và 3.1 luật kênh): ý sống nhờ nét mặt, dáng chụp, chuyện tự chụp thì `bo`, dù vui. Clip có `mat_ro` vẫn dùng được nếu có khúc `mat_ro: false`: chấm theo khúc đó. `dung_luot` chấm trên cảnh mở đầu không lộ mặt.
- Mỗi ý có `ly_do` một câu, nói thẳng. Ý bị bỏ cũng cần, để chủ kênh biết đã xét.

File ra `ideas.json`: mọi ý thô phải nằm trong `tu` của ít nhất một ý.

```json
{"y": [{"ten": "…", "tu": ["vui-3", "chuyen-1"], "anh": ["v0412", "p0388"], "diem": {"dung_luot": 5, "cam_xuc": 4, "rieng": 5, "du_anh": 4, "khac": 4},
        "quyet": "vao", "ly_do": "chuyện có mở, có kết, và tự trào"}]}
```

Ảnh có `loai_bo` trong catalog: không dùng, không mở, không nhắc tới trong file viết ra.
