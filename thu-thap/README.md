# Thu thập dữ liệu nhà ở bán

Script thu thập tin nhà ở bán tại TP.HCM và Hà Nội trên Nhà Tốt, qua API công khai của Chợ Tốt. Việc thu gồm 2 pha: pha 1 thu thử khoảng 100 tin để xem dữ liệu có dùng được không, đạt thì mới sang pha 2 thu đủ.

Phần phân tích chỉ dùng tin TP.HCM. Bước 1 của `phan-tich/01-lam-sach` lọc ra phần này, dữ liệu thu về giữ nguyên cả hai nơi.

Các bước thu thập chỉ dùng thư viện chuẩn của Python 3. Chạy ở thư mục đồ án, tức thư mục chứa `thu-thap/`:

| Bước | Lệnh | Ra |
|---|---|---|
| 1. Đếm tin theo quận | `python -I thu-thap/thu_thap.py dem` | `du-lieu/dem-tin-theo-quan.json` |
| 2. Pha 1, thu thử | `python -I thu-thap/thu_thap.py thu-thu` | `du-lieu/tho/thu-thu/`, `du-lieu/thu-thu-ke-hoach.json` |
| 3. Bảng tra mã sang nhãn | `python -I thu-thap/thu_thap.py bang-tra` | `du-lieu/bang-tra-nhan.json` |
| 4. Dựng bảng | `python -I thu-thap/dung_bang.py thu-thu` | `du-lieu/nha-o-ban-thu-thu.csv`, `du-lieu/dem-buoc-thu-thu.json` |
| 5. Xét có đủ điều kiện thu tiếp | `python -I thu-thap/danh_gia.py thu-thu` | `du-lieu/danh-gia-thu-thu.md` |
| 6. Pha 2, thu đủ | `python -I thu-thap/thu_thap.py thu-du` | `du-lieu/tho/thu-du/<thành phố>-<mã quận>.jsonl` |
| 7. Bảng tra, dựng bảng, đánh giá lại | bước 3, rồi 4 và 5 với `thu-du` | `du-lieu/nha-o-ban-thu-du.csv`, `du-lieu/danh-gia-thu-du.md` |

Các bước bổ sung, chạy sau khi đã có `du-lieu/nha-o-ban-sach.csv`:

| Bước | Lệnh | Ra |
|---|---|---|
| 8. Tải tiện ích từ OpenStreetMap | `python -I thu-thap/tien_ich.py tai` | `du-lieu/tien-ich-osm.csv` |
| 9. Ghép tiện ích vào từng tin, không cần mạng | `python -I thu-thap/tien_ich.py ghep` | `du-lieu/tien-ich-theo-tin.csv` |
| 10. Rút độ rộng hẻm, đường từ mô tả của tin | `python -I thu-thap/do_rong.py thu` | `du-lieu/do-rong-duong.csv` |
| 11. Đếm lại độ rộng và xét cổng dừng, không cần mạng | `python -I thu-thap/do_rong.py tom-tat` | In ra màn hình |

Mọi request đều ghi vào `du-lieu/nhat-ky-request.csv`: thời điểm, pha, URL, mã HTTP, số tin, tổng số tin API báo, ghi chú. Đây là căn cứ cho phần các bước thu thập trong báo cáo.

## Cách lấy mẫu

- **Pha 1**: mỗi thành phố chọn ngẫu nhiên 3 quận nội thành và 2 huyện ngoại thành, với seed cố định. Mỗi quận lấy 3 vị trí trong danh sách: đầu, giữa và cuối. TP.HCM lấy 4 tin mỗi vị trí, Hà Nội 3 tin.
- **Pha 2**:
  - Hà Nội lấy hết.
  - TP.HCM lấy mẫu khoảng 4.000 tin, chia cho từng quận theo tỉ lệ số tin của quận.
  - Trong mỗi quận, danh sách được chia thành các khoảng bằng nhau, mỗi khoảng lấy 1 trang 50 tin ở giữa khoảng. Nhờ vậy đầu và cuối danh sách được lấy như nhau, không chỉ có tin mới nhất.
  - Mỗi quận lấy ít nhất 1 trang. Quận có từ 50 tin trở xuống, như Cần Giờ, vì vậy được lấy hết.
  - Đổi cỡ mẫu bằng `--so-tin-hcm`.
