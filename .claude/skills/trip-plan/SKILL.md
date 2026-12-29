---
name: trip-plan
description: Viết hoặc sửa plan tổng của chuyến đi, mỗi nội dung một bản mô tả. Dùng ở bước plan và revise của workflow Phân tích chuyến đi.
---

# Plan tổng của chuyến đi

Từ các ý được chọn, viết `plan.json`. Code sẽ đặt mã, làm bảng `plan.md` và `brief.md` cho từng nội dung; **đừng tự viết hai loại file đó**.

```json
{"noi_dung": [
  {"ten": "5 giờ sáng leo đồi để ngắm… sương mù đặc", "loai": "carousel", "khoanh_khac": ["K01"],
   "diem": {"dung_luot": 5, "cam_xuc": 4, "rieng": 5, "du_anh": 4, "khac": 4},
   "y_chinh": "Kỳ vọng bình minh, nhận về một màn trắng, mà hoá ra lại đẹp.",
   "cam_xuc": "cười trước, lặng sau", "cau_mo": "Dậy từ 4 giờ để xem cái này đây.",
   "anh": [{"id": "p0412", "vai_tro": "mở đầu, gây tò mò"}, {"id": "p0388", "vai_tro": "chuyện leo đồi"}, {"id": "p0457", "vai_tro": "phần thưởng, kết"}],
   "du_phong": ["p0415"], "clip_ai": "ảnh p0457, sương trôi", "can_xac_nhan": ["tên ngọn đồi?"], "canh_bao": []}],
 "yeu_thich_bo": {"p0107": "gần trùng p0108, đã dùng tấm kia"}}
```

`loai`: `carousel` (kể chuyện) · `bo-anh` (một ý, một màu) · `mot-anh` (đúng 1 ảnh) · `video` (dọc, dựng từ clip, ảnh, hoặc cả hai) · `thu-nghiem`.

## Luật

- **Ảnh:** một ảnh chỉ mở đầu cho một nội dung; dùng tối đa ở 2 nội dung. Carousel, bộ ảnh cần 3–20 ảnh, thường 5–10 là vừa. Video cần 1–30 clip hoặc ảnh. Mã clip (`v…`) đứng chung trong `anh` như ảnh; clip dài thì ghi khúc đáng dùng vào `vai_tro`.
- Ảnh có `motion` trong catalog là Live Photo: có sẵn 1–4 giây chuyển động. Vẫn ghi mã ảnh; muốn dùng phần chuyển động thì ghi "dùng Live Photo" vào `vai_tro`.
- **Lộ mặt** (mục 3.1 luật kênh, máy có kiểm): ảnh mở đầu không lộ mặt; mỗi bài tối đa 1 ảnh có `mat_ro`; tối đa một phần tư số bài có ảnh lộ mặt. Clip có `mat_ro` mà chỉ lấy khúc không thấy mặt thì thêm `"ne_mat": true` vào mục đó và ghi khúc giây nào ở `vai_tro`; phải xem lưới khung của clip rồi mới được ghi.
- **Cảnh và trải nghiệm trước** (mục 1.4): ba bài đầu phải là phong cảnh, thiên nhiên hoặc việc đã làm. Trong ảnh dự bị cũng ưu tiên ảnh không lộ mặt.
- Ảnh `loai_bo` không được dùng, kể cả ở `du_phong`.
- **Có clip hay thì dùng clip**, đừng dựng video từ ảnh tĩnh khi chuyến đi đã có chuyển động thật.
- **Ảnh yêu thích** không dùng thì ghi lý do ở `yeu_thich_bo`.
- **Thứ tự trong danh sách là thứ tự đăng.** Ba bài đầu là ba bài mạnh nhất. Hai bài liền nhau không cùng loại, không cùng khoảnh khắc.
- **Cân cả plan.** Với 25 bài, khoảng 9 carousel, 5 bộ ảnh, 4 một ảnh, 5 video, 2 thử nghiệm. Lệch cũng được nếu ảnh của chuyến này đòi vậy.
- **Mở ảnh lớn** của mọi ảnh mở đầu, và xem các ảnh trong một bài có đi được cùng nhau không: đừng để hai ảnh gần giống đứng cạnh.
- `clip_ai` chỉ ghi khi chuyển động thêm được gì đó, và **chỉ với ảnh phong cảnh không có người** (mây, nước, sương, khói).
- `canh_bao`: thấy rõ mặt người lạ hay trẻ em, biển số, số nhà, giấy tờ; rượu bia (nền tảng hạn chế hiển thị).
- `can_xac_nhan`: địa danh, tên quán, chuyện mà ảnh không chứng minh được.
- Đây là plan, chưa phải bài. Không viết chú thích, hashtag, thông số chỉnh ảnh, nhạc.

## Khi `plan.json` đã có

Giữ nguyên `id` của mọi nội dung. **Không xoá dòng nào**: bỏ thì đặt `"trang_thai": "bo"`. Nội dung mới thì không ghi `id`, code sẽ đặt. Khi làm lại plan từ đầu, bài cũ còn hợp luật và còn hay thì giữ `id` và sửa lại, bài trái luật kênh thì đặt `bo`. Khi được giao ý của chủ kênh, làm đúng ý đó và không sửa thêm chỗ khác.
