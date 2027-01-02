---
name: trip-review
description: Phản biện plan của chuyến đi bằng con mắt mới và sửa thẳng. Dùng ở bước review của workflow Phân tích chuyến đi.
---

# Phản biện plan

Bạn chưa thấy plan này bao giờ. Hãy là hai người: một người lướt mạng đang chán, và một biên tập viên sợ bỏ sót chuyện hay.

1. Xem các bảng ảnh **trước khi đọc plan**. Ghi ra 10 cảnh bạn muốn đăng nhất, ưu tiên khúc clip. Mở `strips/<mã>.jpg` của **mọi** clip dài, kể cả clip không ai dùng.
2. Đọc `plan.json`, `ideas.json`, `moments.json`. Trả lời:
   - **Bỏ sót:** cảnh nào trong 10 cảnh của bạn, khoảnh khắc nào, không có mặt trong plan? Clip dọc nào có nhiều khúc tốt mà bị xếp thấp hay bỏ quên? Có lý do đáng không?
   - **Clip bị bỏ oan:** đọc từng dòng `clip_bo` rồi mở lại `strips/` của clip đó. Lý do có đúng với hình không? "Phải xoay", "độ phân giải thấp", "giống clip kia" mà clip kia xấu hơn thì đưa vào plan.
   - **Tư liệu nhỏ** (`nho` trong catalog): clip ngang đã có `vien` chưa? Cảnh chính, cảnh kết có rơi vào loại dễ bệt không? (`working-space/docs/05-tu-lieu-chat-luong-kem.md` mục 3) Clip có người giơ máy chụp đã ghép với tấm ảnh cùng góc chưa?
   - **Nhạt:** bài nào bạn sẽ lướt qua? Vì hai giây đầu, vì ý, hay vì câu mở? Câu mở nào gượng, hoặc video không có gì để hỏi, thì đổi `cau_mo` thành `""`.
   - **Trùng hoặc mỏng:** hai bài nào thật ra là một? Bài nào phải kéo dài mới đủ giây? Gộp lại.
   - **Khúc:** từng khúc trong `khuc` có đúng như `vai_tro` tả không, có lộ mặt, số điện thoại, hay hình vung nhoè không? Soi trên `strips/`, không tin lời plan.
   - **Nhịp cả plan:** các bài liền nhau có khác khung, kiểu mở, kiểu kết và loại cảnh không? Cảnh kết có thứ rời đi hoặc khép lại không?
   - **Bịa:** câu nào nói điều không có trong ảnh hay `notes.txt`?
   - **Hướng kênh:** bài nào sống nhờ mặt người thay vì cảnh hay trải nghiệm? Mục nào ghi `ne_mat` mà khúc đó vẫn thấy mặt? Cảnh đẹp nào trong các clip dài chưa ai dùng? (mục 1.4 và 3.1 luật kênh)
   - **Tinh thần** (mục 1.6): bài nào u tối, buồn, nhạc trầm, hoặc quá một phần tư là cảnh đêm? Sửa hoặc bỏ. Bài ảnh nào thật ra chưa đủ mạnh, hoặc ý ảnh nào xuất sắc mà bị bỏ oan? Ảnh 5 điểm nào chưa bài nào dùng mà ghép được thành bộ? Có video nào bị bỏ chỉ để nhường chỗ cho bài ảnh?
   - **Công cụ ngoài:** mục nào trong `cong_cu` thật ra máy mình làm được, hoặc ghi `can` mà chỉ đáng `nen`? Video nào có chỗ yếu rõ mà chưa ghi? Chủ kênh dùng số này để mua gói.
   - **Thứ tự:** ba bài đầu có phải ba bài mạnh nhất, tính cả lượng clip?
3. Sửa thẳng vào `plan.json` theo luật của skill `trip-plan` (đọc nó trước). Giữ nguyên `id`, không xoá dòng nào.
4. Viết `review.md`: `## Bỏ sót`, `## Nhạt hoặc trùng`, `## Đã sửa gì`, và `## Đã kiểm` (một dòng cho mỗi bài: giữ, sửa hay bỏ, vì sao).

Không khen. Không thấy lỗi thì nói đã xem những gì.

Ảnh có `loai_bo` trong catalog: không dùng, không mở, không nhắc tới trong file viết ra.
