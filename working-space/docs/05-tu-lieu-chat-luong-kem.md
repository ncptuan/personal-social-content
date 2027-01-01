# Tư liệu chất lượng kém: nhận ra và xử lý

Rút ra ngày 01/01/2027 từ chuyến `an-giang-2025`: 22 trên 27 clip chỉ 320×568, bản gốc không còn. Nguyên tắc: **clip nhỏ không phải clip dở.** Cảnh hay vẫn vào plan, chỉ đổi cách dựng.

## 1. Nhận ra

- Máy đánh dấu `NHO` trên bảng ảnh và `"nho": "320x568"` trong `catalog.jsonl`: clip có cạnh ngắn dưới 720, ảnh có cạnh dài dưới 1600.
- Nhiều bản nhỏ cùng lúc thường là bản xem trước của iCloud hoặc bản gửi qua chat. Máy báo ở bước nhập và trong Pull Request, để chủ kênh tìm bản gốc một lần. Chủ kênh đã nói không còn thì thôi hỏi, ghi vào `canh_bao` và làm tiếp.

## 2. Chọn cách đặt vào màn hình

Con số quyết định là **phải phóng mấy lần** để kín màn hình dọc: 1920 chia cho chiều cao khung hình được giữ lại.

| Tư liệu | Phóng | Cách làm |
|---|---|---|
| Clip dọc 320×568 | 3,4 lần | `khung: [0.5, 0, 1]`, kín màn hình. Xem trên điện thoại chấp nhận được. Không cắt chặt thêm |
| Clip ngang 568×320, cắt dọc | 6 lần | **Không làm.** Cây và ruộng bệt, lọc nhiễu hay tăng nét gần như không cứu được |
| Clip ngang 568×320, `vien: true` | 2,5 lần | Đặt trong khung ở giữa. Nét hơn hẳn, thấy đủ cảnh, có chỗ cho chữ ở trên |
| Clip 1280×720, cắt dọc | 2,7 lần | Được |
| Ảnh máy ảnh, cạnh dài 6000 | dưới 1 | Chen vào đúng chỗ cần đẹp, vẫn khoảng 20% số cảnh |

Quá 4 lần thì phép kiểm bắt đổi sang `vien`.

## 3. Loại cảnh nào chịu được clip nhỏ

- **Chịu tốt:** mảng lớn, ít chi tiết: trời, mặt nước, ruộng, núi xa, đường thẳng, bóng đổ. Cho làm cảnh chính, cảnh dài, cảnh kết.
- **Chịu kém:** nhiều chi tiết nhỏ lướt nhanh: hàng cây, lá, cỏ sát máy, nắng lốm đốm. Mỗi nhịp khoảng 1 giây, cắt theo phách, không quay chậm, không làm cảnh kết.
- Luôn nhìn khung thật rồi mới quyết. Cùng cỡ file mà `v0648` (lúa và núi) đẹp, `v0639` (hầm cây) bệt.

## 4. Các trường trong `video.json`

| Trường | Nghĩa |
|---|---|
| `vien` | `true`, hoặc `{"tam": 0.5, "ti_le": 1.33, "y": 0.5, "nen": "mo"}`. `tam`: giữ phần nào theo chiều ngang. `ti_le`: rộng chia cao của khung; 1,2 cho hình to hơn, 1,78 giữ trọn clip 16:9. `y`: vị trí khung. `nen`: `"mo"` là chính cảnh đó làm nhoè (trời nối liền lên trên, đẹp nhất với cảnh có trời), hoặc một màu `"#1E5B4F"`. Nền vàng thì chữ vàng chìm mất |
| `xoay` | `-90`, `90`, `180`: clip bị nằm ngang. `-90` là ngược chiều kim đồng hồ |
| `am_hon` | 0 đến 0,6: kéo clip ngả xanh về ấm. Khoảng 0,5 là vừa, cao hơn thì da đỏ |
| `khu_nhieu` | khử nhiễu mạnh, cho clip tối |

**Máy tự làm, không phải ghi:** clip có cạnh ngắn dưới 720 được khử vỡ khối trước khi phóng, rồi thêm nét nhẹ và hạt mịn. Phần này chỉ giúp chút ít; cách đặt khung và chọn cảnh mới là chính.

## 5. Nhịp và chữ

- Xen cảnh trong khung với cảnh kín màn hình, hoặc đổi đúng lúc câu chuyện đổi. Đừng nhảy qua lại từng cảnh một.
- Cảnh trong khung: chữ đặt ở `y` 0,18–0,24, trên phần nền, không đè lên hình.
- Quay chậm làm lộ vỡ hình: clip nhỏ không chậm dưới 0,8.
- Ảnh bìa: ưu tiên ảnh máy ảnh, hoặc clip dọc.

## 6. Ghép clip với ảnh nét

Clip có người đang giơ máy chụp thì tìm trong catalog tấm chụp cùng góc, cùng lúc. Dựng thành một cú: giơ máy, rồi cắt sang tấm ảnh nét. Ví dụ `v0661` và `p0325`. Không nói tấm đó do người trong clip chụp nếu không biết chắc.

## 7. Công cụ làm nét bên ngoài

Ghi `lam-net` mức `nen`, không bao giờ `can`. Muốn mua thì thử một clip trước: các công cụ này tự vẽ thêm chi tiết, cây cỏ và mặt người dễ sai, trái luật "Thật" của kênh.
