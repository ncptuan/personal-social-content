# Tạo video từ ảnh bằng AI: tạm dừng

Ngày: 02/01/2027.

## 1. Quyết định

**Tạm chưa dùng AI tạo video, cả trả phí lẫn miễn phí** (chủ kênh chốt 02/01/2027).

| Phương án | Vì sao dừng |
|---|---|
| Kling, Seedance (trả phí) | Chưa cần: quy trình hiện tại vẫn ra được video |
| DepthFlow (miễn phí) | Đã thử trên ảnh của kênh. Chủ kênh xem hai clip so sánh (p0187, p0600) và **chưa ưng** |
| FastMetal-5B, LTX-2.3 (miễn phí) | Chưa thử, chưa tải về |

Trong lúc này:

- Chuyển động lấy từ clip thật và Live Photo.
- Ảnh tĩnh trong video vẫn tiến vào chậm như trước, khoảng 20% số cảnh. `make_video.py` không đổi gì.
- Ảnh đẹp mà không có clip đi cùng thì làm [bài ảnh có nhạc](06-bai-anh-co-nhac.md).
- Plan vẫn ghi mục `tao-canh` khi một video thiếu hẳn một cảnh, để sau này có số liệu mà quyết.

**Xem lại khi chủ kênh muốn.** Lúc đó bắt đầu từ FastMetal-5B (mục 4), đừng đề xuất lại DepthFlow. Phần dưới giữ lại để khỏi tìm từ đầu.

## 2. Các nguồn miễn phí đã tìm

Máy của chủ kênh: MacBook M3 Pro, 18 GB bộ nhớ.

