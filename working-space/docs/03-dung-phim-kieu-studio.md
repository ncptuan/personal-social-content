# Dựng phim kiểu studio

Ngày: 31/12/2026. Chủ kênh xem V01 và chốt: **thích bản toàn clip thật hơn bản có Kling.** Từ nay clip thật là chính, công sức dồn vào khâu dựng. File này thay phần Kling và phần luật dựng trong [02](02-quy-trinh-video.md) khi hai bên khác nhau.

## 1. Kling chỉ để vá

> Tạm dừng từ 02/01/2027: chưa dùng AI tạo video, cả trả phí lẫn miễn phí. Chỗ đứt mạch thì vá bằng clip thật, Live Photo hoặc ảnh tĩnh. Lý do và những thứ đã thử: [07](07-anh-thanh-clip-mien-phi.md).

Dùng Kling khi đủ cả ba điều:

1. Mạch phim đứt: thiếu một cảnh nối giữa hai cảnh thật.
2. Không có clip thật nào thay được, và đổi thứ tự hay cắt nhạc cũng không giấu được chỗ đứt.
3. Có ảnh thật phong cảnh, không người, để làm khung đầu (và khung cuối nếu cần).

Cảnh vá dài khoảng 1–2 giây, nằm giữa hai cảnh thật, và bật nhãn AI khi đăng. Không có chỗ đứt thì không dùng.

## 2. Học được gì, áp dụng thế nào

| Cách làm | Nguồn | Trong máy dựng |
|---|---|---|
| Bắt đầu chậm, tăng dần, rồi dịu lại | No Film School | Mở 4 giây → nhạc bung → lắng ở đoạn chim → bung lại → kết |
| Không nối cảnh đứng yên với cảnh đang chạy | No Film School | Phần lớn cảnh đều có chuyển động; cảnh chậm thêm `day` (tiến nhẹ) |
| Giữ điểm nhìn cùng một vùng qua các lần cắt | No Film School | Chỉnh `khung` để lối đi nằm gần cùng chỗ |
| Đổi tốc độ khớp nhạc, quay từ 60 khung/giây | Nikon | `toc_do`; clip của bạn đã là 60 khung/giây |
| Cắt lúc hình đang nhoè, kèm tiếng vút | Nikon | Cuối cảnh tăng tốc, `am: vut` |
| Phóng nhanh vào hình, không quá 110–120% | Nikon | `giat` 0,05–0,09 |
| Tiếng vào trước hoặc ra sau hình (J-cut, L-cut) | Nikon, Adobe | Tự làm khi có nhạc: vào sớm 0,25 giây, ra muộn 0,35 giây |
| Đưa điều hấp dẫn vào 3 giây đầu | TikTok (viết cho quảng cáo) | Câu hỏi hiện ngay giây đầu |

