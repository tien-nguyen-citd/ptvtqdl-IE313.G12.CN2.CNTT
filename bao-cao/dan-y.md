# Dàn ý báo cáo đồ án

**Bản nháp, viết trước buổi 10.** Buổi 10 hướng dẫn khác chỗ nào thì sửa theo.

- Tên đề tài trên bìa, in hoa, 2 dòng: **PHÂN TÍCH DỰ ĐOÁN GIÁ RAO BÁN NHÀ Ở TẠI TP.HCM BẰNG SCIKIT-LEARN**.
- Người đọc là giảng viên chấm bài. Xưng “nhóm” trong cả bài.
- Độ dài dự kiến 8,25 trang, nằm trong khoảng 5–10 trang của mẫu. Không tính bìa, tài liệu tham khảo, phụ lục.
- Hình 1 nằm ở `bao-cao/hinh/`. Các hình còn lại lấy bản trong `phan-tich/hinh/`, tên file là mã hình. Không dùng bản trong `thuyet-trinh/hinh/`, vì bản đó vẽ cho slide.
- Chỗ `[CẦN NHẬN ĐỊNH: …]` do người viết báo cáo tự trả lời sau khi xem hình.

## Tổng quan

| Mục | Trang | Hình, bảng | Trạng thái |
|---|---:|---|---|
| Bìa | | Bảng sinh viên | Chờ thông tin nhóm |
| 1. GIỚI THIỆU | 0,5 | | Đủ, chờ nhóm xác nhận cam kết |
| 2. MÔ TẢ BỘ DỮ LIỆU | 1,75 | Bảng 1, Bảng 2 | Đủ |
| 3. PHƯƠNG PHÁP PHÂN TÍCH | 1,25 | Hình 1 | Đủ |
| 4. PHÂN TÍCH THĂM DÒ | 1,75 | Hình 2 tới Hình 5 | Cần nhận định |
| 5. KẾT QUẢ PHÂN TÍCH | 2,5 | Hình 6 tới Hình 9, Bảng 3 tới Bảng 5 | Cần nhận định |
| 6. KẾT LUẬN | 0,5 | | Cần nhận định |
| TÀI LIỆU THAM KHẢO | | | Còn nguồn chưa kiểm |
| PHỤ LỤC PHÂN CÔNG NHIỆM VỤ | | Bảng phân công | Chờ thông tin nhóm |
| PHỤ LỤC TỪ ĐIỂN DỮ LIỆU | | Bảng 45 cột | Đủ |

Số thứ tự ở cột Mục chỉ để tra trong file này. Trong báo cáo, tiêu đề ghi theo mẫu.

---

## 1. GIỚI THIỆU · 0,5 trang

Đúng hai đoạn văn, không gạch đầu dòng, không đổi tên tiêu đề.

**Đoạn 1, theo thứ tự**

1. Đề tài: dự đoán giá rao bán nhà ở tại TP.HCM từ thông tin ghi trên tin đăng.
2. Mục tiêu: xây một mô hình trả lời câu hỏi “một căn nhà như vậy thường được rao bao nhiêu”, và đọc được mỗi yếu tố làm giá dự đoán đổi bao nhiêu.
3. Cách làm: tự thu tin rao trên Nhà Tốt, làm sạch, thăm dò, chọn biến bằng kiểm tra chéo, xây mô hình hồi quy tuyến tính bằng scikit-learn.
4. Kết quả: 4.425 tin sau làm sạch, mô hình 5 biến. Trên 1.328 tin mô hình chưa thấy, sai số phần trăm trung vị là 18,1%, R² là 0,805.

**Đoạn 2, cam kết minh bạch, theo thứ tự**

1. Bộ dữ liệu do nhóm tự thu trên Nhà Tốt [1], ngày 15/12/2026, có nhật ký từng lần gọi.
2. Đề tài do nhóm tự thiết kế, không dùng dự án mẫu. Nhóm xác nhận lại câu này trước khi nộp.
3. Không lưu tên, số điện thoại, ảnh của người đăng. Dữ liệu chỉ dùng cho học tập.
4. Đề tài và bộ dữ liệu có hay không dùng cho đồ án môn khác. **Nhóm phải tự xác nhận câu này**, thiếu thì bị trừ điểm.

**Nguồn số liệu**: `01-lam-sach.cuoi_cung`, `05-chon-bien.bien_duoc_chon`, `07-danh-gia.kiem_tra_mo_hinh_chon`.

## 2. MÔ TẢ BỘ DỮ LIỆU · 1,75 trang

| Phần | Trang | Nội dung |
|---|---:|---|
| 2.1. Nguồn và cách thu thập | 0,4 | Đoạn mẫu 1 bên dưới |
| 2.2. Đối chiếu với tin gốc | 0,2 | 28 tin TP.HCM, 26 tin còn hiển thị, 202/202 ô khớp. Kể đúng cách mở trang |
| 2.3. Mô tả các cột | 0,75 | Bảng 1 và đoạn thống kê ban đầu |
| 2.4. Phạm vi phân tích và làm sạch | 0,4 | Lý do chỉ giữ TP.HCM, Bảng 2 |

### 2.1. Nguồn và cách thu thập

**Đoạn mẫu 1**

