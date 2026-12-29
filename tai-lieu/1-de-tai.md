# 1. Đề tài và cách làm

Đọc xong file này, ông trả lời được ba câu: đồ án giải bài toán gì, từng bước làm thế nào, và vì sao chọn cách đó. Khái niệm nào quên thì tra ở [file 2](2-on-lai-kien-thuc.md).

## 1. Bài toán

- **Tên đề tài tạm**: “Phân tích dự đoán giá rao bán nhà ở tại TP.HCM bằng scikit-learn”. Buổi 10 thầy hướng dẫn đặt tên rồi mới chốt.
- **Cần dự đoán**: giá rao bán, tính bằng đồng.
- **Phạm vi**: nhà mặt phố, nhà ngõ hẻm, nhà phố liền kề, biệt thự. Không gồm căn hộ và đất nền.
- **Loại bài toán**: hồi quy, vì thứ cần dự đoán là một con số liên tục.

Thầy cho hai định hướng: dùng bộ dữ liệu có sẵn, hoặc tự xây bộ dữ liệu. Nhóm chọn **tự xây**, vì thầy nói các nhóm đạt từ 9 điểm thường có bộ dữ liệu riêng.

## 2. Dữ liệu

### Thu thế nào

- **Nguồn**: tin đăng trên Nhà Tốt, chuyên trang nhà đất của Chợ Tốt. Trang có API công khai, tức địa chỉ để chương trình gọi vào lấy dữ liệu tin đăng mà không cần đăng nhập.
- **Thời điểm**: tối 15/12/2026, từ 21:50 tới 22:11. Tổng 325 lần gọi, hai lần cách nhau ít nhất 3 giây, có nhật ký từng lần ở `du-lieu/nhat-ky-request.csv`.
- **Hai pha**: thu thử 104 tin để xem tỉ lệ ô trống, tin trùng, giá không hợp lệ. Đạt rồi mới thu đủ.
- **Cách lấy mẫu**: lúc đó TP.HCM có 17.332 tin đang rao. Nhóm lấy 4.569 tin, chia cho từng quận theo tỉ lệ số tin của quận. Trong mỗi quận, danh sách chia thành các khoảng đều nhau, mỗi khoảng lấy một trang ở giữa. Trang web xếp theo thời điểm đẩy tin, nên nếu chỉ lấy vài trang đầu thì mẫu toàn tin mới.
- **Lần đầu lấy mẫu bị lệch**: phần cuối danh sách có rất ít tin. Nhóm sửa cách chọn trang rồi thu lại.
- **Không lưu** tên, số điện thoại, ảnh, số nhà của người đăng. Tọa độ làm tròn khoảng 100 m.

### Vì sao chỉ phân tích TP.HCM

Nhóm có thu cả Hà Nội, 2.018 tin, nhưng tin Hà Nội trống nhiều hơn hẳn:

| Cột | TP.HCM trống | Hà Nội trống |
|---|---:|---:|
| Số phòng ngủ | 0,8% | 37,5% |
| Chiều dài | 25,7% | 86,8% |
| Phòng vệ sinh | 31,9% | 77,1% |

Báo cáo sẽ kể đúng như vậy: thu cả hai nơi rồi thu hẹp phạm vi.

### Dữ liệu có đúng với tin gốc không

Bốn ngày sau khi thu, nhóm chọn ngẫu nhiên 40 tin, mở lại trang gốc và so chín thông tin: giá, diện tích đất, ngang, dài, số tầng, phòng ngủ, phòng vệ sinh, giấy tờ, loại hình.

- Riêng TP.HCM có 28 tin, 26 tin còn hiển thị, **khớp 202/202 ô**.
- Cả mẫu khớp 251/252 ô. Ô lệch là một tin Hà Nội đã giảm giá sau ngày thu.
- Phần lớn tin được mở bằng Chrome thường do script điều khiển, nghỉ 5–8 giây giữa các trang. Trình duyệt tự động gặp trang xác minh nên nhóm dừng cách đó. Có một tin chép tay.

Bước này chỉ chứng minh dữ liệu **giống tin đăng**, không chứng minh người đăng khai đúng. Kết quả ở [ty-le-khop.md](../du-lieu/doi-chieu/ty-le-khop.md).

### Vài cột dễ hiểu nhầm

Mỗi dòng là một tin rao. Giải thích đủ 45 cột ở [từ điển dữ liệu](../du-lieu/tu-dien-du-lieu.md). Mấy chỗ cần nhớ:

