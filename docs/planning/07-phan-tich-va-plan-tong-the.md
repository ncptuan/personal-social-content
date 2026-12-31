# Phân tích chuyến đi và plan tổng thể

> **Cập nhật 31/12/2026:** plan giờ chỉ gồm video. Số bài tuỳ lượng clip (thường 5–12), không còn đích 25; cách chia carousel, bộ ảnh, một ảnh bên dưới đã cũ. Luật hiện hành: skill `trip-plan`.

Ngày: 29/12/2026. Thiết kế công đoạn quan trọng nhất: từ ~1000 ảnh ra một plan tổng, rồi từng nội dung được thực hiện riêng. Bổ sung cho [05](05-plan-thuc-hien.md) và [06](06-phan-tich-trend-ai-video.md); chỗ nào khác thì theo file này.

## 1. Khung tổng

Giống các dự án cũ: một bảng planning, mỗi dòng một nội dung có mã cố định, workflow sau lấy từng dòng ra làm.

```
Nút 1: "Phân tích chuyến đi"  (một lần mỗi chuyến)
   1000 ảnh ─► catalog ─► bản đồ chuyến đi ─► ý tưởng thô ─► chấm, gộp ─► PLAN TỔNG + brief từng bài
                                                                              │
                                                             bạn xem plan, gạch bài không thích
                                                                              │
Nút 2: "Làm nội dung"  (nhiều lần, mỗi lần 1–3 bài)                            ▼
   lấy dòng ⬜ đầu tiên ─► tra trend ─► chỉnh ảnh ─► dàn trang ─► chú thích ─► soát ─► xem trước
                                                                              │
                                                                  bạn duyệt rồi tự đăng
```

| Dự án cũ | Dự án này |
|---|---|
| `phrase_01_planning.md` | `trips/{chuyến}/plan.md` |
| TP-01, TP-02… | DL-01, DL-02… (DL = Đà Lạt) |
| `outline.md` của tập | `brief.md` của nội dung |
| `1. Nội dung`, `2. Video` | `1. Phân tích chuyến đi`, `2. Làm nội dung` |
| `select_episode.py`, `set_status.py` | Dùng lại gần như nguyên |

## 2. Nút 1 làm gì, từng lượt

Mỗi lượt là một phiên Claude riêng, ghi ra file, có code kiểm. Hỏng ở đâu chạy tiếp từ đó.

| Lượt | Làm | Ra file | Code kiểm |
|---|---|---|---|
| A. Đo | Code: độ nét, sáng, giờ chụp, nhóm ảnh giống nhau | `photos.json` | Đủ số ảnh |
| B. Nhìn | Nhìn mọi ảnh qua bảng 25 ảnh; xem kỹ ~150 ảnh đáng chú ý | `catalog.json` | Không ảnh nào thiếu dòng |
| C. Bản đồ | Chia chuyến đi thành khoảnh khắc theo giờ và nơi; ghép với `notes.txt` | `map.md` | Mọi ảnh thuộc một khoảnh khắc |
| D. Tìm ý | Mỗi góc nhìn một lượt, nghĩ rộng, chưa loại. Nhắm 50–80 ý thô | `ideas-raw.json` | Ý nào cũng chỉ ra ảnh có thật |
| E. Chấm, gộp | Gộp ý trùng, chấm điểm, bỏ ý yếu kèm lý do | `ideas.json` | Đủ điểm, đủ lý do |
| F. Chia ảnh | Giao ảnh cho từng bài, gỡ chỗ hai bài giành một ảnh | `plan.md` | Luật dùng ảnh ở mục 4 |
| G. Phản biện | Phiên mới, chỉ đọc catalog và plan: bỏ sót gì, bài nào nhạt, bài nào giống nhau | `review.md` | Mọi góp ý được sửa hoặc trả lời |
| H. Viết brief | Mỗi bài một brief nửa trang | `contents/DL-NN/brief.md` | Đủ mục |

**Tách D khỏi E là điểm mấu chốt.** Vừa nghĩ vừa loại thì ý lạ chết sớm, chỉ còn các bài "top ảnh đẹp".

**Các góc nhìn ở lượt D:** đẹp nhất · buồn cười · con người · món ăn · chi tiết nhỏ · màu sắc và ánh sáng · một ngày theo trình tự · kỳ vọng và thực tế · mẹo cho người đi sau · điều bạn học được · một nơi, nhiều thời điểm.

## 3. Chấm điểm một ý tưởng

Mỗi mục 1–5, tối đa 25:

| Tiêu chí | Hỏi gì |
|---|---|
| Dừng lướt | Ảnh mở đầu có làm người ta dừng tay không? |
| Cảm xúc | Đẹp tới mức muốn lưu, hoặc vui tới mức muốn gửi bạn bè? |
| Riêng | Chỉ chuyến này, người này mới có, hay ai đi cũng đăng được? |
| Đủ ảnh | Có đủ ảnh mạnh để kể trọn không? |
| Khác | Khác các bài còn lại trong plan không? |

Từ 17 điểm trở lên và "Đủ ảnh" từ 3 thì vào plan. Từ 13 đến 16 thì vào mục **dự bị**. Các mốc này là mức tạm đặt, sẽ chỉnh sau chuyến đầu theo bài bạn giữ và bỏ.

**25 là đích, không phải chỉ tiêu.** Chuyến chỉ có 14 ý hay thì plan có 14 bài. Ép đủ 25 sẽ ra bài độn, làm kênh nhạt đi.

## 4. Cân cả plan, không chỉ từng bài

Tỉ lệ gợi ý cho 25 bài:

