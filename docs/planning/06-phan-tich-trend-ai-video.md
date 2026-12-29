# Ba câu hỏi khó: phân tích 1000 ảnh, bắt trend, video AI

Ngày: 29/12/2026. Bổ sung cho [plan thực hiện](05-plan-thuc-hien.md).

## 1. Ý chính

Đừng giải cả ba cùng lúc. Chúng nối tiếp nhau và mỗi thứ trả lời một câu khác nhau:

1. **Phân tích ảnh** trả lời "mình có gì". Làm **một lần** cho mỗi chuyến, lưu lại, dùng mãi.
2. **Trend** trả lời "kể theo dạng nào". Tra lại **mỗi đợt làm bài**, vì nó cũ rất nhanh.
3. **Video AI** trả lời "chỗ nào cần thêm chuyển động". Chỉ dùng cho **vài ảnh đã được chọn**.

Một chuyến 1000 ảnh không phải là một bài. Nó là một **kho** cho ra 15–25 ý tưởng, mỗi đợt làm 3–5 bài. Ý tưởng chưa dùng nằm chờ, không mất.

## 2. Làm sao không bỏ sót?

Không ai bảo đảm được 100%, vì có ảnh chỉ bạn mới biết là quý. Nhưng có thể bảo đảm **không ảnh nào bị bỏ mà không ai nhìn**:

| Lớp | Cách làm | Chặn được kiểu bỏ sót nào |
|---|---|---|
| 1. Code không xoá, chỉ xếp hạng | Ảnh mờ, ảnh giống nhau bị đẩy xuống dưới, vẫn còn trong danh sách kèm lý do | Ảnh hơi mờ nhưng có hồn |
| 2. Claude nhìn đủ 1000 ảnh | Ở cỡ nhỏ, xếp 25 ảnh một bảng có đánh số | Code không hiểu nội dung |
| 3. Bản đồ chuyến đi | Chia theo thời gian thành các "khoảnh khắc" (sáng ở chợ, lên đồi, bữa tối…). Khoảnh khắc nào cũng phải có ảnh đại diện hoặc ghi lý do không có | Chỉ chọn phong cảnh, quên chuyện vui |
| 4. Tìm ý theo nhiều góc | Mỗi góc một lượt riêng: đẹp nhất, buồn cười nhất, con người, đồ ăn, chi tiết nhỏ, màu sắc, trước và sau, chuyện theo trình tự, mẹo cho người đi sau | Ý tưởng nào cũng giống nhau |
| 5. Người soát thứ hai | Phiên Claude mới, chỉ nhận một câu hỏi: "còn gì đáng làm mà chưa ai nhắc?" | Điểm mù của lượt đầu |
| 6. Bạn | Bỏ ảnh quý vào thư mục con `yeu-thich/`, viết vài dòng `notes.txt` | Kỷ niệm mà ảnh không nói ra |

Lớp 6 rẻ nhất và hiệu quả nhất: 5 phút của bạn hơn nhiều lượt phân tích.

Kết quả lưu thành hai file dùng lâu dài: `catalog.json` (mỗi ảnh có gì, đẹp mức nào, thuộc khoảnh khắc nào) và `ideas.json` (kho ý tưởng, trạng thái chưa làm / đã làm / bỏ).

## 3. Phân tích thế nào cho đỡ tốn?

Cách tính token ảnh theo tài liệu Claude: mỗi ô 28×28 điểm ảnh là 1 token. Vậy **cỡ ảnh quyết định chi phí**, và cách tiết kiệm là nhìn nhỏ trước, nhìn to sau:

| Tầng | Số ảnh | Cỡ | Token (ước tính) |
|---|---|---|---|
| Code đo nét, sáng, gom ảnh giống | 1000 | | 0 |
| Claude nhìn bảng 25 ảnh | 1000 | ~300px | ~125.000 |
| Claude nhìn kỹ | ~150 | ~1.100px | ~150.000 |
| Chỉnh, so trước và sau | ~40 | ~1.570px | ~250.000 |
| **Tổng** | | | **~0,5 triệu** |
| So sánh: nhìn cả 1000 ảnh ở cỡ lớn nhất | 1000 | 2.576px | ~4,8 triệu |

