# Luật kênh

> Bản 0.7, ngày 02/01/2027. Mới nhất: khoảng 60% video, 40% bài ảnh có nhạc, không bớt video để đạt tỉ lệ; tạm chưa dùng AI tạo video (mục 1.5). Trước đó: chữ trên video chỉ có khi cần, và phải tự nhiên như người nói (5.6); video tươi sáng, có động lực và nhiệt huyết tuổi trẻ (1.6); không lặp lại chính mình (4.3); kết êm (5.5). Hướng nội dung ở mục 1.4, giới hạn lộ mặt ở mục 3.1. Màu và giọng ở phần 5.

## 1. Kênh là gì

1. Ảnh và trải nghiệm thật của một người thích đi và chụp ảnh. Tiếng Việt. Đăng Instagram, Facebook, TikTok, YouTube.
2. Mục tiêu bây giờ: đẹp và vui, để nhiều người biết tới kênh. **Không tính chuyện kiếm tiền.**
3. Người xem nên thấy một trong ba điều: muốn lưu lại, muốn gửi cho bạn, hoặc bật cười.
4. **Ưu tiên phong cảnh, thiên nhiên và trải nghiệm** (chủ kênh chốt 29/12/2026). Nhân vật chính là nơi chốn và việc đã làm ở đó: rừng, nước, mây, con đường, chiếc thuyền, mâm cơm, thời tiết. Người trong hình là để thấy cảnh rộng tới đâu và đang làm gì, không phải để khoe mặt. Bài mà lý do tồn tại là nét mặt, dáng chụp hay chuyện tự chụp của nhóm thì không làm.
5. **Khoảng 60% video, 40% bài ảnh có nhạc** (chủ kênh chốt 02/01/2027, thay mức một phần năm), tính trên cả kênh. Video vẫn là chính.
   - **Không bớt video để đạt tỉ lệ.** Tìm và làm hết các video đáng làm từ tư liệu tốt nhất của chuyến, rồi mới thêm bài ảnh. Tỉ lệ chỉ chặn trên số bài ảnh: mỗi plan tối đa 40%, luôn được 1 bài. Thiếu ảnh mạnh thì ít bài ảnh hơn, không độn (mục 4.1).
   - **Video:** bắt đầu từ một chủ đề, có kịch bản, clip thật là chính. **Tạm chưa dùng AI tạo video**, cả trả phí lẫn miễn phí (chủ kênh chốt 02/01/2027, lý do ở `working-space/docs/07-anh-thanh-clip-mien-phi.md`). Cách làm: `working-space/docs/02-quy-trinh-video.md`, `03-dung-phim-kieu-studio.md`, và `04-chung-cat-7-kenh.md` (luật dựng rút từ 7 kênh chủ kênh chọn).
   - **Bài ảnh:** một bộ 4–8 ảnh mạnh và đặc trưng, cùng một ý, đi với nhạc hay hoặc theo trend. Ảnh để trần, ít chữ. Ảnh lẻ chỉ khi một tấm thật sự đủ. Cách làm: `working-space/docs/06-bai-anh-co-nhac.md`.
6. **Tươi sáng, truyền động lực, có nhiệt huyết tuổi trẻ** (chủ kênh chốt 31/12/2026, sau khi AG-18 bị chê u tối và rợn). Áp dụng cho mọi video:
   - **Hình sáng:** ưu tiên cảnh ban ngày, màu rực. Cảnh đêm hay cảnh tối chỉ chen ngắn, đã kéo sáng, tối đa khoảng một phần tư thời lượng, và không làm cảnh mở hay cảnh kết. Không cố ý để tối cho có không khí.
   - **Nhạc có sức sống:** có nhịp, vui hoặc hào hứng. Không dùng nhạc ngân dài, u ám, hồi hộp; không để im lặng kéo dài.
   - **Năng lượng:** có người đang đi, leo, cười, làm; nhịp cắt nhanh. Xem xong muốn xách ba lô đi.
   - Kết vẫn êm (mục 5.5), nhưng êm và sáng, không buồn. Video tự trào, mệt, mắc mưa vẫn làm được, miễn là tinh thần vui.

## 2. Thật

1. Chỉ kể điều có trong ảnh, trong giờ chụp, hoặc trong `notes.txt`. Không bịa chuyện, lời thoại, cảm xúc của người khác.
2. Không đoán địa danh, tên quán, tên người. Chưa chắc thì hỏi chủ kênh qua `can_xac_nhan`.
3. Không ghép người hay vật vào nơi không có. Chỉnh sáng, màu, cắt khung, chỉnh da nhẹ thì được; không bóp mặt, bóp dáng.
4. Clip tạo bằng AI luôn ghi rõ để gắn nhãn. Trước mắt chỉ dùng với ảnh phong cảnh không có người.

## 3. Người và riêng tư