- `bedrooms` = 11 nghĩa là “nhiều hơn 10 phòng”, `toilets` = 7 nghĩa là “nhiều hơn 6 phòng”.
- `land_area_m2` là diện tích đất. `living_area_m2` là diện tích sử dụng, người đăng khai theo hai kiểu: có tin ghi bằng diện tích đất, có tin ghi tổng diện tích sàn.
- `is_main_street` **không** có nghĩa là nhà mặt tiền. Trang tin không giải thích cột này nên nhóm không dùng.
- `price_per_m2_million` và `original_price_vnd` tính từ giá hoặc chứa giá. Đưa vào mô hình thì chẳng khác nào cho xem trước đáp án, gọi là **rò rỉ biến mục tiêu**. Hai cột này chỉ để thăm dò.

## 3. Làm sạch, notebook 01

| Bước | Bỏ | Sửa | Còn lại |
|---|---:|---:|---:|
| Dữ liệu thu về | | | 6.587 |
| 1. Giữ tin tại TP.HCM | 2.018 | | 4.569 |
| 2. Bỏ tin bị trang gắn cờ giá không hợp lệ | 48 | | 4.521 |
| 3. Thống nhất cách ghi, như “Phạm Hùng” thành “Đường Phạm Hùng” | | 1.053 | 4.521 |
| 4. Kiểm tra kích thước | | 82 | 4.521 |
| 5. Bỏ tin gần trùng | 63 | | 4.458 |
| 6. Bỏ tin ngoài 0,5–100 tỷ hoặc ngoài 10–1.000 m² | 33 | | 4.425 |
| 7. Để trống tọa độ nằm ngoài TP.HCM | | 2 | 4.425 |

Bốn quyết định hay bị hỏi:

**Tìm lỗi kích thước mà không nhìn vào giá.** Ngang × dài phải gần bằng diện tích đất. Nhóm lấy ngang × dài chia cho diện tích, ra ngoài khoảng 0,5–2 thì xem lại.

- Ví dụ thật: một tin ở Quận 10 ghi ngang 4,4 m, dài 15 m, diện tích 15 m². Người đăng đã ghi chiều dài vào ô diện tích, nên sửa thành 4,4 × 15 = 66 m². Có 20 tin như vậy.
- 12 tin trống diện tích cũng được điền bằng ngang × dài.
- 29 tin mâu thuẫn mà không rõ ô nào sai thì để trống ngang và dài, không bỏ tin.
- Lý do không dùng giá: giá là thứ cần dự đoán. Thấy giá lạ rồi đi sửa diện tích thì diện tích đã mang sẵn thông tin của giá, sai số mô hình sẽ đẹp hơn thực tế.

**Sửa trước, bỏ trùng sau.** Hai tin giống nhau nhưng một tin ghi “Bùi Văn Ba”, tin kia ghi “Đường Bùi Văn Ba” thì phải sửa tên đường xong mới thấy là trùng. Hai tin được coi là trùng khi giống nhau cả phường, đường, giá, diện tích, số phòng ngủ. Giữ tin làm mới gần nhất.

**Ngưỡng 0,5–100 tỷ là khai báo phạm vi**, không phải sửa dữ liệu theo giá. Mô hình chỉ dành cho nhà trong khoảng này.

**Giữ lại cụm tin giá thấp ở Củ Chi.** Trong 82 tin Củ Chi có 37 tin cùng một khuôn: 2 phòng ngủ, giá 0,7–1,2 tỷ, đất 80–150 m², 34 tin do môi giới đăng. Nhóm chưa biết đây là giá thật, tin mồi hay lỗi nhập. Vẫn giữ, vì chỉ có giá mới cho thấy các tin này lạ, mà nhóm không loại tin theo giá để kết quả đẹp hơn.

Ô trống để nguyên ở bước này. Điền ô trống là việc của mô hình.

## 4. Thăm dò, notebook 02 tới 04

| Notebook | Xem gì | Cách làm |
|---|---|---|
| 02 | Từng cột một: giá trị rải ra sao, trống bao nhiêu | Đường mật độ, box plot, biểu đồ cột, bản đồ |
| 03 | Từng biến số đi cùng giá thế nào | Heatmap, regplot, hệ số Pearson, p-value |
| 04 | Giá khác nhau giữa các nhóm ra sao | Box plot, pivot, ANOVA, η², hàm tự chọn biến |