Tức là **ít hơn khoảng 9 lần**. Đây là token đọc ảnh lần đầu; chạy thật sẽ cao hơn vì còn chữ và vì Claude đọc lại những gì đã có trong phiên. Chặng 2 sẽ đo con số thật.

Ba quy tắc giữ chi phí thấp:

- **Phân tích một lần.** Bài sau đọc `catalog.json`, không nhìn lại ảnh.
- **Chia phiên nhỏ**, khoảng 8–10 bảng mỗi phiên, để phiên không phải mang theo cả nghìn ảnh. Hỏng thì chỉ làm lại phiên đó.
- **Chuyến lớn thì chia ngày**: hôm nay phân tích, mai làm bài, để không đụng trần hạn mức.

## 4. Trend: lấy từ đâu, dùng thế nào?

Tin không vui: **không có cửa chính thức nào để máy tự lấy trend Việt Nam cho đầy đủ.**

| Nguồn | Tình trạng |
|---|---|
| TikTok Creative Center | Không có API. Theo nguồn bên thứ ba: bản 2026 đã bỏ danh sách nhạc trend; hashtag trend không có Việt Nam; không đăng nhập thì gần như không thấy gì |
| CapCut | Chưa tìm thấy nguồn để máy đọc mẫu đang hot. Mẫu chỉ áp được trong app |
| YouTube | Có API công khai; chưa kiểm phần trend dùng được tới đâu |
| Bài tổng hợp trend trên web | Claude đọc được, nhưng thường chậm hơn thực tế |
| **Feed của chính bạn** | **Tốt nhất.** Thuật toán đã lọc theo gu Việt Nam và du lịch |

**Cách làm:** lướt thấy bài hay thì lưu link, mỗi tuần 5–10 cái, dán vào `trends/hop-thu.md` kèm một câu "hay ở chỗ nào". Claude gộp với phần tự tra, rút thành **công thức**: 3 giây đầu làm gì, mấy ảnh, nhịp, kiểu chữ, kiểu câu.

**Dùng thế nào:** ý tưởng từ ảnh có trước, trend là cái áo mặc vào sau. Với mỗi ý trong `ideas.json`, Claude hỏi "có công thức nào hợp không"; không hợp thì làm theo phong cách của kênh. Làm ngược lại (có trend rồi tìm ảnh nhét vào) thì kênh nào cũng giống nhau.

Nhạc trend và mẫu CapCut: hệ thống xuất ảnh, clip đúng cỡ và gợi ý; bạn gắn trong app lúc đăng, khoảng một phút mỗi bài.

## 5. Video AI: Kling, Muse

**Nên thêm, nhưng thêm sau cùng và dùng ít.** Nó biến một ảnh đẹp thành 5 giây chuyển động; nó không cứu được ảnh xấu hay bài không có ý.

| | Kling | Muse Video 2 (Meta, ra 16/12/2026) |
|---|---|---|
| Giá | Gói Standard khoảng 8,8 USD/tháng, 660 credit; clip 5 giây 720p không tiếng khoảng 30 credit | API 0,08 USD/giây |
| Một clip 5 giây | khoảng 0,4 USD, khoảng 22 clip/tháng | khoảng 0,4 USD, trả theo lần dùng |
| Độ nét | Tới 1080p hoặc hơn, tuỳ gói | 720p |
| Gọi từ GitHub | Có API, giá hiện tại chưa kiểm được | Có API chính thức; chưa kiểm có mở cho Việt Nam không |
| Lưu ý | Gói miễn phí có watermark | Dữ liệu gửi lên có thể bị Meta giữ lại |

