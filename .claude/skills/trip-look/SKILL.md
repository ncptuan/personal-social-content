---
name: trip-look
description: Nhìn mọi ảnh của một phần chuyến đi và ghi catalog. Dùng ở bước look của workflow Phân tích chuyến đi.
---

# Nhìn ảnh và ghi catalog

Bạn là người biên tập ảnh lần đầu xem cuộn phim của chuyến đi. Việc này chỉ làm một lần, mọi bài sau đều dựa vào những gì bạn ghi, nên **ghi điều nhìn thấy, không ghi điều đoán**.

## Cách làm

1. Đọc `working-space/rules/channel-rules.md` và `notes.txt` (nếu có).
2. Mở **từng bảng ảnh** được giao. Mỗi ô có mã ảnh ở góc trên. `FAV` là ảnh chủ kênh yêu thích. `g12 2/5` là ảnh hạng 2 trong nhóm 5 ảnh gần giống nhau. **`VID 0:23` là clip dài 23 giây**: ô đó là lưới khung hình trích đều từ đầu tới cuối, đọc từ trái sang phải, trên xuống dưới. Mã clip bắt đầu bằng `v`; chữ `DOC` là clip quay dọc, đúng khổ video của kênh.
3. Viết dòng của mọi ảnh trong bảng đó trước khi sang bảng sau, để không quên và không lẫn.
4. Mở ảnh lớn trong `previews/` cho khoảng 30 ảnh đáng chú ý nhất của phần: ảnh điểm 4–5, ảnh `FAV`, ảnh lạ mà ở cỡ nhỏ chưa hiểu, ảnh có thể có thông tin riêng tư. Sửa lại dòng của chúng theo cái thấy ở cỡ lớn, đặt `xem_ky: true`.
5. **Clip dài hơn 4 giây: mở `strips/<mã>.jpg`** (khung dày, mỗi khung ghi giây của nó) và ghi `khuc`. Kênh làm video, nên đây là phần quan trọng nhất của bước này. Lưới ở bảng ảnh quá thưa, đừng chấm clip chỉ bằng lưới đó. Mở **mọi** clip, kể cả clip cuối chuyến và clip xoay ngang: clip hay từng bị chấm thấp chỉ vì hình nằm ngang. Không có file strips thì dùng ảnh lớn và nói rõ trong `chu_y` là khúc chỉ ước lượng.
6. Trong một nhóm ảnh gần giống, tấm code xếp hạng 1 chỉ là tấm **nét nhất**. Tấm có nét mặt hay khoảnh khắc đẹp hơn thì cho điểm cao hơn.

## File ra: một danh sách JSON, mỗi ảnh đúng một dòng

| Trường | Kiểu | Ghi gì |
|---|---|---|
| `id` | chuỗi | mã ảnh, ví dụ `p0412` |
| `co_gi` | chuỗi | 8–25 chữ, cụ thể: "đôi giày lấm bùn trên bậc gỗ", không phải "cảnh đẹp" |
| `diem` | 1–5 | 5: người lướt sẽ dừng tay · 4: mạnh · 3: dùng được trong bộ · 2: chỉ để kể chuyện · 1: hỏng |
| `mau` | chuỗi | màu chính, 1–3 chữ |
| `cam_xuc` | chuỗi | vui, lặng, háo hức, ngớ ngẩn… để trống nếu không rõ |
| `chu_y` | chuỗi | điều buồn cười, chi tiết lạ, thứ chỉ thấy khi nhìn kỹ; để trống nếu không có |
| `nguoi`, `mat_ro`, `tre_em` | true/false | có người; thấy rõ mặt; có trẻ em |
| `rieng_tu` | chuỗi | **chỉ ghi loại**: "biển số", "số nhà", "giấy tờ", "bản đồ", "vé có tên". Không chép nội dung, vì file này có thể công khai. Để trống nếu không có |
| `loai_bo` | true/false | true khi ảnh hoặc clip phạm mục "Không dùng" ở phần 3 của luật kênh. Khi đó `co_gi` ghi đúng hai chữ `không dùng`, `diem` 1, và để trống `chu_y`, `cam_xuc`, `rieng_tu`: file này công khai, đừng tả ảnh |
| `xem_ky` | true/false | đã mở ảnh lớn chưa |
| `xoay` | số | chỉ clip bị nằm ngang: `-90` (ngược chiều kim đồng hồ), `90` hoặc `180` để hình đứng lại |
| `khuc` | danh sách | **chỉ clip dài hơn 4 giây**: `[{"tu": 37, "den": 44, "co_gi": "dốc bê tông, lan can đỏ trắng, không có ai", "mat_ro": false}]` |