Bộ dữ liệu do nhóm tự thu thập trên Nhà Tốt [1], chuyên trang nhà đất của Chợ Tốt, vào tối ngày 15/12/2026. Nhóm viết script Python gọi API công khai mà trang này dùng để hiển thị danh sách tin. Việc thu thập gồm hai pha. Pha thu thử lấy 104 tin ở đầu, giữa và cuối danh sách của một số quận, huyện để kiểm tra tỉ lệ ô trống, tin trùng và giá không hợp lệ. Khi pha này đạt yêu cầu, nhóm mới thu đủ. Tại thời điểm thu, TP.HCM có 17.332 tin nhà ở đang rao bán, chia theo 22 quận, huyện của địa giới trước khi sắp xếp. Nhóm lấy mẫu 4.569 tin, phân cho từng quận theo tỉ lệ số tin của quận đó. Trong mỗi quận, danh sách được chia thành các khoảng bằng nhau và mỗi khoảng lấy một trang ở giữa. Cách này được dùng vì danh sách xếp theo thời điểm đẩy tin, nếu chỉ lấy các trang đầu thì mẫu chỉ có tin mới. Lần lấy mẫu đầu tiên bị lệch, phần cuối danh sách có rất ít tin, nên nhóm sửa cách chọn trang rồi thu lại. Nhóm cũng thu 2.018 tin của Hà Nội nhưng không dùng để phân tích, lý do nêu ở phần làm sạch. Tổng cộng script gọi tuần tự 325 lần, hai lần liên tiếp cách nhau ít nhất 3 giây, và mọi lần gọi đều được ghi vào nhật ký. Tên, số điện thoại, ảnh và số nhà của người đăng không được lưu.

<!-- Nguồn: du-lieu/nhat-ky-request.csv, du-lieu/dem-tin-theo-quan.json, mục 2 của tai-lieu/1-de-tai.md. Tổng 325 lần gọi tính cả lần lấy mẫu bị lệch và phần Hà Nội. -->

### 2.2. Đối chiếu với tin gốc

Các ý theo thứ tự:

1. Ngày 19/12/2026, nhóm chọn 40 tin rải đều theo quận, trong đó 28 tin TP.HCM, rồi mở lại trang tin gốc.
2. Trang tin có lớp xác minh người dùng. Trình duyệt tự động mở được một tin rồi gặp thử thách lặp lại, nên nhóm dừng cách đó. 38 tin mở trong Chrome thường của nhóm do script điều khiển, nghỉ 5–8 giây giữa các trang. Một tin chép tay.
3. Ở TP.HCM, 26 tin còn hiển thị. So chín trường gồm giá, diện tích đất, ngang, dài, số tầng, phòng ngủ, phòng vệ sinh, giấy tờ, loại hình. 202 ô có giá trị ở cả hai bên, khớp cả 202.
4. Giới hạn của bước này: chỉ xác nhận dữ liệu giống tin đăng, không xác nhận tin đăng đúng với căn nhà.

**Nguồn số liệu**: `du-lieu/doi-chieu/doi-chieu.csv`, `du-lieu/doi-chieu/ty-le-khop.md`.

### 2.3. Mô tả các cột

**Thống kê ban đầu, viết thành đoạn**: 4.425 dòng, 45 cột. Trong đó 26 cột lấy từ tin đăng, gồm 11 cột số, 13 cột phân loại, 2 cột thời gian. 12 cột nhóm tính thêm. Phần còn lại là cột phụ, cột chỉ để thăm dò và cột kiểm tra. Có 23 cột chứa ô trống.

**Bảng 1. Mô tả các cột chính của bộ dữ liệu**, 14 cột. Giữ đúng năm cột của mẫu, tỉ lệ trống ghi trong phần giải thích.

| STT | Tên cột | Kiểu dữ liệu | Phạm vi | Giải thích | Vì sao chọn |
|---:|---|---|---|---|---|
| 1 | `price_vnd` | Int | 0,5 – 95 tỷ đồng | Giá rao bán, biến mục tiêu. Không trống | Biến mục tiêu |
| 2 | `land_area_m2` | Float | 10 – 1.000 m² | Diện tích đất. Trống 0,2% | Vào mô hình |
| 3 | `district` | Object | 22 nhóm | Quận, huyện theo địa giới trước khi sắp xếp. Không trống | Vào mô hình |
| 4 | `house_type` | Object | 4 nhóm | Loại hình nhà ở. Không trống | Vào mô hình |
| 5 | `floors` | Int | 1 – 12 tầng | Tổng số tầng. Trống 26,9% | Vào mô hình |
| 6 | `bedrooms` | Int | 1 – 11 | Số phòng ngủ, 11 nghĩa là nhiều hơn 10 phòng. Trống 0,8% | Vào mô hình |
| 7 | `width_m` | Float | 2 – 43 m | Chiều ngang. Trống 23,5% | Ứng viên, dùng để kiểm tra diện tích |
| 8 | `length_m` | Float | 2 – 72 m | Chiều dài. Trống 26,2% | Ứng viên, dùng để kiểm tra diện tích |
| 9 | `toilets` | Int | 1 – 7 | Số phòng vệ sinh, 7 nghĩa là nhiều hơn 6 phòng. Trống 31,8% | Ứng viên |
| 10 | `legal_status` | Object | 5 nhóm | Giấy tờ pháp lý. Trống 27,7% | Ứng viên |
| 11 | `n_features` | Int | 0 – 5 | Số đặc điểm nhà, đất được ghi trên tin, nhóm tự đếm. Không trống | Ứng viên |
| 12 | `living_area_m2` | Float | 10 – 1.800 m² | Diện tích sử dụng do người đăng ghi. Trống 51,2% | Bị loại vì trống quá nửa |
| 13 | `furnishing` | Object | 4 nhóm | Tình trạng nội thất. Trống 55,2% | Bị loại vì trống quá nửa |
| 14 | `dist_center_km` | Float | 0,13 – 49,74 km | Khoảng cách đường chim bay tới Chợ Bến Thành, nhóm tự tính. Trống 0,1% | Thử thêm khi mô tả vị trí |