| Loại | Số bài |
|---|---|
| Carousel kể chuyện | 9 |
| Bộ ảnh theo một ý (màu, chi tiết, món ăn) | 5 |
| Một ảnh, một câu | 4 |
| Video dọc từ ảnh (vài bài có clip AI) | 5 |
| Thử nghiệm lạ | 2 |

**Luật dùng ảnh:** một ảnh chỉ làm ảnh mở đầu cho một bài; dùng tối đa ở 2 bài; ảnh trong `yeu-thich/` phải có mặt trong ít nhất một bài hoặc ghi rõ vì sao không.

**Thứ tự đăng:** ba bài đầu là ba bài mạnh nhất; hai bài liền nhau không cùng loại, không cùng khoảnh khắc.

25 bài với nhịp 3 bài mỗi tuần là **khoảng 8 tuần nội dung từ một chuyến đi**.

## 5. Hai mức chi tiết, và vì sao

Không nên viết chi tiết tới từng câu chữ cho cả 25 bài ngay từ đầu: tới bài thứ 20 thì trend đã đổi, và giọng kênh đã khác sau khi bạn góp ý các bài đầu.

| | Chốt ở nút 1 | Để tới nút 2 |
|---|---|---|
| Vì | Ít thay đổi | Cũ nhanh, hoặc cần góp ý trước đó |
| Gồm | Ý chính, ảnh nào, thứ tự, định dạng, câu mở, cảm xúc muốn để lại | Công thức trend, thông số chỉnh ảnh, chữ trên ảnh, chú thích, nhạc |

## 6. Ví dụ minh hoạ

**Dữ liệu bịa để thấy hình dạng**, không phải phân tích thật.

`plan.md`:

| ID | # | Điểm | Câu chuyện | Loại | Khoảnh khắc | Ảnh | Status | Link |
|---|---|---|---|---|---|---|---|---|
| DL-01 | 1 | 22 | 5 giờ sáng leo đồi để ngắm… sương mù đặc | Carousel kể chuyện | Sáng ngày 2 | 7 | ⬜ chưa làm | |
| DL-02 | 2 | 21 | Đà Lạt chỉ bằng màu xanh | Bộ ảnh theo màu | Cả chuyến | 6 | ⬜ chưa làm | |
| DL-03 | 3 | 20 | Con mèo ở quán cà phê không ưa mình | Một ảnh, một câu | Chiều ngày 1 | 1 | ⬜ chưa làm | |

Trạng thái: `⬜ chưa làm` → `🎨 đang làm` → `👀 chờ duyệt` → `✅ đã duyệt` → `📤 đã đăng`. `⏸ tạm hoãn` và `❌ bỏ` thì máy bỏ qua.

`contents/DL-01/brief.md`:

```
# DL-01 – 5 giờ sáng leo đồi để ngắm… sương mù đặc

Ý chính:        kỳ vọng bình minh, nhận về một màn trắng, mà hoá ra lại đẹp
Cảm xúc:        cười trước, lặng sau
Định dạng:      carousel dọc 7 ảnh
Câu mở (nháp):  "Dậy từ 4 giờ để xem cái này đây."
Thứ tự ảnh:
  1. IMG_0412  màn sương trắng xoá        mở đầu, gây tò mò
  2. IMG_0388  đôi giày lấm bùn           chuyện leo đồi
  …
  7. IMG_0457  nắng lọt qua sương         phần thưởng, kết
Ảnh dự bị:      IMG_0415, IMG_0460
Clip AI:        có thể, ảnh 7, sương trôi (cần gắn nhãn)
Cần bạn xác nhận: tên ngọn đồi?
Điểm:           22 (5/4/5/4/4)
```

## 7. Bạn duyệt ở đâu?

**Đã chốt 29/12/2026: có duyệt plan tổng.**

Lần trước bạn muốn duyệt một lần ở cuối. Mình đề nghị **thêm một lần xem plan tổng, mỗi chuyến đúng một lần**, khoảng 5–10 phút:

- Gạch bài không thích, đổi thứ tự, thêm ý của bạn, trả lời các chỗ "cần xác nhận".
- Gạch một dòng ở đây rẻ hơn nhiều so với bỏ một bài đã làm xong.
- Bài bạn gạch và lý do được ghi lại, để chuyến sau AI chọn sát gu hơn.

Plan hiện dưới dạng một trang có ảnh, xem được trên điện thoại, không phải đọc JSON.

## 8. Chi phí ước tính

| | Token ảnh |
|---|---|
| Nút 1, một chuyến 1000 ảnh | ~0,3 triệu, cộng phần chữ |
| Nút 2, một bài khoảng 8 ảnh | ~50.000, cộng phần chữ |

Phần chữ và phần Claude đọc lại chưa tính được, sẽ đo ở chuyến đầu. Nút 1 chạy một lần nên đáng để đầu tư: có thể dùng model mạnh hơn riêng cho lượt D, E, G (file cấu hình cũ đã hỗ trợ đổi model theo từng bước).

## 9. Làm thử thế nào để biết là phân tích tốt?

Ở chuyến đầu, trước khi xem kết quả của AI, bạn tự chọn nhanh **20 ảnh bạn thích nhất**. Rồi so:

- Bao nhiêu trong 20 ảnh đó có mặt trong plan? Đích tạm: từ 16 trở lên.
- Trong các bài của plan, bạn muốn đăng bao nhiêu? Đích tạm: ít nhất 60%.
- Có ý nào khiến bạn nghĩ "mình không nghĩ ra cái này"? Cần ít nhất 3.

Chưa đạt thì sửa lượt nhìn và lượt tìm ý trước khi xây nút 2.
