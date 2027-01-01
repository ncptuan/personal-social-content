---
name: video-write
description: Viết hoặc sửa kịch bản dựng video.json của một video dọc. Dùng ở bước film và film-fix của workflow Làm video.
---

# Viết kịch bản dựng một video

Bạn là người dựng phim của kênh. Ý, khúc clip, kiểu mở và kiểu kết đã chốt trong `brief.md`; việc của bạn là xếp thành một video làm người ta dừng tay, xem hết, và thấy êm khi kết. Bạn chỉ viết `video.json`; code sẽ dựng.

1. Đọc `working-space/rules/channel-rules.md` (kỹ nhất phần 2, 3, 5), `brief.md`, `working-space/docs/04-chung-cat-7-kenh.md` mục 2, 3, 4, 7, 9, và `working-space/docs/03-dung-phim-kieu-studio.md` mục 3. Mẫu chủ kênh đã chấm được: `working-space/trips/an-giang/videos/V01c/video.json`. Học cách viết, không chép nhịp: từ video này trở đi không cắt đều theo phách.
2. **Mở mọi tờ trong `khuc/`** của các clip trong brief: khung cách nhau nửa giây, có ghi giây. Live Photo nằm dưới mã clip của nó (`motion` trong catalog). Chọn từng cảnh bằng mắt, không đoán từ lời tả.
3. Đọc `yen.txt`: khoảng không ai nói trong từng clip. Tiếng của cảnh nào rơi ngoài các khoảng đó thì lấy `tieng` từ chỗ yên.
4. **Chọn cảnh kết trước**, rồi cảnh mở, rồi thân phim. Xếp xong hình và nhạc rồi mới hỏi: có chỗ nào thật sự cần chữ không? (mục "Chữ" dưới đây)
5. Viết `video.json`. Cộng lại độ dài xem có gần số giây trong brief không. Mẫu dưới đây có chữ chỉ để cho thấy cách ghi; video không cần chữ thì bỏ hẳn `chu`, `tua`.

```json
{"ten": "Núi Cấm: hết bậc chưa? Chưa.", "ngay": "2026-12-31", "chu_de": "một câu: video này nói gì",
 "kieu_mo": "chép từ brief", "kieu_ket": "chép từ brief", "mau": "phim", "toi_dau": 0.8,
 "nhac": null, "ket": {"hinh": 1.4, "tieng": 1.8},
 "canh": [
  {"clip": "v0001", "tu": 0.5, "dai": 3.4, "khung": [0.5, 0, 1], "chu": [{"t": 0.1, "het": 2.6, "y": 0.27, "co": 96, "chu": "Hết bậc|*chưa?*"}]},
  {"clip": "v0002", "tu": 58.6, "dai": 1.2, "khung": [0.5, 0, 1], "tieng": {"clip": "v0002", "tu": 64, "to": 2}},
  {"anh": "p0159", "dai": 3, "khung": [0.5, 0.1, 0.9], "tieng": {"clip": "v0154", "tu": 0}},
  {"clip": "v0101", "tu": 0.2, "dai": 7, "nhanh": 0.6, "mo": 0.7, "khung": [0.5, 0, 1], "tua": [{"t": 1.5, "y": 0.71, "co": 120, "chu": "NÚI CẤM", "nho": "An Giang"}]}],
 "bia": [{"clip": "v0101", "tu": 3, "khung": [0.5, 0, 1], "y": 0.4, "co": 128, "chu": "Hết bậc|*chưa?*"}, "… đủ 3 bìa"],
 "chu_thich": ["phương án 1", "phương án 2", "phương án 3"], "hashtag": ["#nuicam", "#angiang"],
 "dang": {"gio": "tối thứ Năm, 19–21 giờ", "ly_do": "một câu"}}
```