- Danh sách sắp theo thời điểm đẩy tin. Vị trí của từng tin được lưu trong `_query.rank` của dữ liệu thô.

## Lịch sự với máy chủ

- Gọi tuần tự, nghỉ 3–4 giây giữa các request. Đổi bằng `--delay`.
- Mỗi lần chạy có trần số request.
- **Gặp HTTP 403 hoặc 429 thì dừng ngay.** Phải chờ rồi chạy lại với `--delay` lớn hơn.
- Pha 2 lưu từng quận ngay khi xong, nên chạy lại sẽ bỏ qua các quận đã có file.
- Bước thu thập dùng API. Bước đối chiếu dùng Playwright để mở trang chậm như người dùng. Script không tự giải captcha, gặp chặn thì dừng.

## Dữ liệu được lưu

Chỉ lưu các trường trong danh sách `KEEP` của [chotot.py](chotot.py). Trường cá nhân bị bỏ ngay khi nhận về, không ghi ra đĩa:

- tên, mã tài khoản, số điện thoại, ảnh đại diện, điểm đánh giá của người đăng,
- ảnh, video, tiêu đề, mô tả tự do,
- số nhà, số căn,
- tọa độ đầy đủ và ảnh bản đồ.

Vĩ độ, kinh độ làm tròn 3 chữ số, tức khoảng 100 m.

Gặp trường API chưa biết thì chỉ ghi tên trường vào `du-lieu/truong-la.json`, không lưu giá trị. Xem xét rồi mới thêm vào `KEEP`.

## Dữ liệu bổ sung

Hai file ghép với bộ sạch theo `list_id`, bộ sạch giữ nguyên.