| Nguồn | Làm được gì | Trạng thái |
|---|---|---|
| [DepthFlow](https://github.com/BrokenSource/DepthFlow) (1.627 sao) | Cho máy quay lướt qua ảnh thật, gần và xa trôi khác nhau. Không vẽ thêm gì | Đã thử, chủ kênh chưa ưng |
| FastMetal-5B của [FastVideo](https://github.com/hao-ai-lab/FastVideo) (4.934 sao) | AI tạo chuyển động thật: nước chảy, mây trôi. Ra clip dọc 704×1280 | Chưa thử. Hợp máy 18 GB nhất |
| [ltx-2-mlx](https://github.com/dgrauet/ltx-2-mlx) (200 sao) | Như trên | Chưa thử. Cần máy 32 GB trở lên |
| GPU miễn phí trên mạng | Như trên, bấm tay từng clip | Chưa thử |

## 3. DepthFlow: đã thử 7 ảnh

| Loại ảnh | Kết quả |
|---|---|
| Nhiều lớp, mép gọn: đồng bằng nhìn từ trên rừng (p0187), xuồng trên kênh (p0600) | Sạch, nét |
| Bóng người trên nền sáng (p0304) | Được, viền hơi loé |
| Vật ở gần che nền rối: người cạnh lan can (p0188), chim trên mái (p0555), cành thông (p0184) | Có vệt kéo ở mép. Giảm độ lia còn một nửa thì bớt, không hết |
| Lá tối sát ống kính, trời sáng phía sau (p0406) | Hỏng ở cả hai mức lia |

- **Nhanh:** cài 11 giây, chiếm 846 MB. Mỗi ảnh mất 5–7 giây đo xa gần, rồi 2–4 giây dựng ra clip 3 giây, 1080×1920.
- **Khác gì cách đang dùng:** `make_video.py` cho ảnh tĩnh tiến vào chậm và chia xa gần bằng một đường ngang. DepthFlow đo xa gần cho từng điểm ảnh, nên cây trước mặt và đồng bằng phía sau trôi khác nhau.
- **Giới hạn:** chỉ máy quay chuyển động. Nước, mây, lá vẫn đứng yên.
- **Thông số đã dùng:** `height` 0,25 · `isometric` 0,5 · `steady` 0,35 · `offset` ngang từ −0,30 tới 0,30 (ảnh khó thì 0,13) · `zoom` từ 0,97 xuống 0,92 · `ssaa` 1,5 · ảnh vào cắt 1620×2880.
- **Giấy phép:** AGPL-3.0, cho dùng thương mại. Script nào dựa trên mã của nó thì cũng phải công khai theo AGPL. Phần đo xa gần chỉ dùng Depth Anything V2 bản Small (Apache-2.0), các bản lớn hơn cấm dùng thương mại.
- **Chưa biết:** máy GitHub không có card đồ hoạ nên chạy được không, nhanh chậm ra sao; và clip kiểu này có phải bật nhãn AI không (nó không vẽ thêm gì, nhưng chưa đọc luật từng nền tảng).

## 4. FastMetal-5B: chưa thử, nên thử trước nếu mở lại

- **Hợp máy:** [hướng dẫn của FastVideo](https://github.com/hao-ai-lab/FastVideo/blob/main/docs/getting_started/installation/mlx.md) ghi bản 5B chạy từ 16 GB bộ nhớ.
- **Nhận ảnh của mình:** script gốc chỉ nhận chữ. [local-clip-lab](https://github.com/igrbtn/local-clip-lab) (1 sao, MIT) có `i2v_generate.py` ghim ảnh làm khung đầu, và cả khung cuối nếu muốn. Script dài 101 dòng, đã đọc hết, không thấy gì đáng ngại.
- **Thời gian người khác đo:** clip 5 giây mất 100–110 giây trên M5 Pro 24 GB, kiểu nhanh. MacBook Air M5 mất 200 giây cho 3,4 giây, kiểu thường. M3 Pro sẽ chậm hơn, chưa có số đo.
- **Bộ nhớ:** khoảng 10 GB lúc tạo hình. Trước đó phải nạp phần đọc câu lệnh, khoảng 11 GB tính theo cỡ file, mỗi câu lệnh mới một lần. Máy 18 GB sẽ chậm trong lúc chạy.
- **Tải về:** 19,5 GB.
- **Điểm yếu người khác đã gặp:** màu dễ ngả khỏi ảnh gốc, và AI hay tự thêm người vào cảnh trống. Ghim cả khung cuối thì đỡ.
- **Giấy phép:** [model](https://huggingface.co/FastVideo/FastMetal-5B-QAD), model gốc Wan 2.2 và dữ liệu huấn luyện đều Apache-2.0, dùng được cả khi sau này kiếm tiền.

Clip ra từ đây là clip AI: phải gắn nhãn, và chỉ dùng ảnh phong cảnh không người (mục 2.4 luật kênh).

## 5. LTX-2.3 trên Mac: chưa thử

- **Bộ nhớ:** gói nhỏ nhất ghi từ 16 GB, nhưng cùng tài liệu đó nói máy 32 GB mới thoải mái ở cỡ 512×320, 4 giây. Quá nhỏ cho khung 1080×1920.
- **Thời gian:** họ đo trên M2 Pro 32 GB, 4 giây ở 704×480 mất khoảng 23 phút, kiểu chất lượng chuẩn.
- **Tải về:** khoảng 28,5 GB nếu chọn đúng file. Cả gói là 60 GB.
- **Giấy phép** (LTX-2 Community, 05/01/2026): miễn phí khi doanh thu dưới 10 triệu USD một năm, không đòi quyền với clip làm ra, phải ghi rõ là máy tạo.
- Không muốn gõ lệnh thì có app [Draw Things](https://github.com/drawthingsai/draw-things-community), miễn phí, có Wan 2.2 và LTX-2.3. Chưa thấy số đo nào cho máy 18 GB.

## 6. GPU miễn phí trên mạng: chưa thử

| Nơi | Hạn mức miễn phí |
|---|---|
| Google Colab, với [notebook của Isi-dev](https://github.com/Isi-dev/Google-Colab_Notebooks) (Wan 2.2, LTX-2.3) | Colab không công bố. Vài notebook cần gói trả tiền |
| Kaggle | Khoảng 30 giờ mỗi tuần |
| Hugging Face ZeroGPU | 5 phút mỗi ngày |

Phải bấm tay, không gắn được vào workflow. Ảnh rời khỏi máy, nên chỉ gửi ảnh phong cảnh không người.

## 7. Đã loại

| Công cụ | Vì sao |
|---|---|
| [MovieRoll](https://github.com/Tencent-Hunyuan/MovieRoll) (Tencent) | Cần GPU NVIDIA. Giấy phép cấm trưng clip ở EU, Anh và Hàn Quốc, mà kênh thì ai cũng xem được |
| [fastmetal-video](https://github.com/charafzellou/fastmetal-video) | Tốn khoảng 28 GB bộ nhớ, và dùng model cấm thương mại |
| [mlx-video-gen](https://github.com/garvitkhurana/mlx-video-gen) | Cần máy 32 GB |
| Wan 2.2 5B bản đầy đủ, qua [mlx-video](https://github.com/Blaizzy/mlx-video) | 96 phút cho 5 giây, tốn 57 GB (đo trên M3 Max) |
| Apple ml-sharp, Stable Virtual Camera | Giấy phép model chỉ cho nghiên cứu hoặc phi thương mại |

Số đo trên Mac của người khác lấy từ tài liệu từng repo, [ModelFit](https://modelfit.io/guides/local-video-generation-mac/) và [Sparesonly](https://www.sparesonly.in/blogs/for-video-editors/ai-video-offline-on-apple-silicon-mac-wan-ltx-memory-guide).