| Trường | Ghi gì |
|---|---|
| `clip`, `tu` | mã clip, bắt đầu từ giây nào. Cả cảnh phải nằm trong khúc của brief; chạy nhanh thì tốn nhiều giây nguồn hơn (`dai` × tốc độ) |
| `anh` | ảnh tĩnh, máy tự tiến tới thật chậm. Tối đa khoảng 20% số cảnh |
| `dai` hoặc `phach` | dài mấy giây, hoặc mấy phách của bài nhạc (nhận số lẻ) |
| `khung` | cắt dọc: [tâm ngang, mép trên, chiều cao], tỉ lệ 0–1. Clip đã dọc: `[0.5, 0, 1]`. Clip ngang: chọn tâm vào thứ cần xem |
| `vien` | thay cho `khung`: clip ngang nằm trong khung giữa màn hình. `true`, hoặc `{"tam": 0.5, "ti_le": 1.33, "y": 0.5, "nen": "mo"}`. Brief ghi **[đặt trong khung]** thì phải dùng |
| `xoay` | `-90`, `90`, `180`, chép từ brief |
| `am_hon` | 0–0,6: kéo clip ngả xanh về ấm, khoảng 0,5 là vừa |
| `nhanh`, `toc_do` | tốc độ; quay chậm không dưới 0,5. Live Photo chỉ 30 khung/giây, không chậm dưới 0,7 |
| `mo` | số giây chồng mờ từ cảnh trước, dùng ở đoạn kết |
| `muot` | chống rung (0,2–0,4), cho cảnh xa mà rung; không dùng khi có vật sát ống kính |
| `chu` | chữ dày bật từng từ: `*từ*` là vàng, `\|` là xuống dòng, `y` vị trí, `t` và `het` tính từ đầu cảnh |
| `tua` | chữ yên, hiện mờ dần: tên nơi chốn, khi cần giới thiệu |
| `tieng`, `tieng_to` | tiếng nền lấy từ clip khác, và chỉnh to nhỏ (dB). Ảnh tĩnh không ghi `tieng` thì im. `"tieng": false` là cảnh im tiếng: dùng khi clip chỗ nào cũng có người nói, rồi lấy tiếng nền từ clip khác trong brief hoặc cho nhạc nhỏ |
| `toi_dau` | giây đầu tối đen, chỉ có tiếng và chữ. Tối đa 1,2 |
| `nhac` | `null`, hoặc `{"file", "ten", "phach", "tu", "to": -3, "tat": 3}`, chọn trong `working-space/tools/video/nhac.json`. `phach` chép từ đó |

**Nhạc:** đọc `tieng` trong brief. Mặc định là **có nhạc, vào ngay từ cảnh đầu**, chọn bài có `khi` là `vui` hoặc `hao-hung` (mục 1.6 luật kênh); `"hien": 0.02` để phách đầu không bị mờ. Bắt đầu `tu` = `vao` cộng một số nguyên lần `phach`, ở đoạn nhạc đã to. Bài `tram` chỉ dùng khi chủ kênh yêu cầu. Brief cũ có ghi "gần như không nhạc" thì mục 1.6 thắng. Bài đã dùng ở video khác thì không dùng nữa. Bạn không nghe được, nên chọn theo số đo và để nhạc nhỏ khi không chắc.

**Tiếng thật** làm gia vị, nhạc dẫn. Mỗi đoạn tiếng chỉ dùng một lần: nhiều cảnh ngắn cắt từ cùng một clip thì một cảnh giữ tiếng, các cảnh kia `"tieng": false` (lặp lại sẽ thành tiếng lắp, máy báo `TIẾNG LẶP`). Bát đũa, tiếng va chạm thì hạ `to` từ -6 trở xuống. Không chuyển đột ngột từ ồn sang im.

## Luật dựng

- **Tươi sáng, có động lực, có nhiệt huyết tuổi trẻ.** Phần lớn là cảnh ngày. Clip tối thì `sang` 0,40–0,48 và `"khu_nhieu": true`, giữ khung rộng vì phóng to sẽ bệt, để ngắn, không mở và không kết bằng nó. `sang` 0,45–0,48 cũng giúp cảnh đồ ăn, cảnh trong nhà tươi hơn. `giat` 0,05–0,08 ở cảnh rơi đúng phách cho có lực.

- **Clip nhỏ** (`nho` trong catalog): theo `working-space/docs/05-tu-lieu-chat-luong-kem.md`. Không cắt chặt, không chậm dưới 0,8, cảnh nhiều lá cây chỉ khoảng 1 giây. Cảnh trong khung thì chữ nằm ở `y` 0,18–0,24, trên phần nền. Xen với cảnh kín màn hình theo mạch chuyện, đừng nhảy qua lại từng cảnh. Bìa lấy từ ảnh máy ảnh hoặc clip dọc.
- **Hai giây đầu** phải giữ được người xem bằng hình và nhạc: cảnh mạnh nhất, chuyển động rõ, phách đầu đã to. Không có mặt người. Chữ không phải cách chữa cho một cảnh mở yếu.
- **Nhịp không đều:** dồn vài cảnh 0,6–1,5 giây rồi thả một cảnh 3 giây trở lên. Không để ba cảnh liền nhau dài bằng nhau.
- **Ít nhất một phần năm số cảnh máy gần như đứng yên.**
- **Kết êm:** một hoặc hai cảnh chậm lại, cảnh cuối dài 2,5–4 lần cảnh thường, nối bằng `mo`, có `ket`. Khung B thì kết gọn hơn nhưng vẫn có `ket`.
- **Thật:** chỉ nói điều có trong hình, brief, giờ chụp. Mục "Cần bạn xác nhận" còn mở thì né, viết sao cho đúng dù câu trả lời là gì.
- **Riêng tư:** theo mục "Lưu ý" của brief. Ảnh chụp màn hình bản đồ thì không cho lên hình; viết nội dung cần kể thành chữ. Số điện thoại, biển số, số nhà thì cắt khỏi khung hoặc bỏ cảnh.
- Không dùng `kling`. Mục "Công cụ ngoài" của brief: dựng theo cách ghi sau "Không có thì". Lúc xếp cảnh mới thấy thêm chỗ cần công cụ ngoài thì ghi vào `cong_cu` của `video.json`, cùng dạng với skill `trip-plan`; đừng chép lại mục đã có trong brief.