- Cột “Vì sao chọn” chỉ để nhóm duyệt, **bỏ khi đưa vào báo cáo**.
- Tiêu chí chọn: biến mục tiêu, 5 biến của mô hình, và các cột mà phần 3 tới phần 5 có nhắc tới. Ba cờ đặc điểm trong danh sách ứng viên là hẻm xe hơi, chưa hoàn công, hiện trạng khác thì nhắc bằng chữ, bảng đầy đủ nằm ở phụ lục.
- Hai cột `original_price_vnd` và `price_per_m2_million` tính từ giá hoặc chứa giá. Báo cáo nói rõ hai cột này không vào mô hình.

**Nguồn số liệu**: `du-lieu/tu-dien-du-lieu.csv`, `02-tham-do-don-bien.ti_le_khuyet`, `du-lieu/tu-dien-du-lieu.md`.

### 2.4. Phạm vi phân tích và làm sạch

Các ý theo thứ tự:

1. Đã thu cả TP.HCM 4.569 tin và Hà Nội 2.018 tin. Hà Nội trống nhiều hơn: phòng ngủ 37,5% so với 0,8%, chiều dài 86,8% so với 25,7%. Vì vậy chỉ phân tích TP.HCM.
2. Bảng 2 cho số tin qua từng bước.
3. Đoạn mẫu 2 bên dưới, về bước kiểm tra kích thước.
4. Ô trống do người đăng không khai là chủ yếu. Phần do nhóm để trống khi làm sạch: số tầng 11 ô, ngang 29 ô, dài 29 ô, diện tích sử dụng 8 ô, tọa độ 2 tin, tính trên các tin còn giữ.

**Bảng 2. Số tin qua từng bước làm sạch**

| Bước | Bị bỏ | Được sửa | Còn lại |
|---|---:|---:|---:|
| Dữ liệu thu về | | | 6.587 |
| Giữ các tin tại TP.HCM | 2.018 | | 4.569 |
| Bỏ tin mang cờ giá không hợp lệ | 48 | | 4.521 |
| Thống nhất cách ghi giá trị phân loại | | 1.053 | 4.521 |
| Kiểm tra kích thước | | 82 | 4.521 |
| Bỏ tin gần trùng | 63 | | 4.458 |
| Bỏ tin ngoài phạm vi giá và diện tích đất | 33 | | 4.425 |
| Để trống tọa độ ngoài khung TP.HCM | | 2 | 4.425 |

**Đoạn mẫu 2**

Trong một tin, diện tích đất, chiều ngang và chiều dài phải khớp với nhau, nên nhóm dùng chính ba cột này để tìm lỗi nhập. Với mỗi tin, nhóm tính tỉ số giữa tích ngang nhân dài và diện tích đất. Tỉ số nằm ngoài khoảng từ 0,5 đến 2 được coi là mâu thuẫn. Ví dụ, một tin ở Quận 10 ghi diện tích 15 m² trong khi chiều ngang là 4,4 m và chiều dài là 15 m, tức là chiều dài đã bị ghi vào ô diện tích. Có 20 tin thuộc trường hợp này và diện tích được thay bằng tích ngang nhân dài, ở ví dụ trên là 66 m². 12 tin bỏ trống diện tích cũng được điền theo cách đó. 29 tin mâu thuẫn mà không xác định được ô nào sai thì nhóm để trống chiều ngang và chiều dài. Nhóm cũng để trống các giá trị vô lý khác, như số tầng ngoài khoảng từ 1 đến 12. Tổng cộng 82 tin được sửa ở bước này và không tin nào bị bỏ. Giá rao bán không tham gia vào bất kỳ quy tắc nào, vì đây là biến cần dự đoán, sửa dữ liệu dựa trên giá có thể làm sai số của mô hình nhỏ hơn thực tế.

<!-- Nguồn: 01-lam-sach.sua_kich_thuoc, 01-lam-sach.sau_tung_buoc.04. Ví dụ Quận 10: tin 136328584 trong du-lieu/nha-o-ban-thu-du.csv. -->

## 3. PHƯƠNG PHÁP PHÂN TÍCH · 1,25 trang

| Phần | Trang | Nội dung |
|---|---:|---|
| 3.1. Quy trình | 0,45 | Hình 1 và một đoạn dẫn |
| 3.2. Chia dữ liệu và thước đo | 0,3 | Các ý bên dưới |
| 3.3. Chọn biến và dạng biến | 0,25 | Tiêu chí lọc, quy tắc thêm dần |
| 3.4. Mô hình | 0,25 | Công thức và các bước xử lý biến |

