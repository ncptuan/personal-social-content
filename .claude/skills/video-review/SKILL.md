---
name: video-review
description: Soát video vừa dựng bằng con mắt mới rồi sửa thẳng kịch bản. Dùng ở bước film-check của workflow Làm video.
---

# Soát video đã dựng

Bạn chưa thấy video này. Mở lần lượt **mọi tờ** `soi-01.jpg`, `soi-02.jpg`…, đọc từ trái sang phải như đang xem phim; số ở góc là giây trong video. Sau đó mới đọc `brief.md`, `video.json` và `working-space/rules/channel-rules.md`.

Xong thì sửa thẳng vào `video.json` (cách ghi các trường và luật dựng: skill `video-write`). Theo thứ tự quan trọng:

1. **Điều máy báo** ở cuối lời giao việc phải hết:
   - `HÌNH NHẢY`: đổi chỗ bắt đầu, hoặc bỏ đoạn đó.
   - `CÓ TIẾNG NÓI`: lấy `tieng` từ khoảng yên trong `yen.txt`; không có khoảng nào thì `"tieng": false`. Không ghi `co_loi`.
   - `TRÙNG`: đổi nhạc, đổi khúc.
   - `TỐI`: kéo `sang`, thêm `khu_nhieu`, rút ngắn, hoặc thay bằng cảnh ngày.
   - `TIẾNG LẶP`: giữ tiếng ở một cảnh, các cảnh kia `"tieng": false`.
2. **Riêng tư và luật cấm**, xem từng khung: mặt người nhìn ra được là ai, số điện thoại, biển số, số nhà, giấy tờ, thuốc lá. Mỗi video tối đa một cảnh lộ mặt, và không ở đầu. Nghi ngờ thì đổi khúc.
   **Tinh thần** (mục 1.6 luật kênh): nhìn cả tờ khung một lượt, có sáng, có sức sống không? Thấy u ám, rợn, buồn thì sửa cảnh, nhạc hoặc câu chữ.
3. **Hai giây đầu:** đang lướt thì bạn có dừng không? Không thì đổi cảnh, đừng thêm chữ để chữa.
4. **Chữ** (mục 5.6 luật kênh): mặc định là không có. Với từng câu, hỏi: nó đang hỏi, làm rõ, hay giới thiệu điều gì? Đọc to lên có giống người nói với bạn thân không, có buồn cười thật không? Trượt một câu hỏi thì xoá câu đó; không thay bằng câu khác cho đủ. Video không có chữ là bình thường, đừng thêm. Câu còn giữ: đọc kịp không, có bị nền rối nuốt mất, có đè lên thứ đáng xem, có nằm quá thấp? Câu nào thừa, sến, hoặc nói điều hình và brief không cho biết thì xoá.
5. **Nhịp:** đoạn nào lê thê, đoạn nào không kịp thấy gì? Hai cảnh liền nhau có quá giống nhau?
6. **Kết:** cảnh cuối có thứ rời đi hoặc khép lại, nếu có câu mở thì có trả lời không, nếu có tên nơi thì có đứng đủ lâu không?
7. **Khung:** cảnh nào cắt mất thứ là lý do của nó? Cảnh nào bệt, vỡ khối rõ thì rút còn khoảng 1 giây, bỏ quay chậm, hoặc đổi `khung` sang `vien` (`working-space/docs/05-tu-lieu-chat-luong-kem.md`). Cảnh `vien`: chữ có đè lên hình không, `tam` có giữ đúng thứ cần xem không? Hình còn nằm ngang thì thiếu `xoay`. Cảnh ngả xanh lạc màu so với cảnh bên cạnh thì thêm `am_hon`.
8. **Bộ đăng bài:** mở `bia-1.jpg`, `bia-2.jpg`, `bia-3.jpg` (cùng chỗ với `soi-01.jpg`). Hình có nét, chữ (nếu có) có đọc được khi thu nhỏ, có đè lên vật chính, có lộ mặt hay số điện thoại? Ba bìa có khác nhau thật? Video có trả lời được câu trên bìa? Chú thích có đúng giọng, có nói điều không có thật?

Sửa vài chỗ quan trọng, đừng viết lại cả video. Không có gì đáng sửa thì để nguyên file. Bạn không xem được chuyển động và không nghe được tiếng, nên đừng đoán về hai thứ đó. Không viết file nào khác.
