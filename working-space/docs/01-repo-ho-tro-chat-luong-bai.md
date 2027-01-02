# Repo nào giúp bài của mình đẹp hơn?

Ngày: 30/12/2026. Xuất phát từ việc AG-01 và AG-03 đều chưa vừa ý. Tài liệu này bổ sung cho [08-thu-vien-ngoai.md](../../docs/planning/08-thu-vien-ngoai.md).

> Cập nhật 30/12/2026: đã chuyển sang chỉ làm video, xem [02](02-quy-trinh-video.md). Phần bài ảnh ở dưới để tham khảo.
>
> Cập nhật 02/01/2027: làm lại bài ảnh, tối đa 40% số bài, kiểu bộ ảnh để trần đi với nhạc. Cách làm: [06](06-bai-anh-co-nhac.md).

## 1. Kết luận

1. **Bài ảnh: mượn cách dàn trang của `guizang-social-card-skill`.** Đây là repo khớp nhất với chỗ mình đang yếu.
2. **Bài video: thử `HyperFrames` cạnh Remotion**, và mượn cách chọn cảnh, cắt cảnh từ hai skill dựng vlog.
3. **Không repo nào biến một tấm ảnh bình thường thành ảnh đẹp.** Chuyến An Giang mạnh ở clip hơn ở ảnh, nên phần video đáng làm nhất.

## 2. AG-03 dở ở đâu

Xem lại 3 ảnh đã dựng và ảnh gốc của chúng:

| Vấn đề | Thấy gì | Do đâu |
|---|---|---|
| Ba slide cùng một khuôn | Chữ trắng luôn ở góc trên bên trái, ảnh luôn tràn khung | `make_post.py` chỉ có 2 kiểu: `cat` và `vien` |
| Trời bị xỉn | Dải đen phủ gần nửa trên ảnh, mây ngả vàng xám | Lớp tối dưới chữ đậm tới 82%, cộng màu "Nắng gắt" đặt lên trời âm u |
| Slide 2 và 3 gần giống nhau | Đều là rừng xanh, núi xa, trời xám | Bước chọn ảnh không chặn hai cảnh cùng bố cục |
| Chuyện mỏng | 3 slide, slide 2 và 3 cùng một câu đùa "bỏ lỡ" | Thiếu ảnh cho ý này; ảnh kết trong brief không được dùng |
| Không có chi tiết, không có nhịp | Toàn cảnh rộng, không cận cảnh, không bản đồ, không ảnh ghép | Khuôn hiện tại không ghép được nhiều ảnh |

Ba dòng đầu sửa được bằng công cụ. Hai dòng cuối cần chọn ý khác, hoặc dùng clip.

## 3. Repo cho bài ảnh