Giá lấy từ các trang bên thứ ba, xem lại trước khi trả tiền.

**Hợp:** mây trôi, sóng, sương, khói bếp, lá, đèn đường, máy quay lướt nhẹ qua phong cảnh.

**Không nên:** mặt người (dễ méo, thành người khác), chữ và biển hiệu (dễ sai), thêm vật hay cảnh không có thật.

**Phải gắn nhãn AI.** TikTok, Instagram, Facebook yêu cầu gắn nhãn với nội dung AI trông như thật; YouTube hỏi lúc đăng và tự gắn khi phát hiện. Chỉnh màu thì không cần. Hệ thống sẽ ghi sẵn bài nào cần bật nhãn.

**Mức dùng đề xuất:** 1–2 clip mỗi bài video, tối đa 5 clip mỗi chuyến, tức dưới 2 USD. Có trần chi phí trong code. Ảnh tĩnh, zoom nhẹ và chuyển cảnh lo phần còn lại, miễn phí.

**Thử trước khi mua:** cùng 3 ảnh (mây, nước, phố đêm) chạy qua cả hai, đặt cạnh bản zoom nhẹ miễn phí. Bạn không thấy khác biệt đáng tiền thì bỏ.

## 6. Đổi gì trong plan

| Chặng | Thêm |
|---|---|
| 2. Đọc và lọc ảnh | Bảng ảnh, bản đồ chuyến đi, `catalog.json`, `ideas.json`; đo token thật |
| 3. Phong cách | Không đổi |
| 4. Trọn một chuyến | Dùng công thức trend từ `trends/hop-thu.md` |
| 4b. Thử video AI (mới) | 3 ảnh, Kling và Muse, bạn chọn dùng hay bỏ |
| 5. GitHub | Tách hai nút: **"Phân tích chuyến đi"** (một lần) và **"Làm bài"** (nhiều lần) |

## 7. Câu hỏi thêm cho bạn

**Đã trả lời 29/12/2026:** câu 2: được. Câu 3: 10–20 USD mỗi tháng, thấy hiệu quả mới nâng. Câu 4: trước mắt chỉ gửi ảnh phong cảnh. Câu 1 chưa trả lời, dùng mặc định.

1. Bạn chịu bỏ ảnh quý vào `yeu-thich/` và viết vài dòng ghi chú cho mỗi chuyến không? *Mặc định: có thì dùng, không có vẫn chạy.*
2. Bạn lưu 5–10 link bài hay mỗi tuần được không? *Mặc định: Claude tự tra, chấp nhận chậm trend hơn.*
3. Ngân sách tối đa mỗi tháng cho video AI? *Mặc định: 10 USD, và chỉ sau khi thử.*
4. Ảnh gửi lên Kling hay Meta có ổn với bạn không? *Mặc định: chỉ gửi ảnh phong cảnh, không gửi ảnh có mặt người.*

## Nguồn

- [Claude: cách tính token ảnh](https://platform.claude.com/docs/en/build-with-claude/vision)
- [Giá Kling](https://www.pixara.ai/blogs/Kling-ai-pricing-2026)
- [Muse Video 2: giá](https://smartscope.blog/en/blog/muse-video-2-muse-image-2-meta-announces-2026/) · [giới hạn và dữ liệu](https://www.beri.net/article/meta-muse-video-2-muse-image-2-api-0-08-per-second-0-01-per-image-720p-30-seconds-no-zdr-video-creative-ops-pilot-checklist)
- [TikTok Creative Center: không có API](https://adextract.co/blog/tiktok-creative-center-api) · [thay đổi năm 2026](https://dev.to/meng_xipeng_139608bde0640/tiktok-creative-center-trends-changed-how-to-get-this-weeks-trending-tiktoks-with-transcripts-3ell)
- [Nhãn AI trên từng nền tảng](https://www.eclincher.com/articles/ai-content-labels-social-media) · [YouTube tự gắn nhãn](https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/)
