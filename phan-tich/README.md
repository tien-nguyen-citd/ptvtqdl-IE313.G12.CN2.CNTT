# Phân tích và dự đoán giá rao bán nhà ở tại TP.HCM

Đồ án dùng tin rao Nhà Tốt để phân tích các đặc điểm liên quan đến giá rao bán nhà ở tại TP.HCM và xây dựng mô hình hồi quy dự đoán giá. Mô hình được chọn là hồi quy tuyến tính bậc 1, học log giá theo log diện tích đất, quận, loại hình nhà, số tầng và số phòng ngủ. Trên tập kiểm tra gồm 1.328 tin, sai số phần trăm trung vị là 18,1%, RMSE là 3,76 tỷ đồng, MAE là 1,90 tỷ đồng và R² là 0,805 (mục `07-danh-gia.kiem_tra_mo_hinh_chon` trong [so-lieu.json](so-lieu.json)).

## Cấu trúc thư mục

```text
<thư mục đồ án>/
├── du-lieu/
├── thu-thap/
└── phan-tich/
```

Giữ ba thư mục cạnh nhau. `chung.py` tìm `du-lieu/` từ thư mục cha của `phan-tich/`, còn notebook 01 và 02 nạp mã từ `thu-thap/dung_bang.py`. Xem [hướng dẫn thu thập](../thu-thap/README.md) để biết cách lấy và dựng bảng dữ liệu.

## Dữ liệu

| Tệp trong `du-lieu/` | Nội dung |
|---|---|
| `tho/thu-thu/*.jsonl`, `tho/thu-du/*.jsonl` | Tin thô của hai đợt thu ngày 15/12/2026, gồm TP.HCM và Hà Nội. |
| `nha-o-ban-thu-thu.csv`, `nha-o-ban-thu-du.csv` | Bảng dựng từ hai đợt thu. Notebook 01 dùng bảng thu đủ và `bang-tra-nhan.json`. |
| `nha-o-ban-sach.csv` | Bảng tin TP.HCM sau khi làm sạch ở notebook 01. |
| `tu-dien-du-lieu.md`, `tu-dien-du-lieu.csv` | Từ điển dữ liệu do `dung_tu_dien.py` dựng. Bản Markdown mô tả thêm các bảng bổ sung. |
| `tien-ich-osm.csv`, `tien-ich-theo-tin.csv` | Điểm tiện ích thu ngày 24/12/2026 và các số đo tiện ích ghép theo mã tin. |
| `do-rong-duong.csv` | Độ rộng đường, hẻm trích từ tiêu đề hoặc mô tả tin khi thu lại ngày 24/12/2026. |