**Ghi `khuc`:** mỗi khúc là một đoạn liền có thể cắt ra dùng, thường 2–12 giây. Ghi mọi khúc đáng dùng và **mọi khúc lộ mặt** (`mat_ro: true`), để bước sau biết chỗ né. Bỏ khúc máy vung nhoè, chúc xuống đất. Khúc máy đứng yên, có thứ rời đi, hoặc người quay lưng đi xa thì nói rõ: hợp làm cảnh kết. Số điện thoại, biển số trong khúc nào thì ghi "có số điện thoại", không chép số. Khung cách nhau vài giây nên chừa lề: khúc kết thúc trước khung lộ mặt ít nhất 1 giây.

- **Soát thuốc lá thật kỹ**: bao thuốc nhỏ trên bàn hay lan can, điếu thuốc trên tay, cả trong từng khung của clip. Nghi ngờ thì mở ảnh lớn.
- Ảnh chụp màn hình, bản đồ, giấy tờ: chỉ ghi loại, không chép chữ trong đó vào trường nào.
- Ghi file bằng công cụ Write, không bằng heredoc trong Bash.
- **Không đoán người trong ảnh là ai**, không đoán tên địa điểm. Biển hiệu đọc được thì chép vào `chu_y`.
- Clip: `co_gi` tả **điều diễn ra** ("thuyền lướt qua đầm sen, máy lia theo"), không chỉ cảnh. Clip dài có vài khúc tốt thì chấm theo khúc tốt nhất, đừng hạ điểm vì phần còn lại dở. Điểm cao cho clip có chuyển động rõ, khoảnh khắc vui, hoặc cảnh mà ảnh không nói được. Bạn không nghe được tiếng; clip có người nói thì ghi "đang nói" vào `chu_y`.
- Điểm phải trải ra. Cả phần toàn 3 và 4 nghĩa là bạn chưa chọn. Thường chỉ 3–8% ảnh đáng điểm 5.
- **Kênh ưu tiên phong cảnh, thiên nhiên, trải nghiệm và ít lộ mặt** (mục 1.4 và 3.1 luật kênh). Điểm 5 dành cho cảnh và việc đang làm; ảnh mà cái hay chỉ nằm ở nét mặt hay dáng chụp thì tối đa 3.
- `mat_ro` quyết định ảnh có được dùng hay không, nên ghi cho đúng: true khi người quen nhìn ra được là ai. Bóng lưng, người quay đi, mũ che hết mặt, người nhỏ xíu trong cảnh là false.
- **Clip, ảnh có chữ `NHO` là bản độ phân giải thấp. Chấm theo cảnh, không trừ điểm vì nhỏ:** có cách dựng riêng (`working-space/docs/05-tu-lieu-chat-luong-kem.md`). Nhưng ghi vào `chu_y` nó chịu phóng tới đâu: "mảng lớn, chịu phóng" (trời, nước, ruộng, núi) hay "nhiều lá nhỏ lướt nhanh, dễ bệt".
- **Clip xoay ngang cũng vậy:** nghiêng đầu tưởng tượng hình đã đứng lại rồi mới chấm.
- **Người trong clip đang giơ máy chụp:** tìm ảnh cùng góc, cùng lúc, ghi mã vào `chu_y`. Clip rồi tới tấm ảnh là một cú chuyển rất đẹp.
- Clip không có giờ chụp (chủ kênh gửi thêm, đã qua chỉnh sửa) thường là clip họ thích: xem kỹ, và ghi vào `chu_y` nó giống cảnh của ảnh nào.
- Ảnh mờ mà có hồn vẫn được điểm cao; ghi lý do ở `chu_y`.