Hàm chọn biến dùng tiêu chí đã học: trị tuyệt đối của r trên 0,3, hoặc p-value của ANOVA dưới 0,05.

Kết quả rút ra từ các hình này là phần nhận định, hai người tự viết, xem [file 4](4-viec-can-lam.md).

## 5. Chọn dạng biến và chọn biến, notebook 05

### Để riêng 30% số tin

Trước khi chọn gì, 4.425 tin được chia ngẫu nhiên bằng `random_state = 42`:

- **Tập xây dựng**, 3.097 tin: dùng để chọn biến, chọn mô hình.
- **Tập kiểm tra**, 1.328 tin: cất đi, chỉ mở một lần ở cuối.

Mọi lựa chọn đều dựa trên **kiểm tra chéo** trong tập xây dựng: chia 5 phần, lặp 3 lần, được 15 lần đo rồi lấy trung bình. Trên lớp gọi là kiểm chứng chéo.

### Vì sao lấy log cả giá lẫn diện tích

![Sai số theo dạng của giá và diện tích](../phan-tich/hinh/05-dang-bien.png)

| Cách ghép, 13 biến, bậc 1 | RMSE (tỷ) | Giá dự đoán âm mỗi lần đo |
|---|---:|---:|
| Giá, diện tích | 5,23 | 18,7 |
| Giá, log diện tích | 5,14 | 39,3 |
| Log giá, diện tích | 6,06 | 0 |
| **Log giá, log diện tích** | **4,12** | 0 |

Lấy log cả hai thì sai số thấp nhất và không còn giá âm. Chỉ lấy log giá thì lại tệ nhất trong bốn cách.

### Vì sao 5 biến

Có 15 biến đạt tiêu chí trên tập xây dựng. Hai biến bị loại vì trống hơn một nửa là diện tích sử dụng và nội thất, còn 13 ứng viên. Sau đó thêm dần từng biến, mỗi vòng giữ biến làm sai số giảm nhiều nhất, dừng khi giảm chưa tới 1%.

| Vòng | Thêm biến | RMSE (tỷ) | Giảm |
|---:|---|---:|---:|
| 1 | Diện tích đất | 6,80 | |
| 2 | Quận, huyện | 5,11 | 24,8% |
| 3 | Loại hình nhà | 4,57 | 10,7% |
| 4 | Số tầng | 4,07 | 10,8% |
| 5 | Số phòng ngủ | 4,01 | 1,6% |
| 6 | Số đặc điểm được ghi | 4,00 | 0,3%, dừng |

- Mốc 1% là quy ước nhóm tự đặt. Đặt 2% thì còn 4 biến.
- Dùng đủ 13 biến thì RMSE là 4,12, cao hơn khi dùng 5 biến.
- “Số đặc điểm được ghi” là số đặc điểm người đăng đánh dấu trên tin, như hẻm xe hơi, nhà nở hậu.
- Biến không được chọn không có nghĩa là không liên quan tới giá. Nó chỉ không giúp thêm nhiều khi đã có năm biến kia.

### Các lựa chọn còn lại

| Đã thử | RMSE so với mô hình đã chọn | Quyết định |
|---|---|---|
| Bậc 2 | Gần như bằng | Giữ bậc 1 cho đơn giản |
| Bậc 3 | Cao hơn 0,30 tỷ | Giữ bậc 1. Mức chênh này dao động lớn, sai số chuẩn 0,38 tỷ |
| Điền ô trống bằng trung bình, hoặc bằng KNN, tức trung bình của 10 tin giống nhất | Gần như bằng | Dùng trung vị |
| Thêm phường | Thấp hơn 0,09 tỷ | Vẫn dùng quận, vì thêm phường thì từ 27 lên 99 cột, khó giải thích |
| Bỏ quận | Cao hơn 1,40 tỷ | Giữ quận |

## 6. Mô hình, notebook 06

Mô hình là hồi quy tuyến tính trên thang log. Dữ liệu đi qua một Pipeline: điền ô trống bằng trung vị, lấy log diện tích, chuẩn hóa z-score, one-hot cho quận và loại hình, rồi hồi quy. Năm biến thành **27 cột**: 3 cột số, 3 cột loại hình, 21 cột quận.

Cộng trên thang log là nhân trên thang giá, nên mỗi hệ số đọc được thành phần trăm, khi các thông tin khác giữ nguyên:

| Đổi | Giá dự đoán |
|---|---:|
| Diện tích đất tăng 10% | +7,3% |
| Diện tích đất gấp đôi | +66,7% |
| Thêm một tầng | +9,0% |
| Thêm một phòng ngủ | +5,3% |
| Nhà mặt phố so với nhà ngõ hẻm | gấp 1,37 lần |
| Nhà phố liền kề so với nhà ngõ hẻm | gấp 1,26 lần |
| Biệt thự so với nhà ngõ hẻm | gấp 1,67 lần |

**Căn nhà ví dụ** dùng xuyên suốt bài thuyết trình: nhà ngõ hẻm ở Bình Tân, 56 m², 3 tầng, 3 phòng ngủ, giá dự đoán **4,66 tỷ**. Diện tích, số tầng, số phòng ngủ là trung vị của tập xây dựng. Bình Tân và nhà ngõ hẻm là hai nhóm nhiều tin nhất.

Hình [06-he-so-quan](../phan-tich/hinh/06-he-so-quan.png) cho biết cùng căn nhà đó dời sang quận khác thì giá dự đoán gấp mấy lần Bình Tân. Quận 1 gấp 2,28 lần, Quận 10 gấp 1,89 lần. Củ Chi bằng 0,16 lần, nhưng con số này bị kéo xuống bởi cụm 37 tin ở mục 3, nên đừng dùng làm ví dụ.

## 7. Đánh giá, notebook 07

### Vì sao bậc 1

![Sai số theo bậc](../phan-tich/hinh/07-bac-rmse.png)

Giữ nguyên 5 biến, tăng dần bậc. Đường cam là sai số trên tin mô hình đã học, đường xanh là trên tin chưa thấy. Tới bậc 6, đường cam giảm từ 4,00 xuống 3,79 tỷ, đường xanh tăng từ 4,09 lên 13,09 tỷ.

Hình này dùng **trung vị** của 15 lần đo nên bậc 1 là 4,09, còn các bảng khác dùng **trung bình** nên là 4,01.

Quy tắc chọn được đặt ra trước khi mở tập kiểm tra: mô hình nào có RMSE chênh so với mức thấp nhất không quá một sai số chuẩn thì coi là ngang nhau, trong nhóm đó lấy mô hình ít cột nhất.

### Kết quả trên tập kiểm tra

| Cùng 5 biến, log giá | RMSE kiểm tra chéo | RMSE tập kiểm tra | R² tập kiểm tra |
|---|---:|---:|---:|
| **Bậc 1, được chọn** | 4,01 | **3,76** | **0,805** |
| Bậc 2 | 4,01 | 3,89 | 0,791 |
| Bậc 3 | 4,31 | 3,80 | 0,801 |

- Sai số phần trăm điển hình 18,1%. Có 28,8% số tin sai trong 10%, 55,0% sai trong 20%, 73,4% sai trong 30%.
- Khoảng tin cậy 95% của RMSE là 3,16–4,40 tỷ, hiểu là RMSE thật nhiều khả năng nằm trong khoảng này. Mức 4,01 lúc kiểm tra chéo cũng nằm trong đó.
- **Tập kiểm tra đã mở nên không đổi mô hình theo số của tập này nữa.** Muốn thử thêm gì thì so bằng kiểm tra chéo.

### Đã thử thuật toán khác

Cùng 5 biến, cùng 15 lần đo:

| Thuật toán | Cách dự đoán | RMSE kiểm tra chéo (tỷ) |
|---|---|---:|
| **Hồi quy tuyến tính** | Cộng phần đóng góp của từng biến | **4,01** |
| Gradient Boosting | Nhiều cây nối nhau, cây sau sửa sai số của các cây trước | 4,41 |
| Random Forest | 200 cây học trên các mẫu khác nhau rồi lấy trung bình | 4,97 |
| KNN | Lấy trung bình giá của 5 tin giống nhất | 5,27 |
| Cây quyết định | Chuỗi câu hỏi có hoặc không do máy tự tìm | 5,70 |

- Tính theo phần trăm thì Gradient Boosting nhỉnh hơn, 18,4% so với 19,4%. Bị hỏi thì nói thật cả điều này.
- Ridge với 13 mức `alpha`, ba bậc, tìm bằng Grid Search: mức tốt nhất là 0,001, gần như không phạt, RMSE vẫn 4,01.

## 8. Demo và phần mở rộng

