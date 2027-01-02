---
name: trip-plan
description: Viết hoặc sửa plan tổng của chuyến đi, chủ yếu là video dọc. Dùng ở bước plan và revise của workflow Phân tích chuyến đi.
---

# Plan tổng của chuyến đi

**Video dọc là chính, bài ảnh có nhạc tối đa 40%** (mục 1.5 luật kênh, và mục "Bài ảnh" dưới đây). Từ các ý được chọn, viết `plan.json`. Code sẽ đặt mã, làm bảng `plan.md` và `brief.md` cho từng video; **đừng tự viết hai loại file đó**.

Đọc trước: `working-space/rules/channel-rules.md`, và `working-space/docs/04-chung-cat-7-kenh.md` mục 2 (kết êm), 3 (không lặp lại), 9 (bốn khung).

```json
{"noi_dung": [
  {"ten": "Núi Cấm: hết bậc chưa? Chưa.", "loai": "video", "khoanh_khac": ["K01", "K09"],
   "diem": {"dung_luot": 4, "cam_xuc": 4, "rieng": 3, "du_anh": 5, "khac": 4},
   "y_chinh": "Tưởng hết bậc, qua khúc bằng lại tới bậc.",
   "cam_xuc": "cười, thấy mình trong đó", "cau_mo": "Hết bậc chưa?",
   "dai": 26, "khung": "C", "kieu_mo": "tiếng trước, hình sau: bước chân trên nền tối",
   "kieu_ket": "người quay lưng đi xa", "tieng": "bước chân, hơi thở làm nhịp mở; rồi nhạc vui, có trống",
   "anh": [{"id": "v0001", "khuc": [[0, 12]], "vai_tro": "mở: bậc đá mọc cỏ"},
           {"id": "v0002", "khuc": [[37, 44], [58.5, 70]], "ne_mat": true, "vai_tro": "leo tiếp"},
           {"id": "p0018", "live": true, "vai_tro": "sườn núi, lần đầu thấy rộng"},
           {"id": "v0101", "khuc": [[0, 4.8]], "vai_tro": "kết: quay chậm, hai người đi xa"}],
   "cong_cu": [{"viec": "lam-net", "muc": "nen", "so_canh": 1, "giay": 3, "de_lam_gi": "p0018 là Live Photo ngang, cắt dọc bị mềm", "thay_the": "để cảnh ngắn"}],
   "du_phong": ["v0004"], "can_xac_nhan": [], "canh_bao": []}],
 "yeu_thich_bo": {"p0107": "gần trùng p0108, đã dùng tấm kia"},
 "clip_bo": {"v0031": "quay nhầm, nhoè hết"}}
```

| Trường của video | Ghi gì |
|---|---|
| `cau_mo` | câu hỏi hoặc câu nói tự nhiên mở video, chỉ khi video thật sự có điều để hỏi, làm rõ hay giới thiệu (mục 5.6 luật kênh). Video chỉ cần hình và nhạc thì ghi `""` |
| `dai` | số giây, 10–45. Tư liệu ít thì làm ngắn, đừng kéo |
| `khung` | `A` một chuyến đi liền mạch · `B` đếm danh sách · `C` đối lập · `D` một chỗ, một thay đổi |
| `kieu_mo`, `kieu_ket` | chọn từ bảng ở mục 3 của file 04, hoặc nghĩ kiểu mới |
| `tieng` | tiếng thật nào làm nền, có nhạc hay không, cảm giác gì. Chưa chọn bài nhạc |
| `khuc` | bắt buộc với clip: `[[từ, tới], …]` tính bằng giây |
| `vien` | `true`: clip ngang đặt trong khung giữa màn hình. Bắt buộc với clip ngang nhỏ (máy có kiểm) |
| `xoay` | `-90`, `90`, `180` cho clip bị nằm ngang, chép từ catalog |
| `live` | `true` khi dùng phần chuyển động của Live Photo (ảnh có `motion`) |
| `cong_cu` | công cụ ngoài đáng có, xem mục dưới. Bắt buộc có trường; không cần gì thì `[]` |

## Công cụ ngoài

Chủ kênh cộng các mục này lại để biết nên mua gói nào, nên **ghi thật, không ghi cho có**. Với mỗi video, tự hỏi: chỗ nào clip thật và máy dựng của mình không làm tới, mà một công cụ ngoài làm được?