Tin rao công khai đến từ Nhà Tốt qua API của Chợ Tốt. Dữ liệu tiện ích © OpenStreetMap contributors, theo giấy phép [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Notebook

Notebook 01–08 là phần chính. Notebook 09–10 là phần mở rộng. Thời gian dưới đây là thời gian dựng và chạy từng notebook bằng `dung_notebook.py`, gồm khởi động kernel và ghi tệp. Bảng sạch là `nha-o-ban-sach.csv`. Các mục số liệu được ghi vào `so-lieu.json`.

| Notebook | Nội dung | Đầu vào chính | Đầu ra chính | Giây |
|---|---|---|---|---:|
| `01-lam-sach.ipynb` | Lọc tin TP.HCM, chuẩn hóa và kiểm tra các trường dữ liệu. | Bảng thu đủ, bảng tra nhãn | Bảng sạch, `dem-buoc-lam-sach.json`, số liệu | 6 |
| `02-tham-do-don-bien.ipynb` | Xem phân phối từng biến, dữ liệu khuyết và giá trên bản đồ. | Bảng sạch | Biểu đồ, thống kê đơn biến | 14 |
| `03-tham-do-bien-so.ipynb` | Đo tương quan Pearson và vẽ quan hệ giữa biến số với giá. | Bảng sạch | Biểu đồ, hệ số tương quan và p-value | 9 |
| `04-tham-do-bien-phan-loai.ipynb` | So sánh giá giữa các nhóm và đối chiếu ANOVA với Pearson. | Bảng sạch, số liệu 03 | Biểu đồ, bảng nhóm, kết quả ANOVA | 11 |
| `05-chon-bien.ipynb` | Kiểm tra chéo các cách biến đổi và thêm dần biến cho mô hình. | Bảng sạch | Biểu đồ, danh sách biến được chọn và kết quả kiểm tra chéo | 29 |
| `06-mo-hinh.ipynb` | Xây dựng mô hình hồi quy, đọc hệ số và dự đoán giá một căn nhà ví dụ. | Bảng sạch, danh sách biến từ 05 | Biểu đồ, hệ số và giá dự đoán ví dụ | 10 |
| `07-danh-gia.ipynb` | So sánh mô hình, đánh giá mô hình được chọn trên tập kiểm tra và lưu mô hình đã fit. | Bảng sạch, số liệu 05 và 06 | Biểu đồ, thước đo kiểm tra, tệp trong `mo-hinh/` | 138 |
| `08-demo.ipynb` | Dùng mô hình đã lưu để dự đoán giá cho căn nhà ví dụ và các tin thực tế. | Bảng sạch, số liệu 05 và 06, tệp mô hình từ 07 | Bảng dự đoán, hình thay đổi đầu vào, số liệu demo | 6 |
| `09-tien-ich.ipynb` | Phân tích tiện ích quanh nhà và kiểm tra chéo khi thêm biến tiện ích. | Bảng sạch, danh sách biến từ 05, hai bảng tiện ích | Bản đồ, biểu đồ và số liệu kiểm tra chéo | 18 |
| `10-do-rong-hem.ipynb` | Phân tích độ rộng hẻm và kiểm tra chéo khi thêm biến độ rộng. | Bảng sạch, danh sách biến từ 05, bảng độ rộng | Biểu đồ và số liệu kiểm tra chéo | 9 |

## Tệp dùng chung

- `chung.py` quy định đường dẫn, thiết lập biểu đồ và cách ghi số liệu.
- `mo_hinh.py` đọc dữ liệu sạch, chia tập, tạo pipeline tiền xử lý và hồi quy, rồi cung cấp các hàm tính sai số.
- `dung_notebook.py` chạy các ô từ tệp Python cùng tên và ghi notebook `.ipynb` kèm đầu ra.
- `so-lieu.json` lưu số liệu theo khóa tên notebook. `hinh/` lưu các biểu đồ PNG.
- `mo-hinh/` lưu `da-danh-gia.joblib` đã fit trên tập xây dựng, `toan-bo.joblib` đã fit trên toàn bộ bảng sạch và `thong-tin.json` mô tả mô hình.

## Chạy lại

Môi trường đã dùng là Python 3.14.5. Mở terminal tại `phan-tich/` rồi cài thư viện:

```sh
python -m pip install -r requirements.txt
```

- **Jupyter hoặc VS Code**. Mở các tệp `.ipynb` trong `phan-tich/`, chọn kernel của môi trường trên và chạy toàn bộ ô từng notebook theo thứ tự 01–10. Thư mục làm việc của kernel là `phan-tich/`.
- **Dựng từ mã Python**. Chạy `python dung_notebook.py 01-lam-sach` rồi lặp lại với tên từng notebook trong bảng, theo thứ tự và bỏ đuôi `.ipynb`. Script dùng kernel có tên `python3`. Nếu cần đăng ký kernel cho môi trường đã cài thư viện, chạy `python -m ipykernel install --user --name python3`.

Sau khi có môi trường Python và các tệp dữ liệu đi kèm, có thể chạy cả 10 notebook không cần mạng. Khi nạp tệp `.joblib` trong `mo-hinh/`, dùng scikit-learn 1.9.0 và chạy ở `phan-tich/` để Python tìm thấy `mo_hinh.py`.