### 3.1. Quy trình

**Hình 1. Quy trình thực hiện đồ án**, đã có ở `bao-cao/hinh/quy-trinh.png`, vẽ bằng `thuyet-trinh/ve_hinh.py`. Quy trình đi từ trái sang phải trên hai hàng, Thăm dò và Đối chiếu nằm phía trên.

| Ô | Chữ trong ô | Mũi tên đi tới |
|---|---|---|
| A | Thu thập · API công khai · 6.587 tin | B |
| B | Làm sạch · 7 bước · 4.425 tin TP.HCM | C, D |
| C | Thăm dò · phân phối, tương quan, ANOVA | E, nét đứt, ghi “tiêu chí lọc biến” |
| D | Chia ngẫu nhiên 70% / 30% | E, và F |
| E | Tập xây dựng · 3.097 tin | G |
| F | Tập kiểm tra · 1.328 tin · cất riêng | I |
| G | Chọn dạng biến và chọn biến · kiểm tra chéo · 13 → 5 biến | H |
| H | Xây mô hình · bậc 1, 2, 3 trên log giá | I |
| I | Đánh giá · RMSE, MAE, R², sai số phần trăm | K |
| K | Demo dự đoán một căn nhà | |

- Một nhánh phụ nét đứt từ A ra ô “Đối chiếu 40 tin với trang gốc”.
- Mũi tên từ F tới I vẽ vòng dưới, không chạm G và H, để thấy tập kiểm tra không tham gia chọn mô hình.
- Ô xanh `#0072B2` cho F, các ô khác viền xám nền trắng. Hình rộng 16 cm, cao 7,5 cm. Chèn đúng khổ này thì chữ in ra là 10 pt, thu nhỏ hơn thì chữ dưới 10 pt.

### 3.2. Chia dữ liệu và thước đo

1. Chia ngẫu nhiên 70% và 30% với `random_state = 42`, được 3.097 và 1.328 tin. Tập kiểm tra không dùng để chọn biến hay chọn mô hình.
2. Kiểm tra chéo trên tập xây dựng: 5 phần, lặp 3 lần, lấy trung bình 15 lần đo. Mọi mô hình dùng cùng cách chia.
3. Thước đo: RMSE, MAE, R², trung vị của sai số phần trăm. Mô hình học log giá được đổi ngược về tỷ đồng trước khi tính.
4. Nói thẳng một điểm: hình thăm dò vẽ trên cả 4.425 tin, còn tiêu chí lọc biến được tính lại chỉ trên tập xây dựng.

### 3.3. Chọn biến và dạng biến

1. Tiêu chí ứng viên: tương quan Pearson với log giá có trị tuyệt đối trên 0,3 cho biến liên tục, p-value của ANOVA dưới 0,05 cho biến phân loại, cờ và biến đếm. Loại cột trống quá 50%.
2. Bốn cách ghép giá, log giá với diện tích, log diện tích. Chọn cách có RMSE nhỏ nhất ở bậc 1.
3. Thêm dần từng biến, dừng khi RMSE giảm dưới 1%.

### 3.4. Mô hình

1. Xử lý trong một Pipeline của scikit-learn [3]: điền ô trống bằng trung vị, lấy log₁₀ diện tích, chuẩn hóa biến số, mã hóa one-hot biến phân loại. Các thông số này chỉ học từ dữ liệu huấn luyện.
2. Công thức: log₁₀(giá) bằng tổng của hệ số chặn và phần đóng góp của từng biến. Lấy lũy thừa cơ số 10 thì thành tích, nên hệ số đọc được bằng số lần.
3. Các mô hình được xây: đơn biến theo diện tích, đa biến bậc 1, đa thức bậc 2 và bậc 3, Ridge với 13 mức `alpha` tìm bằng Grid Search. So sánh chính chỉ giữa các mô hình cùng 5 biến đầu vào.
4. Quy tắc chọn, đặt ra trước khi mở tập kiểm tra: trong các mô hình có RMSE kiểm tra chéo chênh so với mức thấp nhất không quá một sai số chuẩn, lấy mô hình ít cột nhất.

**Nguồn số liệu**: `05-chon-bien.so_tin`, `kiem_tra_cheo`, `nguong_giam`, `ung_vien`, `bi_loai`.

## 4. PHÂN TÍCH THĂM DÒ · 1,75 trang

Mỗi hình có một câu cách đọc do nhóm viết sẵn và một nhận xét do người viết tự điền. Chỉ đưa các biến đã vào mô hình, các biến còn lại nhắc một câu.