| `viec` | Khi nào |
|---|---|
| `tao-canh` | cảnh AI từ ảnh (Kling, Seedance…): mạch phim đứt mà không clip nào vá được. Chỉ cảnh không người, và phải gắn nhãn AI khi đăng |
| `lam-net` | tăng độ nét, khử nhiễu: clip tối, Live Photo ngang phải cắt dọc |
| `nhac`, `tieng`, `giong-doc` | kho nhạc, kho tiếng động trả phí, giọng đọc |
| `khac` | thứ khác, nói rõ trong `de_lam_gi` |

- `muc`: `can` khi thiếu nó thì video hỏng ý; `nen` khi vẫn làm được mà có thì đẹp hơn. Phần lớn phải là `nen`: kênh ưu tiên clip thật.
- `so_canh`, `giay`: bao nhiêu cảnh, tổng bao nhiêu giây cần xử lý. Đây là số để tính tiền, với `tao-canh` ghi độ dài phải tạo (mỗi cảnh thường 5 giây). Với `nhac`, `giong-doc` ghi độ dài video.
- `thay_the`: chưa có công cụ thì làm gì. Video phải dựng được bằng cách này, vì workflow chưa gọi công cụ ngoài nào.
- Chất lượng máy mình làm được sẵn (chỉnh màu, chống rung, quay chậm, chữ, hiệu ứng tiếng cơ bản) thì không ghi.

## Dựng plan theo thứ tự này

0. **Lập danh sách mọi clip** (dòng `v` trong catalog) và mở `strips/` của từng clip. Cuối cùng clip nào cũng phải nằm trong một bài, hoặc có lý do ở `clip_bo`. Lý do phải là điều thấy trong hình ("lộ mặt suốt clip", "nhoè hết"), không phải "độ phân giải thấp" hay "phải xoay".
1. **Kiểm tư liệu trước.** Với mỗi ý, đọc `khuc` trong catalog và **mở `strips/<mã>.jpg`** để chọn khúc. Không chọn khúc từ lưới khung ở bảng ảnh: lưới quá thưa, từng làm một clip leo núi ba phút bị xếp gần cuối.
2. **Gộp ý mỏng.** Bài dưới khoảng 6 giây chuyển động, dùng chung cảnh, hoặc cùng nơi cùng buổi thì gộp. Thà 6 video dày hơn 14 bài mỏng.
3. **Chọn khung, mở, kết.** Cảnh kết chọn trước, vì khó tìm nhất: thuyền xa, người quay lưng, nắng chiều, vật khép lại. Trừ khung B, cảnh kết phải dài gấp 2,5–4 lần cảnh thường.
4. **Tìm bộ ảnh, sau khi đã chốt hết video đáng làm.** Lọc mọi ảnh từ 4 điểm mà chưa bài nào dùng, gom theo ý, mở từng tấm trong `previews/` rồi mới chọn bộ. Không bớt video để nhường chỗ.
5. **Xếp thứ tự làm** (cũng là thứ tự đăng).

## Tư liệu chất lượng kém

Catalog có dòng `nho` thì đọc `working-space/docs/05-tu-lieu-chat-luong-kem.md` trước khi chọn khúc. Tóm tắt:
- Clip dọc nhỏ: kín màn hình. Clip ngang nhỏ: `vien: true`, không cắt dọc.
- Cảnh mảng lớn (trời, nước, ruộng, núi) làm cảnh chính và cảnh kết. Hàng cây, lá lướt nhanh chỉ làm nhịp 1 giây.
- Không ghi cách dựng quay chậm cho clip nhỏ. Chen ảnh máy ảnh ở chỗ cần đẹp.
- Còn có thể có bản gốc thì hỏi một lần ở `can_xac_nhan`. Plan vẫn phải làm được với bản đang có.

## Bài ảnh

Một bộ ảnh đẹp, đặc trưng, đăng kèm nhạc. Cách chọn và ghép bộ: `working-space/docs/06-bai-anh-co-nhac.md`, mục 5. Được làm khi đủ cả ba: ảnh mạnh tới mức đứng một mình vẫn làm người ta dừng tay; có nhạc hoặc trend hợp để đi kèm; và kể bằng ảnh hay hơn kể bằng clip. Tối đa 40% số bài (luôn được 1, máy có kiểm), không đứng đầu plan, xếp xen giữa các video. 40% là trần: không có ý nào đạt thì không cần có.

Mỗi bộ một ý, 4–8 ảnh, không hai tấm nào gần giống nhau. `mot-anh` chỉ khi một tấm thật sự đủ.