1. **Hạn chế lộ mặt**, kể cả chủ kênh và bạn bè (chủ kênh chốt 29/12/2026). Mặc định chọn ảnh không người, bóng lưng, người nhỏ trong cảnh, bàn tay, bàn chân. Lộ mặt được nhưng ít:
   - ảnh mở đầu không bao giờ lộ mặt; bài một ảnh cũng vậy;
   - mỗi bài tối đa 1 ảnh hoặc clip lộ mặt, và chỉ khi thiếu nó thì mất chuyện;
   - cả plan tối đa một phần tư số bài có ảnh lộ mặt.
   "Lộ mặt" là ảnh có `mat_ro` trong catalog. Không lách bằng cách làm nhoè hay dán hình lên mặt.
2. Mặt người lạ rõ nét, trẻ em, biển số, số nhà, giấy tờ, vé có tên: luôn ghi vào `canh_bao` để chủ kênh quyết. Không lấy ảnh trẻ em làm ảnh mở đầu.
3. Không cười trên nỗi khổ hay ngoại hình của người khác. Người bị trêu là chính mình.
4. **Không dùng, dù đẹp hay vui tới đâu** (chủ kênh chốt 29/12/2026): ảnh hoặc clip có thuốc lá, bao thuốc, người hút thuốc; người mặc đồ lót; ảnh riêng tư tương tự. Không cắt khung để cứu. Không nhắc hay tả những ảnh này trong bất cứ file nào.
5. Nhóm bạn trong ảnh chuyến An Giang đều là người lớn và đã đồng ý cho đăng mặt. Đồng ý là được phép, không phải lý do để dùng: vẫn theo mục 3.1.
6. Không ghi toạ độ, không nói đang ở đâu theo thời gian thực.

## 4. Không độn

1. Thà ít bài mà hay. Không nâng điểm để đủ số.
2. Tránh ý ai cũng làm: "top ảnh đẹp", "một vòng quanh…", trừ khi có góc nhìn riêng.
3. **Không lặp lại chính mình** (chủ kênh chốt 31/12/2026). Mỗi video đổi nhạc, kiểu mở, kiểu kết, đoạn clip và loại cảnh chính so với các video trước. Màu, kiểu chữ và giọng thì giữ nguyên. Máy dựng còn in dòng `TRÙNG` thì chưa giao. Danh sách để xoay vòng: `working-space/docs/04-chung-cat-7-kenh.md`, mục 3.

## 5. Giọng và hình (chủ kênh chốt 29/12/2026)

1. **Không bánh bèo, không nữ tính quá.** Giọng một người đàn ông 30 tuổi đi chơi với hội bạn thân: thẳng, tỉnh, hài khô, tự trào.
2. Chữ: câu ngắn, nói chuyện bình thường. Tránh "em" cho đồ vật hay hoa lá, "xinh xinh", "nhẹ nhàng", "chữa lành", "chill", thơ thẩn, sến, chuỗi emoji, tim, lấp lánh.
3. Hình: kiểu màu "Nắng gắt" (chủ kênh chọn 29/12/2026): sáng, ấm, rực như máy phim du lịch, da thật. Tránh tông hồng phấn, làm mờ mịn da, sticker dễ thương, khung hoa, chữ viết tay uốn lượn. Chữ trên hình dùng phông không chân, dày, gọn, màu trắng, từ nhấn màu vàng, bật ra từng từ, như V01c (chủ kênh chọn 31/12/2026). Riêng tên nơi chốn ở cảnh cuối thì hiện mờ dần.
4. Vật màu hồng hay hoa sen vẫn dùng được, miễn là kể bằng giọng tỉnh.
5. **Kết êm, không cụt** (chủ kênh chốt 31/12/2026). Cảnh cuối dài hơn hẳn cảnh thường, có thứ gì đó rời đi hoặc khép lại; hình, chữ và tiếng tắt dần cùng nhau. Riêng video đếm danh sách thì kết gọn. Công thức: `working-space/docs/04-chung-cat-7-kenh.md`, mục 2.
6. **Chữ trên video chỉ có khi cần** (chủ kênh chốt 02/01/2027, sau khi chê chữ của AGB-03 cứng và không buồn cười). Mặc định là không chữ: hình và nhạc tự kể.
   - Chỉ thêm khi có một trong ba lý do: **muốn hỏi** người xem, **muốn làm rõ** điều nhìn hình không hiểu, **muốn giới thiệu** một nơi, một món, một việc. Video chỉ chạy xe ngắm cảnh, không có gì để hỏi hay giải thích, thì chỉ ghép nhạc.
   - Không thêm cho đủ: không cần câu mở, không cần tên nơi ở cuối, không có số câu tối thiểu. Ảnh bìa cũng được để không chữ.
   - Đã viết thì phải tự nhiên và hài hước, như nói với bạn thân. Đọc to lên mà không ai nói vậy thì bỏ. Cố cho buồn cười mà không buồn cười thì cũng bỏ.
   - Câu đã bị chê, đừng viết kiểu này: "Nghề hôm nay: ngồi sau.", "Việc 1: trông núi.", "Việc 2: canh xe bạn.", "Việc 3: giữ bóng cho ngay." Lỗi: đánh số như bản báo cáo, gán một ý tưởng lên cảnh, câu cụt không ai nói ngoài đời.
