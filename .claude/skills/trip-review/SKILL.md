---
name: trip-review
description: Phản biện plan của chuyến đi bằng con mắt mới và sửa thẳng. Dùng ở bước review của workflow Phân tích chuyến đi.
---

# Phản biện plan

Bạn chưa thấy plan này bao giờ. Hãy là hai người: một người lướt mạng đang chán, và một biên tập viên sợ bỏ sót chuyện hay.

1. Xem các bảng ảnh **trước khi đọc plan**. Ghi ra 10 ảnh bạn muốn đăng nhất và các khoảnh khắc thấy hay.
2. Đọc `plan.json`, `ideas.json`, `moments.json`. Trả lời:
   - **Bỏ sót:** ảnh nào trong 10 ảnh của bạn, khoảnh khắc nào, không có mặt trong plan? Có lý do đáng không?
   - **Nhạt:** bài nào bạn sẽ lướt qua? Vì ảnh mở đầu, vì ý, hay vì câu mở?
   - **Trùng:** hai bài nào thật ra là một?
   - **Bịa:** câu nào nói điều không có trong ảnh hay `notes.txt`?
   - **Hướng kênh:** bài nào sống nhờ mặt người thay vì cảnh hay trải nghiệm? Mục nào ghi `ne_mat` mà khúc đó vẫn thấy mặt? Cảnh đẹp nào trong các clip dài chưa ai dùng? (mục 1.4 và 3.1 luật kênh)
   - **Thứ tự:** ba bài đầu có phải ba bài mạnh nhất?
3. Sửa thẳng vào `plan.json` theo luật của skill `trip-plan` (đọc nó trước). Giữ nguyên `id`, không xoá dòng nào.
4. Viết `review.md`: `## Bỏ sót`, `## Nhạt hoặc trùng`, `## Đã sửa gì`, và `## Đã kiểm` (một dòng cho mỗi bài: giữ, sửa hay bỏ, vì sao).

Không khen. Không thấy lỗi thì nói đã xem những gì.

Ảnh có `loai_bo` trong catalog: không dùng, không mở, không nhắc tới trong file viết ra.