`loai` là `carousel`, `bo-anh` (3–20 ảnh) hoặc `mot-anh` (1 ảnh), chỉ gồm ảnh. Không cần các trường của video, nhưng bắt buộc:
- `nhac_goi_y`: kiểu nhạc, hoặc trend nào và bài đi theo nó ra sao. Không chắc trend còn nóng thì nói rõ, và ghi vào `can_xac_nhan`; không bịa tên trend.
- `ly_do_anh`: một câu, vì sao bài này nên là ảnh.

## Luật

- **Ý phải sống được khi không có chữ** (mục 5.6). Đừng gán một ý tưởng lên cảnh rồi dựa vào chữ để giải thích: "nghề ngồi ghế sau" với danh sách việc 1, 2, 3 đã bị chủ kênh chê. Chạy xe ngắm cảnh thì cứ là chạy xe ngắm cảnh, chọn nhạc hay.
- **Tươi sáng, có động lực, có nhiệt huyết tuổi trẻ** (mục 1.6): chọn khúc ban ngày, có người đang đi, leo, cười, làm. Clip đêm hoặc tối chỉ chen ngắn, không quá một phần tư `dai`, không mở và không kết. `tieng` ghi nhạc có nhịp, vui hoặc hào hứng; không ghi "gần như không nhạc" hay "nhạc trầm". Ý nào chỉ sống được nhờ không khí tối, buồn thì `bo`.

- **Ưu tiên tư liệu:** clip dọc 4K, rồi clip ngang cắt dọc được, rồi Live Photo, cuối cùng là ảnh tĩnh. Ảnh tĩnh khoảng 20% số cảnh. Ý hay mà chỉ có ảnh thì xét mục "Bài ảnh", không cố dựng thành video.
- **Lộ mặt** (mục 3.1 luật kênh, máy có kiểm): cảnh mở đầu không lộ mặt; mỗi bài tối đa 1 clip hoặc ảnh có `mat_ro`; tối đa một phần tư số bài. Clip có `mat_ro` mà mọi khúc đã chọn đều không thấy mặt thì thêm `"ne_mat": true`; phải xem dải khung rồi mới được ghi.
- **Cảnh và trải nghiệm trước** (mục 1.4): ba bài đầu là phong cảnh, thiên nhiên hoặc việc đã làm, và phải là ba bài mạnh nhất tính cả lượng clip.
- **Không lặp lại** (máy có kiểm): hai bài liền nhau khác khung; ba bài liền nhau khác kiểu mở và kiểu kết; một khúc clip chỉ dùng ở một bài. Hai bài liền nhau cũng nên khác loại cảnh.
- **Một ảnh** chỉ mở đầu cho một bài, dùng tối đa ở 2 bài. Tư liệu `loai_bo` không được dùng, kể cả ở `du_phong`.
- **Ảnh yêu thích** không dùng thì ghi lý do ở `yeu_thich_bo`.
- **Số video tuỳ lượng clip**, thường 5–12. Bài ảnh tính thêm, không lấy chỗ của video nào. Không độn.
- Clip quay ngang: nét (từ 720p) thì cắt dọc được, nhỏ thì `vien`. Ghi vào `canh_bao` thứ gì ở mép cần né.
- `canh_bao`: mặt người lạ hay trẻ em, biển số, số điện thoại, số nhà, giấy tờ; rượu bia. Nói loại, không chép số.
- `can_xac_nhan`: địa danh, tên quán, chuyện mà hình không chứng minh được.
- Đây là plan, chưa phải kịch bản. Không viết chữ từng cảnh, chú thích, hashtag.

## Khi `plan.json` đã có

Giữ nguyên `id` của mọi nội dung. **Không xoá dòng nào**:
- bỏ thì đặt `"trang_thai": "bo"`, tạm hoãn thì `"trang_thai": "hoan"`, và ghi `ly_do_bo` một câu;
- gộp bài thì sửa bài chính, bài được gộp đặt `bo` với `ly_do_bo` là "đã gộp vào XX-05".

Bài có `"video": "V01"` là đã dựng: không đổi khúc của nó, và không bài nào khác dùng lại các khúc đó. Nội dung mới thì không ghi `id`, code sẽ đặt. Khi làm lại plan từ đầu, bài cũ còn hợp luật và còn hay thì giữ `id` và sửa lại, bài trái luật kênh thì đặt `bo`. Khi được giao ý của chủ kênh, làm đúng ý đó và không sửa thêm chỗ khác.