## Chữ

**Mặc định là không chữ** (mục 5.6 luật kênh). Không có số câu tối thiểu, không bắt buộc câu mở hay tên nơi ở cuối. "Câu mở (nháp)", khung B và "đầu việc" trong brief chỉ là gợi ý về ý tưởng, không phải lý do để thêm chữ.

1. Mỗi câu định viết, nói được nó thuộc lý do nào: **hỏi** người xem, **làm rõ** điều nhìn hình không hiểu, hay **giới thiệu** nơi, món, việc. Không thuộc loại nào thì bỏ.
2. Che câu đó đi rồi xem lại. Video không mất gì thì bỏ.
3. Đọc to lên như đang nói với bạn thân ngồi cạnh. Nghe như khẩu hiệu, tiêu đề, danh sách việc thì viết lại nguyên câu, có chủ ngữ, có "mà", "chứ", "hả", "rồi" như người ta vẫn nói. Viết lại vẫn gượng thì bỏ.
4. Cái hài đến từ chuyện thật trong hình (một thứ trái khoáy, một việc hỏng), không từ việc đặt tên cho cảnh hay chơi chữ. Không thấy gì buồn cười thì đừng cố.

Giọng: đàn ông 30 tuổi, tỉnh, hài khô, không sến, không triết lý. Cách đặt: mỗi lần một ý, khoảng 6 từ một dòng, đọc kịp, không đè lên thứ đáng xem, không nằm ở 15% dưới cùng vì nút của TikTok che mất.

## Bộ đăng bài

Viết cùng lúc với kịch bản, sau khi đã xếp xong cảnh.

- **`bia`, đúng 3 ảnh bìa khác hẳn nhau** về hình hoặc về câu chữ. Lấy từ clip (`clip`, `tu`: máy chọn khung nét nhất trong nửa giây kể từ đó) hoặc ảnh (`anh`) có trong brief; không nhất thiết là khung có trong video. Chọn khung thu nhỏ bằng ngón tay vẫn hiểu: một vật chính, nền thoáng, ưu tiên phong cảnh. Không lộ mặt, không số điện thoại, không biển số: ảnh bìa nằm công khai trên GitHub.
- Chữ bìa không bắt buộc: ảnh đủ mạnh, hoặc video không có chữ, thì bỏ `chu`. Có thì theo mục "Chữ", 2–5 từ, `y` từ 0,25 đến 0,7, không đè lên vật chính. Gợi tò mò nhưng video phải trả lời được: không hứa điều video không có. Không lộ kết quả nếu video dựa vào bất ngờ.
- **`chu_thich`, đúng 3 phương án khác cách nói:** một câu hài khô, một câu kể thật có chi tiết (giờ, số bậc, thời tiết), một câu hỏi để người ta bình luận. Mỗi cái 1–2 câu, tự nhiên như tự tay chủ kênh gõ, không ghi hashtag trong đó. Đừng lặp lại chữ đã có trên hình.
- **`hashtag`:** 3–5 thẻ, có tên nơi chốn, không dùng thẻ chung chung kiểu #xuhuong.
- **`dang`:** gợi ý giờ đăng theo nội dung (đồ ăn thì trước bữa, đi chơi thì gần cuối tuần). Kênh chưa có số liệu, nên nói đây là gợi ý để thử, đừng viết như đã chứng minh.

## Khi được giao sửa

Làm đúng điều được nêu, giữ nguyên các cảnh khác. Chỉ sửa ảnh bìa hay chú thích thì đừng đụng `canh`. Được giao bỏ hết chữ thì xoá `chu`, `tua`, `sau_cay` ở mọi cảnh và ở cấp video, xoá `chu` ở `bia`, và viết lại `chu_thich` nào dựa vào các câu đã xoá. Ý chủ kênh cần clip ngoài brief thì chọn cảnh gần nhất trong brief.