- **Notebook 08, demo**: dự đoán căn nhà ví dụ, dời sang Quận 10 thành 8,80 tỷ, thêm một tầng thành 9,59 tỷ. Sau đó thử ba tin thật và một ca mô hình sai nhiều.
- **Notebook 09, tiện ích quanh nhà**: lấy 6.119 điểm từ OpenStreetMap như trường học, bệnh viện, chợ, công viên. Bỏ quận khỏi mô hình thì RMSE tăng từ 4,04 lên 5,45 tỷ, thay quận bằng các cột tiện ích thì còn 4,16 tỷ. Các số này tính trên 3.094 tin có tọa độ. Hình dùng dữ liệu này phải ghi “© OpenStreetMap contributors”.
- **Notebook 10, độ rộng hẻm**: rút con số từ mô tả của tin, được 974 tin. Hẻm từ 8 m trở lên có giá rao điển hình gấp 1,24 lần giá dự đoán, tính trên 50 tin.

Hai notebook 09, 10 không ảnh hưởng tới mô hình chính, đang để làm slide dự phòng khi hỏi đáp.

## 9. Hạn chế phải nói thẳng

1. Đây là **giá rao**, không phải giá đã giao dịch.
2. Dữ liệu thu trong một buổi tối, trên một trang. Không cho biết giá thay đổi theo thời gian, không đại diện cho mọi căn nhà ở TP.HCM.
3. Số tầng trống ở 26,9% số tin và được điền 3 tầng, nên con số +9,0% mỗi tầng phụ thuộc vào cách điền.
4. Mô hình không biết độ rộng hẻm, tuổi nhà, vị trí cụ thể.
5. Hệ số **không phải nhân quả**. +9,0% là chênh lệch giữa các tin rao, không phải mức lời khi xây thêm một tầng.
6. Cụm tin Củ Chi chưa kiểm chứng được.

## 10. Câu hỏi dễ bị hỏi

Che cột phải rồi tự trả lời. Từng slide trong [kịch bản](../thuyet-trinh/kich-ban.md) còn có thêm câu hỏi riêng.

| Câu hỏi | Ý chính |
|---|---|
| Lấy dữ liệu như vậy có được phép không? | Chỉ đọc tin công khai, gọi thưa, dùng cho học tập, không lưu thông tin cá nhân. Thỏa thuận sử dụng của Chợ Tốt cấm làm quá tải hệ thống và dùng cho mục đích thương mại, không có câu nào cấm thu tự động. `robots.txt`, file trang web dùng để báo máy quét được vào đâu, có chặn các trang danh sách có bộ lọc, nhóm không quét các trang đó mà gọi API |
| Vì sao không lấy hết 17.332 tin? | Để không gọi máy chủ quá nhiều. Mẫu chia theo số tin của từng quận nên vẫn giữ tỉ lệ |
| Vì sao lấy log? | Giá lệch phải mạnh, độ lệch 4,70, lấy log còn 0,05. Giá nhà chênh nhau theo số lần. RMSE giảm từ 5,23 xuống 4,12 tỷ |
| Diện tích sử dụng tương quan với giá cao nhất, r = 0,71, sao lại bỏ? | Trống 50,8% trong tập xây dựng, nếu dùng thì hơn nửa là số tự điền. Người đăng còn khai theo hai cách khác nhau |
| Vì sao không dùng giá trên m²? | Nó tính từ chính giá, dùng làm đầu vào là rò rỉ |
| Tập kiểm tra có bị lộ chỗ nào không? | Chọn biến, chọn mô hình chỉ dùng tập xây dựng. Phần thăm dò vẽ trên cả 4.425 tin nhưng không dùng để chọn |
| Sao tập kiểm tra lại đẹp hơn kiểm tra chéo? | Một lần chia có phần may rủi. Khoảng tin cậy 3,16–4,40 chứa cả 4,01 |
| Có tin nào nằm ở cả hai tập không? | Tin trùng đã bỏ lúc làm sạch. Còn 69 tin gần giống, bỏ ra thì sai số là 18,3%, gần như không đổi |
| Củ Chi sao thấp vậy? | 37 trong 82 tin là một cụm cùng khuôn giá thấp, chưa xác minh được. Không đọc con số này là mức giá của cả huyện |
| Dùng cho tỉnh khác, năm sau được không? | Không có cơ sở. Dữ liệu chỉ là tin tại TP.HCM ngày 15/12/2026 |