| Thứ tự | Hình | Cách đọc hình | Nhận xét cần viết |
|---:|---|---|---|
| 1 | Hình 2. Phân phối giá rao bán, `02-pp-price_vnd` | Đường càng cao thì càng nhiều tin ở mức giá đó. Trung vị 6 tỷ, trung bình 8,02 tỷ, độ lệch 4,70 | [CẦN NHẬN ĐỊNH: phần lớn tin nằm ở khoảng giá nào, và vì sao trung bình cao hơn trung vị?] · hình `02-pp-price_vnd` · số liệu `02-tham-do-don-bien.so_do.price_vnd` |
| 2 | Hình 3. Phân phối log giá rao bán, `02-pp-log_gia` | Mỗi đơn vị trên trục ngang là giá gấp 10 lần. Độ lệch 0,05 | [CẦN NHẬN ĐỊNH: hình dạng đổi thế nào so với Hình 2?] · hình `02-pp-log_gia` · số liệu `02-tham-do-don-bien.gia_va_log_gia` |
| 3 | Hình 4. Tương quan giữa các biến số, `03-heatmap` | Mỗi ô là hệ số Pearson của hai cột. Hàng cuối là tương quan với log giá | [CẦN NHẬN ĐỊNH: hai biến đầu vào nào tương quan mạnh với nhau, và điều đó ảnh hưởng gì khi chọn biến?] · hình `03-heatmap` · số liệu các ô ngoài hai hàng giá đọc trên hình |
| 4 | Hình 5. Giá theo loại hình nhà ở, `04-box-house_type` | Hộp chứa một nửa số tin ở giữa, vạch đậm là trung vị, trục giá theo thang log | [CẦN NHẬN ĐỊNH: bốn loại hình xếp thứ tự giá trung vị thế nào, các hộp chồng nhau nhiều hay ít?] · hình `04-box-house_type` · số liệu `04-tham-do-bien-phan-loai.anova.house_type` |

- Đoạn kết mục: nêu số ứng viên đạt tiêu chí là 13, và hai cột đạt tiêu chí nhưng bị loại vì trống quá nửa.
- Hình thay thế nếu cần nói về vị trí: `02-ban-do` hoặc `04-box-district`. Không đưa cả hai vì hết chỗ.

## 5. KẾT QUẢ PHÂN TÍCH · 2,5 trang

| Phần | Trang | Hình, bảng |
|---|---:|---|
| 5.1. Dạng của giá và diện tích | 0,3 | Bảng 3 |
| 5.2. Năm biến được chọn | 0,5 | Hình 6 |
| 5.3. Đọc mô hình | 0,8 | Hình 7, Hình 8 |
| 5.4. So sánh các mô hình | 0,5 | Bảng 4, Bảng 5 |
| 5.5. Phần dư và hạn chế | 0,4 | Hình 9 |
| 5.6. Bên trong cột quận có gì, **tùy chọn** | 0,5 | Hình 10, Bảng 6 |
| 5.7. Độ rộng hẻm, **tùy chọn** | 0,4 | Hình 11 |

### 5.1. Dạng của giá và diện tích

**Bảng 3. Sai số theo dạng của giá và diện tích đất**, 13 biến ứng viên, bậc 1, kiểm tra chéo

| Dạng | RMSE (tỷ đồng) | R² | Số giá dự đoán âm trung bình mỗi lần |
|---|---:|---:|---:|
| Giá, diện tích | 5,23 | 0,569 | 18,7 |
| Giá, log diện tích | 5,14 | 0,584 | 39,3 |
| Log giá, diện tích | 6,06 | 0,402 | 0 |
| Log giá, log diện tích | 4,12 | 0,733 | 0 |

- Việc đã làm: chọn dạng cuối vì có RMSE nhỏ nhất ở bậc 1.
- [CẦN NHẬN ĐỊNH: vì sao chỉ lấy log giá mà giữ nguyên diện tích thì sai số lại tăng?] · hình `05-dang-bien` · số liệu `05-chon-bien.dang_bien`

### 5.2. Năm biến được chọn

**Hình 6. Sai số khi thêm dần từng biến**, `05-them-bien`

- Thứ tự được chọn: diện tích đất, quận, huyện, loại hình nhà, số tầng, số phòng ngủ. RMSE lần lượt 6,80, 5,11, 4,57, 4,07, 4,01 tỷ đồng.
- Biến thứ sáu giảm RMSE 0,3%, dưới ngưỡng 1% nên dừng.
- [CẦN NHẬN ĐỊNH: biến nào làm sai số giảm mạnh nhất, và đường sai số đi thế nào sau biến thứ năm?] · hình `05-them-bien` · số liệu `05-chon-bien.them_dan_bien`

### 5.3. Đọc mô hình

**Hình 7. Phần trăm giá dự đoán đổi khi đổi một biến**, `06-he-so-bien-so`

- Diện tích đất tăng 10%: +7,3%. Thêm một tầng: +9,0%. Thêm một phòng ngủ: +5,3%. Các biến khác giữ nguyên.
- Kèm một câu về cách điền: 26,5% số tin của tập xây dựng trống số tầng và được điền 3 tầng, nên con số của số tầng phụ thuộc cách điền này.
- [CẦN NHẬN ĐỊNH: đất rộng thêm 10% mà giá dự đoán tăng 7,3%, hiểu thế nào?] · hình `06-he-so-bien-so` · số liệu `06-mo-hinh.doc_he_so.bien_so`, `so_mu_dien_tich`

**Hình 8. Giá dự đoán của cùng một căn nhà theo quận, huyện, so với Quận Bình Tân**, `06-he-so-quan`, bản đủ 22 quận, huyện ở `phan-tich/hinh/`