| Repo | Sao | Giấy phép | Giúp gì | Vướng gì | Nên làm |
|---|---|---|---|---|---|
| [guizang-social-card-skill](https://github.com/op7418/guizang-social-card-skill) | 8.705 | AGPL-3.0 | 28 khuôn, 10 bảng màu; khuôn tạp chí cho du lịch, ảnh ghép, bản đồ tuyến đi, Live Photo; có bước tự soát | Viết cho chữ Trung, khổ 3:4; phải thử phông tiếng Việt và khổ 4:5 | **Thử trước** |
| [open-slideshow](https://github.com/appeeky/open-slideshow) | 100 | MIT | 14 mẫu bài, dựng ngay trên máy; soát chữ bị nút TikTok che, ảnh quá rối sau chữ | Làm cho quảng cáo app | Mượn các phép soát |
| [open-carrusel](https://github.com/soyenriquerocha/open-carrusel) | 551 | MIT | Trò chuyện với Claude để thiết kế carousel, xuất đúng khổ Instagram | Là ứng dụng ngồi bấm, không hợp GitHub Actions | Chỉ dùng khi muốn tự chỉnh tay |
| [xiaohongshu-magazine-layout-skill](https://github.com/92mhkr7y96-rgb/xiaohongshu-magazine-layout-skill) | 0 | MIT | Khuôn theo số lượng ảnh, có kiểu bưu thiếp du lịch | Chưa ai dùng, nhiều kiểu nhẹ nhàng, trái gu kênh | Bỏ qua |

**Vì sao chọn guizang.** Tài liệu của repo cấm đúng cách mình đang làm: phủ một dải đen lên cả ảnh để đọc được chữ. Cách của họ:

- Chọn ảnh có sẵn khoảng trống ít nhất 30% khung rồi đặt chữ vào đó, không phủ gì.
- Không có khoảng trống thì để chữ **bên cạnh** ảnh, không đè lên.
- Buộc phải phủ thì chỉ phủ quanh chữ, lấy màu tối có trong ảnh, đậm tối đa 30%.
- Mỗi trang một khuôn khác nhau: ảnh bìa, ảnh kèm ghi chú, sổ hành trình, trước và sau, trang kết.

Repo cũng nói rõ giới hạn: không hợp với bài mà ảnh là tất cả, như bài khoe một tấm ảnh đẹp. Bài kiểu đó nên để ảnh trần, chữ nằm ở chú thích.

**Giấy phép.** AGPL yêu cầu công khai mã nếu mình chép hoặc sửa mã của họ rồi phân phối. Cách gọn nhất là học nguyên tắc rồi tự viết khuôn của mình. Nếu dùng thẳng mã của họ thì giữ nguyên giấy phép và ghi nguồn. Đọc lại điều khoản nếu sau này kiếm tiền.

## 4. Repo cho bài video

| Repo | Sao | Giấy phép | Giúp gì | Vướng gì | Nên làm |
|---|---|---|---|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes) | 116.382 | Apache-2.0 | Viết HTML ra MP4, có skill cho Claude Code, chạy bằng dòng lệnh; khuôn chữ dùng chung được với bài ảnh | Bản Studio có gói trả tiền, mình không cần; chưa thử trên GitHub Actions | **Thử cạnh Remotion** |
| [Remotion](https://github.com/remotion-dev/remotion) | 82.341 | Riêng, miễn phí cho cá nhân | Đã chọn ở tài liệu 08 | Phải viết React | Giữ làm phương án so sánh |
| [ai-video-editing-skill](https://github.com/znyupup/ai-video-editing-skill) | 216 | MIT | Làm riêng cho vlog du lịch: xem từng clip, xếp chuyện, cắt, nhạc; có 24 bài học thực tế | Tiếng Trung; mặc định gửi hình tới dịch vụ khác để nhận diện, mình thay bằng Claude | **Mượn quy trình** |
| [video-use](https://github.com/browser-use/video-use) | 32.894 | MIT | Luật cắt ghép chắc tay, chỉnh màu, tự soát từng điểm cắt | Cần khoá ElevenLabs để chép lời; dựa vào tiếng nói, trong khi clip cảnh ít lời | Mượn luật cắt và phép soát |
| [beat-synced-edit](https://github.com/ZiadAbdelkarim/beat-synced-edit) | 25 | MIT | Cắt cảnh theo nhịp nhạc, chạy không cần AI | Repo nhỏ; phải có nhạc được phép dùng | Để sau |
| [family-travel-editor](https://github.com/denyakortunov/family-travel-editor) | 23 | MIT | Cách chọn khoảnh khắc đáng giữ trong phim du lịch | Không tự xuất phim | Đọc tham khảo |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | 29.842 | Apache-2.0 | 124 thẻ chuyển động | Làm cho video quảng cáo sản phẩm | **Hạ ưu tiên** so với tài liệu 08 |

## 5. Repo chọn ảnh và chỉnh màu

| Repo | Giấy phép | Nhận xét |
|---|---|---|
| [aesthetic-predictor-v2-5](https://github.com/discus0434/aesthetic-predictor-v2-5) | AGPL-3.0 | Chấm độ đẹp từng ảnh. Có ích khi chuyến có cả nghìn ảnh; với An Giang thì Claude đã xem hết |
| [pixcull](https://github.com/ChrisChen667788/pixcull) | MIT | Lọc ảnh cho thợ chụp, hợp nếu bạn muốn tự lọc trên máy Mac |
| [lightroom-mcp](https://github.com/Automaat/lightroom-mcp) | MIT | Cho Claude chỉnh ảnh trong Lightroom Classic. Phải có Lightroom và mở máy, không chạy trên GitHub |
| [Image-Adaptive-3DLUT](https://github.com/HuiZeng/Image-Adaptive-3DLUT) | Apache-2.0 | Tự chọn màu theo từng ảnh. Dừng cập nhật từ 2023, cài nặng. Chưa cần |

Màu chưa phải chỗ yếu nhất. Việc nên làm là cho "Nắng gắt" nhẹ tay hơn với ảnh trời âm u, sửa ngay trong `make_post.py`.

## 6. Đề xuất làm theo thứ tự

1. **Thử dàn trang mới trên AG-03.** Cùng ảnh, dựng 3 bản: ảnh trần không chữ, chữ nằm cạnh ảnh, kiểu tạp chí. Bạn chọn một bản hoặc bỏ cả ba. Chưa đụng tới workflow.
2. **Dựng thử AG-13** (thuyền qua rừng tràm) thành video 15–20 giây, một bản bằng HyperFrames và một bản bằng Remotion. Chọn bản dễ làm và đẹp hơn.
3. **Đưa bản được chọn vào workflow**, thêm hai phép kiểm: hai slide liền nhau không cùng bố cục, không phủ tối quá 30%.

Để làm bước 1 trúng gu hơn, **bạn gửi 3–5 bài du lịch trên Instagram hoặc TikTok mà bạn thích**. Công cụ nào cũng cần biết "đẹp" theo ý bạn là gì, và hiện luật kênh mới chỉ ghi những điều bạn không thích.

## 7. Cách kiểm và điều chưa biết

- Số sao, giấy phép lấy từ GitHub ngày 30/12/2026. Sao cho biết độ phổ biến, không cho biết chất lượng.
- Đã đọc tài liệu và skill của guizang, video-use; đọc phần giới thiệu hoặc mục lục của ai-video-editing-skill, HyperFrames, open-slideshow, aesthetic-predictor, pixcull, beat-synced-edit, family-travel-editor, video-shotcraft và xiaohongshu-magazine-layout. Các repo còn lại chỉ xem mô tả.
- **Chưa cài hay chạy repo nào.** Nhận xét "hợp với mình" là suy ra từ tài liệu, phải thử mới chắc.
- Skill của người khác là chỉ dẫn cho Claude: trước khi cài phải đọc hết và ghim đúng phiên bản.