Nguồn: [No Film School](https://nofilmschool.com/editing-techniques-better-travel-videos), [Nikon](https://www.nikon.co.uk/en_GB/learn-and-explore/magazine/tips-and-tricks/cut-to-the-chase-10-tricks-to-add-pace-and-energy-to-your-edits), [Adobe](https://www.adobe.com/africa/creativecloud/video/discover/j-cut-and-l-cut.html), [TikTok](https://ads.tiktok.com/help/article/creative-best-practices). Đây là bài hướng dẫn nghề. Phần mổ xẻ phim thật của 7 kênh, và những luật rút ra từ đó: [04](04-chung-cat-7-kenh.md). Hai file nói khác nhau thì theo 04.

## 3. Các trường mới trong `video.json`

| Trường | Nghĩa |
|---|---|
| `mau` (cả video) | `"phim"`: màu "Nắng gắt", tự cân sáng giữa các cảnh, dịu mép trên của trời. `"sau"`: chỗ tối sâu hơn, lá bớt vàng |
| `nhac` (cả video) | `file` trong `$TRIP_WORK/nhac/`, `tu` giây bắt đầu, `phach` số giây mỗi phách, `to` dB |
| `nhac.doan` | `[[11.638, 28], [67.782, 32]]`: ghép nhiều khúc của cùng một bài, mỗi khúc là giây bắt đầu và số phách |
| `nhac.tat`, `ket` (cả video) | Nhạc nhỏ dần trong mấy giây cuối. `{"hinh": 1.6, "tieng": 2.0}`: hình kèm chữ, rồi toàn bộ tiếng, tắt dần trong mấy giây cuối |
| `ngay`, `kieu_mo`, `kieu_ket` (cả video) | Để máy báo khi lặp lại video trước |
| `phach` | Độ dài cảnh tính bằng phách, thay cho `dai`; nhận số lẻ |
| `mo` | Số giây chồng mờ từ cảnh trước sang cảnh này |
| `tua` | Chữ yên, hiện và tan dần: `t`, `het`, `tren`, `chu`, `nho`, `y`, `co`; `phong: "chan"` là chữ có chân, `nen` là dải tối mờ sau chữ. Ghi ở cấp video thì chữ nằm yên qua nhiều cảnh |
| `muot` | Chống rung, tính bằng giây. Hợp cảnh xa và cảnh zoom, không hợp khi có vật ở sát ống kính |
| `toc_do` | `[[0, 1.5], [0.55, 1.5], [1, 5]]`: vị trí trong cảnh và tốc độ; từ khoảng 3 lần trở lên tự có nhoè chuyển động |
| `giat`, `day` | Giật vào đúng phách, tiến chậm |
| `sang`, `diu_troi` | Độ sáng mong muốn của cảnh, mức làm dịu trời |
| `am` | Hiệu ứng tự tạo: `vut` (đỉnh rơi đúng `t`), `dap` (cú trầm) |
| `tieng_to`, `nhac_to`, `nhac_duc` | To nhỏ của tiếng thật và nhạc, làm nhạc đục đi ở đoạn lắng |
| `anh` (không kèm `kling`) | Ảnh tĩnh thật, tiến tới rất chậm, cùng màu với clip. `tien` chỉnh mức tiến |
| `toi_dau` (cả video) | Mấy giây đầu tối đen, chỉ có tiếng và chữ |
| `vien`, `xoay`, `am_hon` | Clip ngang nằm trong khung, xoay clip, kéo về ấm: xem [05](05-tu-lieu-chat-luong-kem.md#4-các-trường-trong-videojson) |
| `sau_cay` | Chữ lớn nằm sau hàng cây, chỉ hợp khi trời sáng, cây tối |

**Máy tự báo lỗi.** Có dòng nào dưới đây thì sửa trước khi giao:

| Dòng báo | Nghĩa là | Làm gì |
|---|---|---|
| `HÌNH NHẢY ở giây…` | Hình giật ở chỗ không cắt, thường do điện thoại đổi ống kính khi đang quay | Đổi chỗ bắt đầu, hoặc bỏ đoạn đó |
| `TRÙNG: …` | Nhạc, đoạn clip, kiểu mở hoặc kiểu kết đã dùng ở video khác | Đổi thứ khác |
| `CÓ TIẾNG NÓI ở cảnh…` | Nghe được người nói trong tiếng nền | Đổi `tieng`; cố ý giữ thì ghi `co_loi: true` |

**Hai lệnh cho nhanh:** thêm `--tieng` để chỉ trộn lại tiếng (khoảng 5 giây); `make_video.py an-giang v0109 --yen` liệt kê những khoảng không ai nói trong một clip.

## 4. Nhạc

- **Bản xem và bản đăng kèm nhạc sẵn:** Mixkit. [Giấy phép](https://mixkit.co/license/) cho dùng trên mạng xã hội, không cho đăng lại như bản nhạc riêng. Không đưa file nhạc vào git.
- **Muốn dùng nhạc trend:** gắn trong TikTok lúc đăng. Phải chọn bài trước khi dựng, vì hình được cắt theo phách của từng bài.
- V01b, V01c, V01d dùng "Deep Urban" (Mixkit 623): bung ở giây 15,51, mỗi phách 0,484 giây. **Bài này đã dùng, video sau chọn bài khác.**

## 5. V01 qua các bản

| Bản | Khác gì | Tình trạng |
|---|---|---|
| V01 | 22 giây, có và không có Kling | Chủ kênh thích bản không có Kling |
| V01b | 19,4 giây, cắt theo nhạc | 8/10, kết quá chóng vánh. **Không đăng:** lộ số điện thoại trên mũi thuyền ở giây 8,7, hình nhảy ở giây 11,5 |
| V01c | 29 giây, kết êm, chữ dày, màu "Nắng gắt" | **Chủ kênh chọn 31/12/2026.** Kiểu chữ và màu chung của kênh |
| V01d | Như V01c, chữ nhỏ có chân, màu sâu hơn | Không chọn |

So sánh chi tiết: [04, mục 12](04-chung-cat-7-kenh.md#12-áp-vào-v01).