- Bình Tân làm mốc vì có nhiều tin nhất trong tập xây dựng, 353 tin. Số tin ghi cạnh tên từng quận.
- [CẦN NHẬN ĐỊNH: nhóm quận nào trên mốc 1, nhóm nào dưới, có khớp với hiểu biết của mình về thành phố không?] · hình `06-he-so-quan` · số liệu `06-mo-hinh.doc_he_so.quan`
- Không lấy hệ số của Củ Chi làm ví dụ trong thân bài. Lý do nêu ở 5.5.
- Hệ số loại hình nhà nhắc bằng một câu, không thêm hình: so với nhà ngõ, hẻm, nhà mặt phố gấp 1,37 lần, nhà phố liền kề 1,26 lần, biệt thự 1,67 lần.
- Ví dụ áp dụng: nhà ngõ, hẻm ở Bình Tân, 56 m², 3 tầng, 3 phòng ngủ, mô hình dự đoán 4,66 tỷ đồng.

### 5.4. So sánh các mô hình

**Bảng 4. So sánh ba mô hình cùng 5 biến đầu vào, trên log giá**

| Mô hình | Số cột | RMSE kiểm tra chéo | MAE kiểm tra chéo | R² kiểm tra chéo | Tập kiểm tra: RMSE · MAE · R² |
|---|---:|---:|---:|---:|---|
| Bậc 1, được chọn | 27 | 4,01 | 2,03 | 0,747 | 3,76 · 1,90 · 0,805 |
| Bậc 2 | 33 | 4,01 | 2,03 | 0,746 | 3,89 · 1,93 · 0,791 |
| Bậc 3 | 43 | 4,31 | 2,07 | 0,707 | 3,80 · 1,91 · 0,801 |

- So với bậc 1, RMSE của bậc 3 cao hơn 0,30 tỷ, sai số chuẩn của mức chênh là 0,38 tỷ.
- Khoảng tin cậy 95% trên tập kiểm tra của mô hình được chọn: RMSE 3,16–4,40, MAE 1,74–2,08, R² 0,739–0,856, sai số phần trăm 17,1–19,1%.
- Ridge: `alpha` tốt nhất là 0,001, giá trị nhỏ nhất trong lưới, RMSE kiểm tra chéo bằng hồi quy thường tới hai chữ số thập phân. Nêu bằng một câu, không thêm bảng.
- Đối chiếu thuật toán khác, cùng 5 biến, RMSE kiểm tra chéo: Gradient Boosting 4,41, Random Forest 4,97, KNN 5,27, cây quyết định 5,70 tỷ. Sai số phần trăm của Gradient Boosting là 18,4%, thấp hơn 19,4% của mô hình chính. Viết hai câu, còn chỗ thì thêm hình `07-thuat-toan`.
- Khi tăng tới bậc 6, RMSE trung vị trên phần đã học giảm từ 4,00 xuống 3,79 tỷ, trên phần giữ ra tăng từ 4,09 lên 13,09 tỷ. Còn chỗ thì thêm hình `07-bac-rmse`.
- [CẦN NHẬN ĐỊNH: chọn bậc nào làm mô hình chính, và vì sao?] · hình không có, dùng Bảng 4 · số liệu `05-chon-bien.thu_tren_bo_da_chon`

**Bảng 5. Mô hình một biến và mô hình 5 biến**, đặt riêng, vì hai mô hình khác biến đầu vào nên chỉ đo lợi ích của việc thêm biến, không so thuật toán

| Mô hình trên log giá | RMSE kiểm tra chéo | R² kiểm tra chéo |
|---|---:|---:|
| Chỉ diện tích đất | 6,80 | 0,270 |
| 5 biến | 4,01 | 0,747 |

### 5.5. Phần dư và hạn chế

**Hình 9. Phần dư của mô hình chính trên tập kiểm tra**

- Dùng hình `07-residual-kiem-tra`, 1.328 tin, 16 tin ngoài khung.
- Sai số phần trăm trung vị theo nhóm giá dự đoán: dưới 3 tỷ 24,8%, 3–5 tỷ 17,2%, 5–8 tỷ 15,8%, 8–15 tỷ 18,8%, từ 15 tỷ 22,3%.
- [CẦN NHẬN ĐỊNH: phần dư loe ra hay giữ đều khi giá dự đoán tăng, mô hình sai nhiều ở nhóm giá nào?] · hình `07-residual-kiem-tra` · số liệu `07-danh-gia.sai_so_theo_nhom_gia`

Các hạn chế, viết thành đoạn:

1. Dữ liệu là giá rao, không phải giá giao dịch.
2. Số tầng trống 26,9% và được điền bằng trung vị.
3. Trong 82 tin Củ Chi có 37 tin cùng một khuôn: 2 phòng ngủ, giá 0,7–1,2 tỷ, đất 80–150 m², 34 tin do môi giới đăng. Chưa xác định được là giá thật, tin mồi hay lỗi nhập. Các tin này được giữ vì quy tắc làm sạch không dùng giá để loại tin, nên hệ số của Củ Chi không đại diện cho cả huyện.
4. Diện tích sử dụng do người đăng ghi theo hai cách khác nhau, có tin ghi diện tích đất, có tin ghi tổng diện tích sàn.
5. Dữ liệu thu trong một buổi tối, không cho biết giá thay đổi theo thời gian.

### 5.6. Phần mở rộng: bên trong cột quận có gì · tùy chọn

