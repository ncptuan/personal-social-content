---
name: trip-plan
description: Viết hoặc sửa plan tổng của chuyến đi, mỗi nội dung là một video dọc. Dùng ở bước plan và revise của workflow Phân tích chuyến đi.
---

# Plan tổng của chuyến đi

**Kênh chỉ làm video dọc** (mục 1.5 luật kênh). Từ các ý được chọn, viết `plan.json`. Code sẽ đặt mã, làm bảng `plan.md` và `brief.md` cho từng video; **đừng tự viết hai loại file đó**.

Đọc trước: `working-space/rules/channel-rules.md`, và `working-space/docs/04-chung-cat-7-kenh.md` mục 2 (kết êm), 3 (không lặp lại), 9 (bốn khung).

```json
{"noi_dung": [
  {"ten": "Núi Cấm: hết bậc chưa? Chưa.", "loai": "video", "khoanh_khac": ["K01", "K09"],
   "diem": {"dung_luot": 4, "cam_xuc": 4, "rieng": 3, "du_anh": 5, "khac": 4},
   "y_chinh": "Tưởng hết bậc, qua khúc bằng lại tới bậc.",
   "cam_xuc": "cười, thấy mình trong đó", "cau_mo": "Hết bậc chưa?",
   "dai": 26, "khung": "C", "kieu_mo": "tiếng trước, hình sau: bước chân trên nền tối",
   "kieu_ket": "người quay lưng đi xa", "tieng": "bước chân, hơi thở; gần như không nhạc",
   "anh": [{"id": "v0001", "khuc": [[0, 12]], "vai_tro": "mở: bậc đá mọc cỏ"},
           {"id": "v0002", "khuc": [[37, 44], [58.5, 70]], "ne_mat": true, "vai_tro": "leo tiếp"},
           {"id": "p0018", "live": true, "vai_tro": "sườn núi, lần đầu thấy rộng"},
           {"id": "v0101", "khuc": [[0, 4.8]], "vai_tro": "kết: quay chậm, hai người đi xa"}],
   "du_phong": ["v0004"], "can_xac_nhan": [], "canh_bao": []}],
 "yeu_thich_bo": {"p0107": "gần trùng p0108, đã dùng tấm kia"}}
```

| Trường của video | Ghi gì |
|---|---|
| `dai` | số giây, 10–45. Tư liệu ít thì làm ngắn, đừng kéo |
| `khung` | `A` một chuyến đi liền mạch · `B` đếm danh sách · `C` đối lập · `D` một chỗ, một thay đổi |
| `kieu_mo`, `kieu_ket` | chọn từ bảng ở mục 3 của file 04, hoặc nghĩ kiểu mới |
| `tieng` | tiếng thật nào làm nền, có nhạc hay không, cảm giác gì. Chưa chọn bài nhạc |
| `khuc` | bắt buộc với clip: `[[từ, tới], …]` tính bằng giây |
| `live` | `true` khi dùng phần chuyển động của Live Photo (ảnh có `motion`) |

## Dựng plan theo thứ tự này

1. **Kiểm tư liệu trước.** Với mỗi ý, đọc `khuc` trong catalog và **mở `strips/<mã>.jpg`** để chọn khúc. Không chọn khúc từ lưới khung ở bảng ảnh: lưới quá thưa, từng làm một clip leo núi ba phút bị xếp gần cuối.
2. **Gộp ý mỏng.** Bài dưới khoảng 6 giây chuyển động, dùng chung cảnh, hoặc cùng nơi cùng buổi thì gộp. Thà 6 video dày hơn 14 bài mỏng.
3. **Chọn khung, mở, kết.** Cảnh kết chọn trước, vì khó tìm nhất: thuyền xa, người quay lưng, trời tối dần, vật khép lại. Trừ khung B, cảnh kết phải dài gấp 2,5–4 lần cảnh thường.
4. **Xếp thứ tự làm** (cũng là thứ tự đăng).

## Luật

- **Ưu tiên tư liệu:** clip dọc 4K, rồi clip ngang cắt dọc được, rồi Live Photo, cuối cùng là ảnh tĩnh. Ảnh tĩnh khoảng 20% số cảnh. Ý hay mà chỉ có ảnh thì đặt `hoan`, không cố dựng.
- **Lộ mặt** (mục 3.1 luật kênh, máy có kiểm): cảnh mở đầu không lộ mặt; mỗi bài tối đa 1 clip hoặc ảnh có `mat_ro`; tối đa một phần tư số bài. Clip có `mat_ro` mà mọi khúc đã chọn đều không thấy mặt thì thêm `"ne_mat": true`; phải xem dải khung rồi mới được ghi.
- **Cảnh và trải nghiệm trước** (mục 1.4): ba bài đầu là phong cảnh, thiên nhiên hoặc việc đã làm, và phải là ba bài mạnh nhất tính cả lượng clip.
- **Không lặp lại** (máy có kiểm): hai bài liền nhau khác khung; ba bài liền nhau khác kiểu mở và kiểu kết; một khúc clip chỉ dùng ở một bài. Hai bài liền nhau cũng nên khác loại cảnh.
- **Một ảnh** chỉ mở đầu cho một bài, dùng tối đa ở 2 bài. Tư liệu `loai_bo` không được dùng, kể cả ở `du_phong`.
- **Ảnh yêu thích** không dùng thì ghi lý do ở `yeu_thich_bo`.
- **Số bài tuỳ lượng clip**, thường 5–12. Không độn.
- Clip quay ngang: ghi vào `canh_bao` là phải cắt dọc, và thứ gì ở mép cần né.
- `clip_ai` (Kling) chỉ ghi khi mạch phim đứt mà không clip nào vá được, và chỉ với cảnh không có người.
- `canh_bao`: mặt người lạ hay trẻ em, biển số, số điện thoại, số nhà, giấy tờ; rượu bia. Nói loại, không chép số.
- `can_xac_nhan`: địa danh, tên quán, chuyện mà hình không chứng minh được.
- Đây là plan, chưa phải kịch bản. Không viết chữ từng cảnh, chú thích, hashtag.

## Khi `plan.json` đã có

Giữ nguyên `id` của mọi nội dung. **Không xoá dòng nào**:
- bỏ thì đặt `"trang_thai": "bo"`, tạm hoãn thì `"trang_thai": "hoan"`, và ghi `ly_do_bo` một câu;
- gộp bài thì sửa bài chính, bài được gộp đặt `bo` với `ly_do_bo` là "đã gộp vào XX-05".

Bài có `"video": "V01"` là đã dựng: không đổi khúc của nó, và không bài nào khác dùng lại các khúc đó. Nội dung mới thì không ghi `id`, code sẽ đặt. Khi làm lại plan từ đầu, bài cũ còn hợp luật và còn hay thì giữ `id` và sửa lại, bài trái luật kênh thì đặt `bo`. Khi được giao ý của chủ kênh, làm đúng ý đó và không sửa thêm chỗ khác.

`config.json` đặt `chi_video: false` thì được thêm các loại cũ `carousel`, `bo-anh` (3–20 ảnh), `mot-anh` (đúng 1 ảnh), `thu-nghiem`; chúng không cần các trường của video.