- **Tiện ích** lấy từ OpenStreetMap bằng một câu truy vấn Overpass, 8 nhóm. Khoảng cách là đường chim bay, tính từ tọa độ đã làm tròn của tin. Khung tải rộng hơn ranh TP.HCM để nhà sát ranh vẫn tìm được tiện ích ở bên kia. Dữ liệu © những người đóng góp cho OpenStreetMap, giấy phép [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Hình nào dùng dữ liệu này phải ghi nguồn.
- **Độ rộng** rút từ tiêu đề và mô tả của tin.
  - Hai trường này chỉ đọc trong bộ nhớ, file kết quả chỉ có con số, loại hẻm hay đường, quận và giờ thu.
  - Tin còn hiển thị nhưng không ghi độ rộng thì có dòng với ô trống. Tin không còn hiển thị thì không có dòng.
  - `--soat <file>` ghi 40 đoạn trích ngắn để kiểm cách rút bằng mắt. Đặt file trong `.temp/`, soát xong thì xóa.

## Bảng CSV

Tên cột, nhóm và giải thích nằm trong `COLUMNS` của [dung_bang.py](dung_bang.py). Nhóm của cột:

- `goc`: lấy từ tin đăng.
- `suy-ra`: tính từ cột gốc.
- `phu`: trùng ý với cột khác.
- `tham-do`: chỉ để thăm dò. Ví dụ giá trên m², không đưa vào mô hình vì làm rò rỉ biến mục tiêu.
- `meta`: mã tin, cờ kiểm tra.

`dung_bang.py` chỉ bỏ hai loại dòng: tin trùng mã tin, và tin không phải tin bán. Giá không hợp lệ, tin gần trùng, ngoại lệ và giá trị khuyết để bước làm sạch xử lý.

Muốn mở tin gốc, dùng trình duyệt vào `https://www.chotot.com/<list_id>.htm`. Đường dẫn này chuyển sang trang tin trên Nhà Tốt. Bước đối chiếu với tin gốc dùng đường dẫn này. Gọi thẳng nhatot.com bằng script sẽ bị Cloudflare trả 403.

## Đối chiếu với tin gốc

Chạy các lệnh từ thư mục đồ án.

| Bước | Lệnh |
|---|---|
| Chọn mẫu cố định gồm 28 tin TP.HCM và 12 tin Hà Nội | `python thu-thap/doi_chieu.py chon` |
| Mở thử đúng tin đầu tiên | `python thu-thap/doi_chieu.py mo-trang --gioi-han 1` |
| Mở các tin còn lại sau khi kiểm kết quả mở thử | `python thu-thap/doi_chieu.py mo-trang` |
| Mở các tin còn lại trong Chrome đã cấp quyền kết nối | `python thu-thap/doi_chieu.py mo-trang --chrome-profile "<thư mục profile>"` |
| Nhập chữ đã sao chép từ trình duyệt vào một tệp hoặc một thư mục | `python thu-thap/doi_chieu.py mo-trang --nhap-tay .temp/doi-chieu/nhap-tay` |
| So khớp offline | `python thu-thap/doi_chieu.py so-khop` |

Chế độ mở bằng Playwright cần Chromium có cửa sổ và người chạy ngồi máy. Nếu trang yêu cầu captcha, người chạy tự thao tác trong cửa sổ Chromium. Script tự kiểm tra trang trong tối đa 5 phút. Khi trang hiện lại thử thách sau khi xác minh, dừng lượt mở bằng Playwright.

Để kết nối với Chrome đang mở, người chạy bật **Remote Debugging** ở `chrome://inspect/#remote-debugging` trong profile đã chọn và bấm **Allow** nếu Chrome hiện hộp thoại. Lệnh `--chrome-profile` mở một tab dành riêng trong profile đó và dùng đầu kết nối cục bộ. Tùy chọn `--thu-lai <mã tin>` lưu bản cũ vào `.temp/doi-chieu/lan-mo/` rồi đọc lại đúng tin đó trong lần chạy tiếp.

Danh sách mẫu, chữ từng trang và profile Chromium được lưu trong `.temp/doi-chieu/`. Lệnh `mo-trang` bỏ qua các tin đã có tệp chữ. Tham số `--gioi-han N` chỉ xét N tin đầu theo thứ tự mẫu.

Với cách nhập tay, người chạy mở tin trong Chrome, mở phần **Xem thêm** của tin nếu có, rồi nhấn `Ctrl+A` và `Ctrl+C` trong trang. Dán vào tệp UTF-8 đặt theo mẫu `<mã tin>.txt`. Để nhập một tệp có tên khác, dùng `--nhap-tay <tệp> --ma-tin <mã tin>`. Khi nhập từng tệp, có thể ghi URL cuối, tiêu đề và giờ mở bằng `--url-cuoi`, `--tieu-de` và `--mo-luc`. Nếu tin bị gỡ hoặc trang báo lỗi, lưu chữ thông báo và chỉ định `--trang-thai da_go` hoặc `--trang-thai khong_mo_duoc` khi nhập tệp. Với thư mục, lệnh nhập các tệp chữ của tin hiển thị theo mã tin.

Lệnh `so-khop` đọc tệp chữ offline khi đã có trạng thái của cả 40 tin và ít nhất 30 tin hiển thị. Hai tệp kết quả là `du-lieu/doi-chieu/doi-chieu.csv` và `du-lieu/doi-chieu/ty-le-khop.md`. Nếu mẫu còn hiển thị thiếu tin có `toilets = 7`, dùng `chon --kiem-ma-toilets` để lấy mã của đúng một tin ngoài mẫu, rồi mở và nhập chữ tin đó trước khi chạy `so-khop`.

### Lần đối chiếu ngày 19/12/2026

- Tin `134581087` mở bằng Chromium của Playwright. Tin thứ hai gặp trang thử thách, giải xong lại gặp thử thách khác nên dừng chế độ này.
- Tin `135133951` nhập tay từ chữ chép trong Chrome.
- 38 tin còn lại mở bằng `--chrome-profile`, trong Chrome thường của nhóm, không gặp captcha. Nghỉ 5–8 giây giữa các trang.
- Chữ trang đã xóa sau khi kiểm tra vì có tên, địa chỉ của người đăng. Vì vậy `so-khop` không chạy lại được, `du-lieu/doi-chieu/ty-le-khop.md` là bản cuối. Mục “Ghi chú khi kiểm tra lại” trong file đó được thêm bằng tay.