Chưa tính vào 8,25 trang. Thêm cả 5.6 và 5.7 thì khoảng 9,15 trang. Mô hình chính không đổi.

**Hình 10. Giá trên m² và số điểm tiện ích trong 1 km quanh nhà**, `09-ban-do-mat-do`. Dưới hình ghi “© OpenStreetMap contributors”.

**Bảng 6. Sai số khi bỏ cột quận và thay bằng thông tin vị trí khác**, kiểm tra chéo trên 3.094 tin có tọa độ

| Mô hình | Số cột | RMSE (tỷ) | R² |
|---|---:|---:|---:|
| 5 biến | 27 | 4,04 | 0,742 |
| Bỏ quận | 6 | 5,45 | 0,534 |
| Bỏ quận, thêm khoảng cách tới trung tâm | 7 | 4,34 | 0,702 |
| Bỏ quận, thêm 16 cột tiện ích | 22 | 4,16 | 0,727 |
| 5 biến, thêm 16 cột tiện ích | 43 | 3,97 | 0,751 |

- [CẦN NHẬN ĐỊNH: vùng giá cao và vùng nhiều tiện ích trùng nhau tới mức nào, chỗ nào lệch?] · hình `09-ban-do-mat-do`
- [CẦN NHẬN ĐỊNH: Bảng 6 cho biết gì về thông tin mà tên quận mang theo?] · hình `09-thay-quan` · số liệu `09-tien-ich.so_sanh_mo_hinh`

Phải nói rõ ba giới hạn: OpenStreetMap do cộng đồng đóng góp nên có chỗ thiếu; tiện ích tập trung gần trung tâm nên không kết luận được tiện ích làm giá tăng; khoảng cách là đường chim bay, tính từ tọa độ đã làm tròn khoảng 100 m.

Nếu dùng phần này, mục 2.1 thêm một câu: “Nhóm lấy thêm 6.119 điểm tiện ích tại TP.HCM và vùng giáp ranh từ OpenStreetMap [6] ngày 24/12/2026, gồm trường học, đại học, bệnh viện, chợ và siêu thị, trung tâm thương mại, cửa hàng tiện lợi, công viên và ga metro.”

**Nguồn số liệu**: `09-tien-ich.so_sanh_mo_hinh`, `09-tien-ich.so_diem_osm`.

### 5.7. Phần mở rộng: độ rộng hẻm · tùy chọn

**Hình 11. Giá rao so với giá dự đoán theo độ rộng hẻm**, `10-gia-theo-do-rong`

Các ý theo thứ tự:

1. Trang tin không có ô khai độ rộng hẻm, nhưng người đăng hay ghi trong mô tả. Ngày 24/12/2026, nhóm gọi lại danh sách tin và rút con số này bằng quy tắc tìm chữ. Mô tả không được lưu.
2. 3.100 trên 4.425 tin còn hiển thị, 974 tin có ghi độ rộng. Đọc lại 40 đoạn chọn ngẫu nhiên, cả 40 đúng con số.
3. Nhà hẻm, tập xây dựng: tỉ số giá rao trên giá dự đoán là 1,03 ở hẻm dưới 3 m, 1,01 ở hẻm 3 đến dưới 5 m, 1,08 ở hẻm 5 đến dưới 8 m, 1,24 ở hẻm từ 8 m. Tin không ghi là 1,01.
4. Chỉ xét 697 tin có ghi, thêm độ rộng thì RMSE giảm từ 3,16 xuống 2,97 tỷ, R² tăng từ 0,615 lên 0,654.

- [CẦN NHẬN ĐỊNH: giá rao so với giá dự đoán đổi thế nào khi hẻm rộng dần, và điều đó nói gì về thông tin mô hình còn thiếu?] · hình `10-gia-theo-do-rong` · số liệu `10-do-rong-hem.ti_so_gia`

Phải nói rõ ba giới hạn: người đăng tự ghi, và tin có ghi khác tin không ghi ở tỉ lệ nhà hẻm, tỉ lệ môi giới; hai nhóm đầu và cuối chỉ có 26 và 50 tin; mức giảm RMSE 0,20 tỷ có sai số chuẩn 0,12 tỷ nên chưa chắc chắn.

**Nguồn số liệu**: `10-do-rong-hem.tong_do_phu`, `ti_so_gia`, `so_sanh_mo_hinh`.

## 6. KẾT LUẬN · 0,5 trang

Khoảng 10 dòng, một hoặc hai đoạn.

1. Nhắc lại mục tiêu và cách làm trong hai câu.
2. Kết quả nổi bật nhất: với một tin chưa thấy, mô hình thường sai khoảng 18,1%, R² là 0,805.
3. [CẦN NHẬN ĐỊNH: yếu tố nào ảnh hưởng tới giá rao nhiều nhất theo kết quả của đồ án?] · hình `05-them-bien`, `06-he-so-quan` · số liệu `05-chon-bien.them_dan_bien`, `06-mo-hinh.doc_he_so`
4. [CẦN NHẬN ĐỊNH: người bán hoặc người mua dùng được kết quả này vào việc gì, và không nên dùng vào việc gì?] · hình không có · số liệu Bảng 4 và phần hạn chế

Không viết danh sách việc sẽ làm tiếp.

## TÀI LIỆU THAM KHẢO

Theo đúng style của mẫu. Đánh số theo thứ tự xuất hiện trong bài.

| Số | Mục ghi trong báo cáo | Tình trạng |
|---:|---|---|
| [1] | Mua bán nhà đất – Nhà Tốt. Link: https://www.nhatot.com (Ngày truy cập: 15/12/2026) | **Chưa kiểm**: trang chặn công cụ đọc tự động. Mở bằng trình duyệt, chép đúng tên tiêu đề trang |
| [2] | Thỏa thuận cung cấp và sử dụng dịch vụ Mạng xã hội Chotot.com. Link: https://trogiup.chotot.com/nguoi-ban/thoa-thuan-cung-cap-va-su-dung-dich-vu-mang-xa-hoi-chotot-com/ (Ngày truy cập: 23/12/2026) | Đã mở, tên khớp. Chỉ ghi nếu mục 2.1 có trích |
| [3] | F. Pedregosa, G. Varoquaux, A. Gramfort, V. Michel, B. Thirion, O. Grisel, M. Blondel, P. Prettenhofer, R. Weiss, V. Dubourg, J. Vanderplas, A. Passos, D. Cournapeau, M. Brucher, M. Perrot, E. Duchesnay, Scikit-learn: Machine Learning in Python, 2011. | Đã kiểm ở trang giới thiệu của scikit-learn. Mẫu ghi “Họ và tên”, cần đổi tên viết tắt thành tên đầy đủ nếu giảng viên yêu cầu |
| [4] | [Họ tên giảng viên], Bài giảng môn Phân tích và trực quan dữ liệu, [năm]. | **Chưa kiểm**: tên bài giảng, năm. Hỏi giảng viên có muốn ghi bài giảng vào danh mục không |
| [5] | C. Nadeau, Y. Bengio, Inference for the Generalization Error, 2003. | **Chưa kiểm**. Chỉ ghi nếu báo cáo giữ câu về sai số chuẩn của mức chênh RMSE |
| [6] | OpenStreetMap contributors, OpenStreetMap. Link: https://www.openstreetmap.org/copyright (Ngày truy cập: 24/12/2026) | Chỉ ghi nếu dùng mục 5.6. Giấy phép ODbL yêu cầu ghi nguồn |

Không dùng blog, Wikipedia, mạng xã hội, YouTube.

## PHỤ LỤC PHÂN CÔNG NHIỆM VỤ

| STT | Thành viên | Nhiệm vụ |
|---:|---|---|
| 1 | [Họ tên 1] | [Từng việc cụ thể] |
| 2 | [Họ tên 2] | [Từng việc cụ thể] |

Các việc để chia: thu thập, đối chiếu tin gốc, làm sạch, thăm dò, chọn biến, xây mô hình, đánh giá, demo, viết báo cáo, làm slide, quay và dựng video. Ghi đúng việc mỗi người đã làm.

## PHỤ LỤC TỪ ĐIỂN DỮ LIỆU

Đủ 45 cột từ `du-lieu/tu-dien-du-lieu.csv`, năm cột như Bảng 1. Nếu cần trình bày code thì thêm một phụ lục code, không đưa vào thân bài.

---

## Các khoản trừ điểm và cách tránh

| Khoản trừ | Mức | Cách tránh |
|---|---|---|
| Không dùng đúng file mẫu | −2 | Chép file mẫu rồi viết vào, dùng style có sẵn, không dựng file mới |
| Vi phạm một điều “không nên làm” | −0,5 mỗi lần | Các dòng dưới |
| · Bìa ghi giảng viên hướng dẫn | | Bìa chỉ có tên đề tài, nhóm, bảng sinh viên, tháng năm |
| · Đổi tên tiêu đề GIỚI THIỆU, gạch đầu dòng trong phần này | | Giữ tiêu đề, viết đúng hai đoạn văn |
| · Dùng lại hình quy trình của mẫu | | Hình 1 nhóm tự vẽ, theo đúng các bước ở mục 3.1 |
| · Có lời cảm ơn, tóm tắt, mục lục | | Dàn ý không có ba phần này. Xóa mục lục tự sinh nếu có |
| · Trình bày code trong thân bài | | Tên cột viết trong bảng thì được, không dán đoạn code. Code ở phụ lục |
| · Tham khảo blog, Wikipedia, mạng xã hội | | Danh mục chỉ có trang nguồn dữ liệu, bài báo, bài giảng |
| · Nén sản phẩm, nộp toàn bộ bằng link | | Nộp file rời. Chỉ dùng link cho file trên 60 MB |
| Sai style tài liệu tham khảo | −1 | Theo bảng ở mục Tài liệu tham khảo, không dùng IEEE |
| Không làm rõ nguồn gốc đề tài, bộ dữ liệu | Có trừ, mẫu không ghi mức | Đoạn 2 của Giới thiệu, nhắc lại ở 2.1. Còn chờ nhóm xác nhận việc dùng cho môn khác |
| Chép trên Internet | 0 điểm cả bài | Tự viết toàn bộ, ý lấy từ nguồn nào thì ghi số nguồn đó |
| Quá 10 trang hoặc dưới 5 trang | Mẫu không ghi mức | Dự kiến 8,25 trang. Quá thì bỏ Bảng 5 trước, rồi chuyển Hình 4 xuống phụ lục |
