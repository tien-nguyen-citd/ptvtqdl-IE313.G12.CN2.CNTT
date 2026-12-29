# Kịch bản thuyết trình đồ án

**Bản nháp, viết trước buổi 10.** Buổi 10 hướng dẫn khác chỗ nào thì sửa theo.

## Tên đề tài

| Phương án | Tên | Ghép từ |
|---|---|---|
| **1, chọn** | **Phân tích dự đoán giá rao bán nhà ở tại TP.HCM bằng scikit-learn** | Phân tích dự đoán + scikit-learn + giá rao bán nhà ở TP.HCM |
| 2 | Dự đoán giá rao bán nhà ở tại TP.HCM bằng hồi quy tuyến tính | Dự đoán + hồi quy tuyến tính + giá rao bán nhà ở TP.HCM |
| 3 | Xây dựng mô hình hồi quy dự đoán giá nhà ở từ tin rao trên Nhà Tốt | Xây dựng + mô hình hồi quy + tin rao trên Nhà Tốt |

Chọn phương án 1 vì tên vẫn đúng khi bước đánh giá có thêm mô hình khác hồi quy tuyến tính. Chữ “giá rao bán” phải giữ trong tên, vì dữ liệu là giá người bán đưa ra, không phải giá đã giao dịch.

## Cách đọc file này

- **Đủ**: đọc theo là trình bày được. **Cần nhận định**: người trình bày tự xem hình rồi viết câu trả lời vào chỗ trống.
- Câu trả lời cho mỗi chỗ `[CẦN NHẬN ĐỊNH: …]` nên dài 1–2 câu, khoảng 20 từ. Thời lượng ở bảng dưới đã chừa sẵn phần này.
- Lời nói là để tập, không phải để đọc nguyên văn khi quay.
- Hình của slide 6, 8–15 nằm ở `thuyet-trinh/hinh/`, trong file này ghi gọn là `hinh/`. Mã hình không kèm đường dẫn mà không có bản slide, như `05-dang-bien`, thì lấy ở `phan-tich/hinh/`.

## Tổng quan

| # | Phần | Tiêu đề trên slide | Giây | Hình | Trạng thái |
|---:|---|---|---:|---|---|
| 1 | Bìa | Tên đề tài | 10 | | Chờ thông tin nhóm |
| 2 | Giới thiệu nhóm | Nhóm thực hiện | 10 | Ảnh thành viên | Chờ thông tin nhóm |
| 3 | Giới thiệu | Căn nhà này rao bao nhiêu là hợp lý? | 45 | | Đủ, cần xác nhận cam kết |
| 4 | Dữ liệu 1/2 | Dữ liệu nhóm tự thu trên Nhà Tốt | 55 | | Đủ |
| 5 | Dữ liệu 2/2 | Số liệu có đúng với tin gốc không? | 40 | | Đủ |
| 6 | Nội dung 1/10 | Quy trình thực hiện | 30 | `quy-trinh` | Đủ |
| 7 | Nội dung 2/10 | Nhà ngang 4,4 m, dài 15 m, sao chỉ có 15 m²? | 55 | | Đủ |
| 8 | Nội dung 3/10 | Phân phối giá rao bán | 25 | `02-pp-price_vnd` | Cần nhận định |
| 9 | Nội dung 4/10 | Cũng những tin đó, trên thang log | 50 | `02-pp-log_gia` | Cần nhận định |
| 10 | Nội dung 5/10 | Giá theo loại hình nhà | 40 | `04-box-house_type` | Cần nhận định |
| 11 | Nội dung 6/10 | Từ 13 biến xuống 5 biến | 45 | `05-them-bien` | Cần nhận định |
| 12 | Nội dung 7/10 | Đổi một biến, giá dự đoán đổi bao nhiêu? | 40 | `06-he-so-bien-so` | Cần nhận định |
| 13 | Nội dung 8/10 | Cùng căn nhà, dời sang quận khác | 35 | `06-he-so-quan` | Cần nhận định |
| 14 | Nội dung 9/10 | Thêm bậc có giảm sai số không? | 35 | `07-bac-rmse` | Cần nhận định |
| 15 | Nội dung 10/10 | Mô hình sai ở đâu? | 25 | `07-residual-kiem-tra` | Cần nhận định |
| 16 | Kết quả 1/2 | Kết quả trên 1.328 tin để riêng | 25 | | Cần nhận định |
| 17 | Kết quả 2/2 | Hạn chế | 35 | | Cần nhận định |
| | | **Tổng thuyết trình** | **600** | | **10 phút** |
| | Demo | Trả lời căn nhà đầu bài | 300 | Màn hình code | Cần nhận định |
| 18 | Q&A | Cảm ơn và hỏi đáp | | | Đủ |

Số slide theo giới hạn: Giới thiệu 1, Mô tả bộ dữ liệu 2, Nội dung 10, Kết quả 2.

---

## Slide 1. Bìa

**Thông điệp**: đây là bài về giá rao bán nhà ở TP.HCM, trên dữ liệu nhóm tự thu.

**Trên slide**

- Trường Đại học Công nghệ Thông tin · Khoa [tên khoa]
- PHÂN TÍCH DỰ ĐOÁN GIÁ RAO BÁN NHÀ Ở TẠI TP.HCM BẰNG SCIKIT-LEARN
- Nhóm [số]: [họ tên 1], [họ tên 2]

**Lời nói**

> Em chào thầy và các bạn. Nhóm em xin trình bày đồ án dự đoán giá rao bán nhà ở tại TP.HCM.

**Hình, số liệu**: không có.

## Slide 2. Nhóm thực hiện

**Thông điệp**: ai làm phần nào.

**Trên slide**: mỗi người một cột gồm ảnh, họ tên, MSSV, một dòng phần việc chính.

- [ảnh] [họ tên 1] · [MSSV] · [phần việc]
- [ảnh] [họ tên 2] · [MSSV] · [phần việc]

**Lời nói**

> Em là [họ tên 1], phụ trách [phần việc]. Bạn [họ tên 2] phụ trách [phần việc].

**Hình, số liệu**: ảnh thành viên. Phần việc phải khớp với phụ lục phân công trong báo cáo.

## Slide 3. Căn nhà này rao bao nhiêu là hợp lý?

**Thông điệp**: cả bài đi trả lời một câu hỏi cụ thể, và cuối bài có đáp án.

**Trên slide**

- Căn nhà này rao bao nhiêu là hợp lý?
- Nhà hẻm, Bình Tân
- **56 m² · 3 tầng · 3 phòng ngủ**
- Đề tài, dữ liệu do nhóm tự làm

**Lời nói**

> Trước khi vào bài, nhóm em mời mọi người đoán giá một căn nhà. Nhà trong hẻm, ở Bình Tân. Đất 56 mét vuông, ba tầng, ba phòng ngủ. Nếu mình là chủ nhà, mình rao bao nhiêu thì hợp lý?
>
> Mọi người cứ giữ con số của mình trong đầu nhé. Cuối bài, phần demo sẽ trả lời đúng căn nhà này.
>
> Để trả lời được, nhóm em tự thu tin rao, làm sạch, rồi xây mô hình hồi quy bằng scikit-learn. Đề tài và bộ dữ liệu đều do nhóm em tự làm. Vậy dữ liệu đó ở đâu ra?

**Hình, số liệu**: `06-mo-hinh.can_nha_vi_du.nha`.

**Cần nhóm xác nhận trước khi quay**: đề tài và bộ dữ liệu này có dùng cho đồ án môn nào khác không. Có thì phải thêm vào câu cam kết trên slide và trong báo cáo.

**Câu hỏi dễ bị hỏi**

- *Căn nhà này có thật không?* Đây là căn nhà điển hình, không phải một tin cụ thể. Diện tích, số tầng, số phòng ngủ là trung vị. Bình Tân và nhà ngõ, hẻm là hai nhóm có nhiều tin nhất trong tập xây dựng mô hình.

## Slide 4. Dữ liệu nhóm tự thu trên Nhà Tốt

**Thông điệp**: 4.425 tin rao thật, nhóm tự thu, biết rõ đi từ đâu tới.

**Trên slide**

- Dữ liệu nhóm tự thu trên Nhà Tốt
- **4.425** tin rao bán nhà ở tại TP.HCM
- 17.332 đang rao → 4.569 lấy mẫu → 4.425 sau làm sạch

**Lời nói**

> Tối 15 tháng 12, nhóm em thu tin bán nhà trên Nhà Tốt, qua API công khai của Chợ Tốt. Lúc đó TP.HCM có hơn 17 nghìn tin đang rao.
>
> Nhóm em lấy mẫu 4.569 tin, chia theo từng quận, và lấy rải đều từ đầu tới cuối danh sách, để không bị dồn vào tin mới. Tên và số điện thoại người đăng thì không lưu.
>
> Nhóm em có thu cả Hà Nội. Nhưng tin Hà Nội bỏ trống nhiều quá, riêng chiều dài nhà trống tới 86,8%, nên phần phân tích chỉ làm TP.HCM. Làm sạch xong còn 4.425 tin, mỗi tin 45 cột.
>
> Mà dữ liệu này có tin được không?

**Hình, số liệu**: `01-lam-sach.sau_tung_buoc`, `01-lam-sach.cuoi_cung`. Số 17.332: `du-lieu/dem-tin-theo-quan.json`. Tỉ lệ trống của Hà Nội: bảng ở bước 1 của notebook `01-lam-sach`.

**Câu hỏi dễ bị hỏi**

- *Thu như vậy có được phép không?* Nhóm chỉ đọc tin đang công khai, tổng cộng 325 lần gọi, cách nhau ít nhất 3 giây, dùng cho học tập. Thỏa thuận sử dụng của Chợ Tốt cấm làm quá tải hệ thống và dùng cho mục đích thương mại, nhóm không làm hai việc đó. Thỏa thuận không có câu nào cấm thu tự động, nhưng `robots.txt` của trang web có chặn máy quét ở các trang danh sách có bộ lọc. Nhóm không quét các trang đó mà gọi API, và dừng ngay nếu máy chủ từ chối. Không lưu tên, số điện thoại, ảnh, số nhà.
- *Vì sao không lấy hết 17.332 tin?* Để không gọi máy chủ quá nhiều. Mẫu được chia theo số tin của từng quận nên giữ tỉ lệ giữa các quận.
- *TP.HCM ở đây là địa giới nào?* 22 quận, huyện, tính cả thành phố Thủ Đức, theo địa giới trước khi sắp xếp, vì tin trên trang ghi theo cách đó.

## Slide 5. Số liệu có đúng với tin gốc không?

**Thông điệp**: đã đem dữ liệu đối chiếu lại với trang tin gốc, mọi ô so được đều khớp.

**Trên slide**

- Số liệu có đúng với tin gốc không?
- **202/202** ô khớp
- 26 tin TP.HCM, mở lại trang gốc sau 4 ngày

**Lời nói**

> Để kiểm tra, nhóm em chọn 28 tin TP.HCM, rải theo các quận. Bốn ngày sau, nhóm em mở lại trang gốc của từng tin. 26 tin vẫn còn.
>
> Nhóm em so từng ô: giá, diện tích, số tầng, số phòng, giấy tờ. Có 202 ô so được, và cả 202 ô đều khớp.
>
> Nhưng khớp với tin gốc chưa chắc đã đúng với căn nhà. Người đăng ghi nhầm thì mình cũng nhận luôn cái nhầm đó. Chút nữa mọi người sẽ thấy một ca như vậy.

**Hình, số liệu**: `du-lieu/doi-chieu/doi-chieu.csv`, lọc TP.HCM. Tổng hợp cả mẫu 40 tin ở `du-lieu/doi-chieu/ty-le-khop.md`.

**Câu hỏi dễ bị hỏi**

- *Mở lại trang gốc bằng cách nào?* 40 tin gồm cả Hà Nội, phần lớn mở bằng trình duyệt Chrome thường do script điều khiển, nghỉ 5–8 giây giữa các trang. Lúc đầu nhóm dùng trình duyệt tự động thì gặp trang xác minh, nên dừng cách đó. Một tin được chép tay.
- *Cả mẫu có ô nào lệch không?* Có một ô, ở một tin Hà Nội. Người bán giảm giá từ 1,9 xuống 1,8 tỷ sau ngày thu. Tính cả Hà Nội là 251/252 ô.

## Slide 6. Quy trình thực hiện

**Thông điệp**: các bước đi thẳng một mạch, và tập kiểm tra được để riêng trước khi chọn mô hình.

**Trên slide**

- Quy trình thực hiện
- Hình `hinh/quy-trinh.png`: Thu thập → Làm sạch → Thăm dò → Chọn biến → Xây mô hình → Đánh giá → Demo
- Nhánh rẽ màu xanh trong hình: 30% tin để riêng, nối thẳng tới Đánh giá
- Dòng cách đọc: Nhánh xanh không dùng để chọn biến, chọn mô hình

**Lời nói**

> Đây là các bước nhóm em đã làm. Thu thập, làm sạch, thăm dò, chọn biến, xây mô hình, rồi đánh giá.
>
> Có một chỗ cần để ý. Trước khi chọn biến, nhóm em cất riêng 30% số tin, là nhánh màu xanh, 1.328 tin. Phần này không dùng để chọn biến hay chọn mô hình, chỉ mở ra ở bước đánh giá.
>
> Giờ vào bước làm sạch, với cái ca ghi nhầm hồi nãy.

**Hình, số liệu**: `quy-trinh`. Số tin: `01-lam-sach.dau_vao`, `01-lam-sach.cuoi_cung`, `05-chon-bien.so_tin`. Bản đủ ô và mũi tên nằm trong báo cáo, `bao-cao/hinh/quy-trinh.png`.

**Câu hỏi dễ bị hỏi**

- *Sao ở đây ghi 6.587 tin, mà phần dữ liệu ghi 4.569?* 6.587 là số tin đã thu của cả hai thành phố, trong đó TP.HCM có 4.569 tin, Hà Nội 2.018 tin.
- *Sao phải cất riêng một phần?* Chọn mô hình bằng chính các tin đó thì con số cuối cùng sẽ đẹp hơn thực tế.
- *Bước thăm dò có nhìn vào 30% đó không?* Hình thăm dò vẽ trên cả 4.425 tin. Nhưng khi lọc biến, tiêu chí được tính lại chỉ trên 3.097 tin của tập xây dựng.

## Slide 7. Nhà ngang 4,4 m, dài 15 m, sao chỉ có 15 m²?

**Thông điệp**: lỗi được tìm ra bằng các cột của chính tin đó, không cần nhìn vào giá.

**Trên slide**

- Nhà ngang 4,4 m, dài 15 m, sao chỉ có 15 m²?
- **15 m² → 66 m²**
- 4,4 × 15 = 66

**Lời nói**

> Đây là một tin thật ở Quận 10. Ô diện tích ghi 15 mét vuông. Nhưng cũng trong tin đó, chiều ngang là 4,4 mét, chiều dài 15 mét. Nhân ra phải là 66. Người đăng đã ghi chiều dài vào ô diện tích.
>
> Tìm lỗi này thế nào? Với mỗi tin, nhóm em lấy ngang nhân dài rồi so với diện tích. Lệch quá hai lần thì xem lại.
>
> Nhóm em cố ý không dùng giá để tìm lỗi. Giá là thứ mình đang muốn dự đoán. Thấy giá lạ rồi đi sửa thì khác gì nắn dữ liệu.
>
> Có 20 tin nhầm kiểu này. Tính cả bước kiểm tra kích thước là 82 tin được sửa, và không bỏ tin nào.
>
> Sạch rồi, giờ mình nhìn vào giá.

**Hình, số liệu**: `01-lam-sach.sua_kich_thuoc`, `01-lam-sach.sau_tung_buoc.04`. Tin ví dụ: mã 136328584 trong `du-lieu/nha-o-ban-thu-du.csv`. Không đưa mã tin, tên đường lên slide.

**Câu hỏi dễ bị hỏi**

- *Vì sao lấy mốc hai lần?* Ngang nhân dài lệch chút ít là bình thường, vì đất không vuông vức. Khoảng 0,5–2 lần chỉ bắt các ca lệch hẳn. Đây là ngưỡng nhóm đặt ra.
- *Tin mâu thuẫn mà không rõ ô nào sai thì sao?* Có 29 tin như vậy. Nhóm để trống ngang và dài, giữ lại tin.

## Slide 8. Phân phối giá rao bán

**Thông điệp**: [CẦN NHẬN ĐỊNH: phần lớn tin nằm ở khoảng giá nào, và đuôi kéo về phía nào?] · hình `02-pp-price_vnd` · số liệu `02-tham-do-don-bien.so_do.price_vnd`

**Trên slide**

- Tiêu đề tạm: Phân phối giá rao bán
- Nên thay bằng một câu dạng: “Đa số nhà rao từ … tới … tỷ, nhưng có một nhóm …”
- Hình `hinh/02-pp-price_vnd.png`
- Dòng cách đọc: Đường càng cao, càng nhiều tin ở mức giá đó

**Lời nói**

> Trục ngang là giá, tính bằng tỷ. Đường càng cao thì càng nhiều tin ở mức giá đó. Vạch đen là trung vị, 6 tỷ. Vạch cam là trung bình, khoảng 8 tỷ.
>
> [CẦN NHẬN ĐỊNH: vì sao trung bình lại cao hơn trung vị tới 2 tỷ?] · hình `02-pp-price_vnd` · số liệu `02-tham-do-don-bien.so_do.price_vnd`, các khóa `mean`, `median`, `skew`
>
> Giờ nhóm em giữ nguyên các tin này, chỉ đổi trục ngang.

**Hình, số liệu**: `02-pp-price_vnd`. Trung vị 6 tỷ, trung bình 8,02 tỷ, độ lệch 4,70. Trục ngang dừng ở 32,7 tỷ, 89 tin giá cao hơn nằm ngoài khung. Trung vị và trung bình vẫn tính trên cả 4.425 tin.

## Slide 9. Cũng những tin đó, trên thang log

**Thông điệp**: [CẦN NHẬN ĐỊNH: hình dạng đường cong đổi thế nào so với slide trước?] · hình `02-pp-log_gia` · số liệu `02-tham-do-don-bien.gia_va_log_gia`

**Trên slide**

- Tiêu đề tạm: Cũng những tin đó, trên thang log
- Nên thay bằng một câu dạng: “Lấy log, phân phối giá trở nên …”
- Hình `hinh/02-pp-log_gia.png`, đặt đúng vị trí và kích thước như slide 8
- Dòng cách đọc: Mỗi vạch lớn, giá gấp 10 lần

**Lời nói**

> Đây là log của giá. Nhìn mấy mốc ở trục dưới, mỗi mốc gấp mười lần mốc trước. Vạch cam giờ là trung bình của log giá. Độ lệch đo được từ 4,70 xuống còn 0,05.
>
> [CẦN NHẬN ĐỊNH: so với slide trước, hai vạch trung vị và trung bình nằm thế nào với nhau?] · hình `02-pp-log_gia` · số liệu `02-tham-do-don-bien.gia_va_log_gia`
>
> Nhưng nhóm em không chọn log chỉ vì nhìn hình. Nhóm em thử cả bốn cách ghép: giá hay log giá, đi với diện tích hay log diện tích. Thước đo là RMSE, hiểu nôm na là mức sai tính bằng tỷ.
>
> Để nguyên cả hai thì sai số 5,23 tỷ. Lấy log cả hai còn 4,12 tỷ, thấp nhất trong bốn cách. Nhóm em đi tiếp với cách này.

**Hình, số liệu**: `02-pp-log_gia`. 6,05 tỷ là 10 mũ trung bình của log₁₀ giá, tính từ `du-lieu/nha-o-ban-sach.csv`. Hình dự phòng khi bị hỏi: `05-dang-bien`. RMSE: `05-chon-bien.dang_bien`, bậc 1, 13 biến ứng viên, kiểm tra chéo trên tập xây dựng.

**Câu hỏi dễ bị hỏi**

- *Trung bình slide trước là 8 tỷ, sao ở đây là 6,05 tỷ?* Hai cách tính khác nhau. Slide trước cộng giá các tin rồi chia đều. Ở đây lấy log từng giá, tính trung bình các log đó, rồi mới đổi về tiền.
- *Sao không lấy log mỗi giá thôi?* Nhóm có thử. Log giá đi với diện tích gốc có RMSE 6,06 tỷ ở bậc 1, cao nhất trong bốn cách.
- *Mô hình học log giá thì sai số tính trên log hay trên tỷ đồng?* Trên tỷ đồng. Giá dự đoán được đổi ngược về tỷ rồi mới tính sai số, nên bốn cách so được với nhau.

## Slide 10. Giá theo loại hình nhà

**Thông điệp**: [CẦN NHẬN ĐỊNH: bốn loại hình xếp thứ tự giá trung vị thế nào?] · hình `04-box-house_type` · số liệu trung vị của bốn hộp trên hình

**Trên slide**

- Tiêu đề tạm: Giá theo loại hình nhà
- Nên thay bằng một câu dạng: “Nhà … rao cao hơn nhà … khoảng … lần”
- Hình `hinh/04-box-house_type.png`
- Dòng cách đọc: Hộp chứa một nửa số tin ở giữa, vạch đậm là trung vị

**Lời nói**

> Giá đã rõ, giờ tới các biến. Mỗi biến nhóm em vẽ một hình rồi kiểm định với log giá. Biến liên tục thì xét tương quan, biến phân loại thì dùng ANOVA.
>
> Đây là một ví dụ, giá theo loại hình nhà. Mỗi hộp chứa một nửa số tin ở giữa, vạch đậm là trung vị, có ghi số ở trên. Căn nhà đầu bài thuộc hàng dưới cùng, nhà ngõ, hẻm.
>
> [CẦN NHẬN ĐỊNH: hộp của nhà mặt phố và hộp của nhà ngõ, hẻm lệch nhau hay chồng lên nhau?] · hình `04-box-house_type` · số liệu `04-tham-do-bien-phan-loai.anova.house_type`
>
> Lọc xong, còn 13 biến ứng viên. Có cần dùng hết cả 13 không?

**Hình, số liệu**: `04-box-house_type`. Hình không vẽ 273 tin ngoại lệ, có ghi chú dưới trục. Trung vị và hộp vẫn tính trên đủ 4.425 tin. Danh sách ứng viên: `05-chon-bien.ung_vien`.

**Câu hỏi dễ bị hỏi**

- *Các tin ngoại lệ bị bỏ khỏi dữ liệu à?* Không, chỉ không vẽ lên hình cho dễ nhìn. Ngoại lệ ở đây là tin có giá cách mép hộp quá 1,5 lần bề rộng hộp, tính theo tỷ đồng.
- *Tiêu chí lọc là gì?* Tương quan Pearson có trị tuyệt đối trên 0,3, hoặc p-value của ANOVA dưới 0,05. Sau đó loại thêm hai cột trống quá nửa là diện tích sử dụng và nội thất.

## Slide 11. Từ 13 biến xuống 5 biến

**Thông điệp**: [CẦN NHẬN ĐỊNH: đường sai số đổi dáng ở đâu, và điều đó nói gì về số biến cần dùng?] · hình `05-them-bien` · số liệu `05-chon-bien.them_dan_bien`

**Trên slide**

- Tiêu đề tạm: Từ 13 biến xuống 5 biến
- Nên thay bằng một câu dạng: “Với … biến, sai số còn … tỷ, thêm nữa thì …”
- Hình `hinh/05-them-bien.png`
- Dòng cách đọc: Càng thấp càng tốt. Nét đứt là điểm dừng

**Lời nói**

> Nhóm em thêm từng biến một. Mỗi vòng, biến nào kéo sai số xuống nhiều nhất thì được vào. Sai số đo trên những tin mà mô hình chưa thấy, làm 15 lần rồi lấy trung bình.
>
> Luật dừng là: thêm một biến mà sai số giảm chưa tới 1% thì thôi.
>
> Theo luật đó còn 5 biến: diện tích đất, quận, loại hình nhà, số tầng, số phòng ngủ. Sai số từ 6,80 xuống 4,01 tỷ.
>
> [CẦN NHẬN ĐỊNH: biến nào thêm vào làm sai số giảm mạnh nhất, và theo mình vì sao?] · hình `05-them-bien` · số liệu `05-chon-bien.them_dan_bien`, khóa `giam`
>
> Có 5 biến rồi, mô hình dùng chúng ra sao?

**Hình, số liệu**: `05-them-bien`. Tám biến còn lại theo thứ tự trên hình: số đặc điểm được ghi, chiều dài, chưa hoàn công, chiều ngang, hiện trạng khác, giấy tờ pháp lý, hẻm xe hơi, số phòng vệ sinh. Số liệu: `05-chon-bien.them_dan_bien`, `05-chon-bien.bien_duoc_chon`, `05-chon-bien.nguong_giam`, `05-chon-bien.kiem_tra_cheo`.

**Câu hỏi dễ bị hỏi**

- *Các mô hình khác biến đầu vào thì so với nhau được không?* Hình này chỉ đo lợi ích của việc thêm một biến, trên cùng những lần chia dữ liệu. Phần so các mô hình với nhau ở slide 14 thì giữ nguyên 5 biến.
- *Số phòng ngủ chỉ giảm 1,6%, có đáng giữ không?* Nó vượt ngưỡng 1% nên được giữ theo luật. Mức giảm là 0,06 tỷ, sai số chuẩn của mức giảm này là 0,04 tỷ.

## Slide 12. Đổi một biến, giá dự đoán đổi bao nhiêu?

**Thông điệp**: cộng trên thang log là nhân trên thang giá, nên hệ số đọc được bằng phần trăm.

**Trên slide**

- Đổi một biến, giá dự đoán đổi bao nhiêu?
- Hình `hinh/06-he-so-bien-so.png`
- Dòng cách đọc: Mỗi thanh: chỉ đổi một biến, giữ nguyên các biến còn lại

**Lời nói**

> Đây là hồi quy tuyến tính, tức là mô hình cộng các phần lại với nhau. Nhưng nó cộng trên log giá. Mà cộng trên log thì chính là nhân trên giá. Nhờ vậy, mỗi hệ số đọc được thành phần trăm, hoặc thành gấp mấy lần.
>
> Ví dụ giữ nguyên mọi thứ, đất rộng thêm 10% thì giá dự đoán tăng 7,3%. Thêm một tầng, tăng 9%. Thêm một phòng ngủ, tăng 5,3%.
>
> [CẦN NHẬN ĐỊNH: đất rộng thêm 10% mà giá dự đoán tăng chưa tới 10%, mình hiểu điều này thế nào?] · hình `06-he-so-bien-so` · số liệu `06-mo-hinh.doc_he_so.bien_so`, `so_mu_dien_tich`
>
> Còn quận thì sao?

**Hình, số liệu**: `06-he-so-bien-so`, `06-mo-hinh.doc_he_so.bien_so`.

**Câu hỏi dễ bị hỏi**

- *Con số 9% mỗi tầng có chắc không?* 26,5% số tin trong tập xây dựng không ghi số tầng và được điền trung vị là 3 tầng, nên con số này phụ thuộc cách điền.
- *Thêm một tầng thì nhà thật sẽ tăng giá 9% à?* Không suy ra được như vậy. Con số nói về hai tin rao giống nhau ở bốn biến còn lại, không nói về việc xây thêm.

## Slide 13. Cùng căn nhà, dời sang quận khác

**Thông điệp**: [CẦN NHẬN ĐỊNH: nhóm quận nào nằm trên mốc 1, nhóm nào nằm dưới?] · hình `06-he-so-quan` · số liệu `06-mo-hinh.doc_he_so.quan`

**Trên slide**

- Tiêu đề tạm: Cùng căn nhà, dời sang quận khác
- Nên thay bằng một câu dạng: “Cùng căn nhà, ở … giá dự đoán gấp … lần Bình Tân”
- Hình `hinh/06-he-so-quan.png`, mười quận
- Dòng cách đọc: Các quận từ 150 tin, thêm Quận 10. Trong ngoặc là số tin

**Lời nói**

> Vẫn căn nhà đầu bài, chỉ đổi quận. Nhóm em lấy Bình Tân làm mốc, bằng 1. Dời sang Quận 10 thì giá dự đoán gấp 1,89 lần.
>
> Hình chỉ vẽ các quận có từ 150 tin, thêm Quận 10 vì lát nữa demo dùng tới. Quận 1 cao nhất, Củ Chi thấp nhất, nhưng dưới 150 tin nên không có ở đây.
>
> [CẦN NHẬN ĐỊNH: thứ tự các quận có giống mình nghĩ không, quận nào làm mình bất ngờ?] · hình `06-he-so-quan` · số liệu `06-mo-hinh.doc_he_so.quan`
>
> Tới đây mô hình vẫn là đường thẳng trên thang log. Uốn cong thêm có tốt hơn không?

**Hình, số liệu**: `06-he-so-quan`, `06-mo-hinh.doc_he_so.quan`. Số tin đếm trong tập xây dựng. Quận 10: 75 tin, gấp 1,89 lần. Quận 1: 69 tin, gấp 2,28 lần. Củ Chi: 55 tin, bằng 0,16 lần.

**Câu hỏi dễ bị hỏi**

- *Sao có Quận 10 mà không có Quận 1, Củ Chi?* Hình chỉ giữ chín quận có từ 150 tin trong tập xây dựng cho dễ đọc. Quận 10 có 75 tin, dưới mức đó, nhưng được thêm vào vì phần demo dời căn nhà sang Quận 10. Quận 10 không phải cao nhất: Quận 1, Quận 5 và Quận 3 cao hơn. Quận nào ít tin thì con số kém chắc hơn. Hình đủ 22 quận nằm trong báo cáo.
- *Sao Củ Chi thấp vậy?* Trong 82 tin Củ Chi có 37 tin cùng một khuôn: 2 phòng ngủ, giá 0,7–1,2 tỷ, đất 80–150 m², phần lớn do môi giới đăng. Nhóm chưa biết đó là giá thật, tin mồi hay lỗi nhập. Nhóm giữ lại vì quy tắc làm sạch không dùng giá để loại tin. Vì vậy không nên đọc hệ số này là mức giá của cả huyện.
- *Sao không dùng phường cho chi tiết hơn?* Nhóm có thử. Thêm phường giảm RMSE 0,09 tỷ, nhưng số cột tăng từ 27 lên 99. Nhóm giữ quận cho dễ giải thích.

## Slide 14. Thêm bậc có giảm sai số không?

**Thông điệp**: [CẦN NHẬN ĐỊNH: hai đường tách nhau từ bậc nào, điều đó nói gì?] · hình `07-bac-rmse` · số liệu `07-danh-gia.theo_bac`

**Trên slide**

- Tiêu đề tạm: Thêm bậc có giảm sai số không?
- Nên thay bằng một câu dạng: “Cùng 5 biến, từ bậc … trở lên thì …”
- Hình `hinh/07-bac-rmse.png`
- Dòng cách đọc: Mỗi chấm là trung vị của 15 lần đo

**Lời nói**

> Nhóm em giữ nguyên 5 biến, chỉ tăng dần bậc của mô hình. Đường cam là sai số trên tin mô hình đã học. Đường xanh là sai số trên tin nó chưa thấy.
>
> Tới bậc 6, đường cam giảm nhẹ còn 3,79 tỷ, còn đường xanh vọt lên 13,09 tỷ.
>
> [CẦN NHẬN ĐỊNH: mình chọn bậc nào, và vì sao không chọn bậc cao hơn?] · hình `07-bac-rmse` · số liệu bảng bên dưới

**Hình, số liệu**: `07-bac-rmse`, `07-danh-gia.theo_bac`. Bảng dưới không lên slide, dùng để trả lời câu hỏi. Kiểm tra chéo là trung bình 15 lần đo, lấy ở `07-danh-gia.doi_chieu_kiem_tra_nam_bien`.

| Mô hình | RMSE kiểm tra chéo | R² kiểm tra chéo | RMSE trên 1.328 tin để riêng | R² trên 1.328 tin để riêng |
|---|---:|---:|---:|---:|
| Bậc 1 | 4,01 | 0,747 | 3,76 | 0,805 |
| Bậc 2 | 4,01 | 0,746 | 3,89 | 0,791 |
| Bậc 3 | 4,31 | 0,707 | 3,80 | 0,801 |

**Câu hỏi dễ bị hỏi**

- *Sao bậc 1 ở đây là 4,09, mà slide 11 ghi 4,01?* Cùng 15 lần đo. Slide 11 lấy trung bình, hình này lấy trung vị. Từ bậc 4 có lần đo mà sai số lớn tới mức trung bình không còn ý nghĩa.
- *Sao bậc cao lại sai dữ vậy?* Sai số lớn đến từ vài tin nằm xa phần lớn dữ liệu, như một căn ghi 12 tầng, 2 phòng ngủ. Bậc cao phóng đại các giá trị đó lên rất nhiều.
- *Bậc 3 chắc chắn kém hơn không?* RMSE trung bình của bậc 3 cao hơn 0,30 tỷ, còn sai số chuẩn của mức chênh này là 0,38 tỷ, tức là mức chênh nhỏ hơn dao động giữa các lần chia. Khi các mô hình ngang nhau thì nhóm chọn mô hình ít cột nhất. Quy tắc này đặt ra trước khi mở phần để riêng.
- *Sao không dùng Random Forest hay thuật toán khác?* Nhóm có thử, cùng 5 biến và cùng 15 lần đo. RMSE của Gradient Boosting là 4,41 tỷ, Random Forest 4,97, KNN 5,27, cây quyết định 5,70, đều cao hơn 4,01. Tính theo phần trăm thì Gradient Boosting nhỉnh hơn, 18,4% so với 19,4%. Có hình `07-thuat-toan` để mở khi cần.
- *Có thử Ridge không?* Có. Nhóm thử 13 mức alpha với 3 bậc bằng Grid Search. Mức tốt nhất là 0,001, gần như không phạt, và RMSE vẫn là 4,01 tỷ.

## Slide 15. Mô hình sai ở đâu?

**Thông điệp**: [CẦN NHẬN ĐỊNH: các chấm loe ra hay giữ đều khi giá dự đoán tăng?] · hình `07-residual-kiem-tra` · số liệu xem trực tiếp trên hình

**Trên slide**

- Tiêu đề tạm: Mô hình sai ở đâu?
- Nên thay bằng một câu dạng: “Mô hình sai nhiều hơn ở nhóm nhà …”
- Hình `hinh/07-residual-kiem-tra.png`
- Dòng cách đọc: Mỗi chấm là một tin chưa thấy. Trên vạch cam: rao cao hơn dự đoán

**Lời nói**

> Chọn xong mô hình, nhóm em mới mở 1.328 tin đã cất từ đầu. Mỗi chấm là một tin. Trên vạch cam là rao cao hơn mô hình đoán, dưới là rao thấp hơn. Càng xa vạch thì sai càng nhiều. Có 15 tin nằm ngoài khung.
>
> [CẦN NHẬN ĐỊNH: mô hình sai nhiều ở nhà giá thấp hay nhà giá cao?] · hình `07-residual-kiem-tra`, `07-sai-so-theo-gia` · số liệu `07-danh-gia.sai_so_theo_nhom_gia`
>
> Vậy tính chung lại thì sai bao nhiêu?

**Hình, số liệu**: `07-residual-kiem-tra`, vẽ trên 1.328 tin của tập kiểm tra. Khung hình lấy giá dự đoán từ 0 tới 35 tỷ, phần dư từ −15 tới 25 tỷ.

**Câu hỏi dễ bị hỏi**

- *Tính theo phần trăm thì sao?* Mức sai điển hình theo nhóm giá dự đoán: dưới 3 tỷ là 24,8%, từ 3 tới 5 tỷ là 17,2%, từ 5 tới 8 tỷ là 15,8%, từ 8 tới 15 tỷ là 18,8%, từ 15 tỷ là 22,3%.
- *Trên các tin đã học thì hình trông thế nào?* Có hình cùng khung trục để so, `hinh/06-residual-da-bien-log-gia.png`, vẽ trên 3.097 tin.

## Slide 16. Kết quả trên 1.328 tin để riêng

**Thông điệp**: [CẦN NHẬN ĐỊNH: với một căn nhà mới, mô hình thường sai khoảng bao nhiêu phần trăm?] · hình không có · số liệu `07-danh-gia.kiem_tra_mo_hinh_chon`

**Trên slide**

- Kết quả trên 1.328 tin để riêng
- **18,1%** · một nửa số tin sai ít hơn mức này
- RMSE 3,76 tỷ · MAE 1,90 tỷ · R² 0,805

**Lời nói**

> Trên 1.328 tin đó, một nửa số tin có sai số dưới 18,1%. Tính theo tỷ đồng, trung bình mỗi căn lệch 1,9 tỷ, còn RMSE là 3,76 tỷ. R bình phương là 0,805.
>
> [CẦN NHẬN ĐỊNH: sai số này gần hay xa mức 4,01 tỷ lúc kiểm tra chéo, và nói gì về mô hình?] · hình không có · số liệu `07-danh-gia.kiem_tra_mo_hinh_chon`, so với `05-chon-bien.them_dan_bien`

**Hình, số liệu**: `07-danh-gia.kiem_tra_mo_hinh_chon`. Khoảng tin cậy 95%: sai số phần trăm 17,1–19,1%, RMSE 3,16–4,40 tỷ, MAE 1,74–2,08 tỷ, R² 0,739–0,856.

**Câu hỏi dễ bị hỏi**

- *Sao sai số tính bằng tỷ lại lớn vậy?* RMSE phạt nặng các ca sai lớn, mà dữ liệu có nhà rao tới 95 tỷ. Vì vậy nhóm xem thêm sai số phần trăm trung vị.
- *Sao tin chưa thấy mà lại sai ít hơn lúc kiểm tra chéo?* Kết quả của một lần chia có phần may rủi. Khoảng tin cậy 95% của RMSE là từ 3,16 tới 4,40 tỷ, nên mức 4,01 vẫn nằm trong đó.
- *Có căn nào nằm ở cả hai phần không?* Tin trùng hệt đã bỏ khi làm sạch. Còn 69 tin gần giống một tin ở phần kia: cùng đường, cùng loại nhà, giá và diện tích lệch không quá 5%. Bỏ cả 69 tin đó thì sai số phần trăm là 18,3%, gần như không đổi.
- *Bao nhiêu tin sai trong 20%?* 55,0%. Trong 10% thì 28,8%, trong 30% thì 73,4%.

## Slide 17. Hạn chế

**Thông điệp**: [CẦN NHẬN ĐỊNH: trong ba hạn chế, cái nào ảnh hưởng nhiều nhất tới việc dùng kết quả này?] · hình không có · số liệu ba dòng trên slide

**Trên slide**

- Hạn chế
- Giá rao, không phải giá đã bán
- Hơn 1/4 số tin thiếu số tầng
- Cụm tin giá thấp ở Củ Chi chưa kiểm chứng

**Lời nói**

> Có ba điều nhóm em chưa giải quyết được. Một, đây là giá rao, không phải giá chốt. Hai, hơn một phần tư số tin không ghi số tầng, phải điền bằng trung vị. Ba, Củ Chi có một cụm tin giá thấp cùng khuôn, chưa biết thật hay mồi.
>
> [CẦN NHẬN ĐỊNH: kết luận chung của đồ án trong một câu là gì?] · hình không có · số liệu các nhận định ở slide 11, 12, 13, 16
>
> Còn căn nhà ở Bình Tân thì sao? Mời thầy và các bạn xem demo.

**Hình, số liệu**: số tầng trống 26,9% của 4.425 tin, `02-tham-do-don-bien.ti_le_khuyet.floors`. Cụm Củ Chi: xem câu hỏi ở slide 13.

## Slide 18. Cảm ơn và hỏi đáp

**Thông điệp**: căn nhà đầu bài đã có đáp án.

**Trên slide**

- Nhà hẻm Bình Tân, 56 m²: **4,66 tỷ đồng**
- Mô hình dự đoán, theo giá rao
- Nhóm em mời thầy và các bạn đặt câu hỏi

**Lời nói**, nói sau demo, không tính vào 10 phút

> Vậy là căn nhà đầu bài đã có câu trả lời. Nhóm em cảm ơn thầy và các bạn đã lắng nghe. Nhóm em sẵn sàng trả lời câu hỏi ạ.

**Hình, số liệu**: `06-mo-hinh.can_nha_vi_du.gia_du_doan_ty.mo_hinh_log_gia`. Demo ra số khác thì sửa slide theo demo.

---

## Slide dự phòng

Phần Nội dung đã đủ 10 slide, nên các slide này không nằm trong 10 phút. Dùng khi hỏi đáp, hoặc đổi chỗ với một slide đang có. Hình của các slide này là bản notebook, chữ còn nhỏ. Đưa vào bài chính thì cần vẽ bản chữ to.

### Dự phòng A. Vì sao cùng căn nhà mà mỗi quận một giá?

**Thông điệp**: [CẦN NHẬN ĐỊNH: hai bản đồ giống nhau ở đâu, khác nhau ở đâu?] · hình `09-ban-do-mat-do` · số liệu `09-tien-ich.tuong_quan`

**Trên slide**

- Tiêu đề tạm: Vì sao cùng căn nhà mà mỗi quận một giá?
- Hình `09-ban-do-mat-do`
- Dòng cách đọc: trái là giá mỗi m², phải là số tiện ích trong 1 km. © OpenStreetMap contributors

**Lời nói**, khoảng 45 giây

> Mô hình cần biết căn nhà ở quận nào. Nhưng tên quận chỉ là cái nhãn, vậy bên trong nhãn đó có gì? Nhóm em lấy thêm hơn 6.000 điểm tiện ích trên OpenStreetMap, như trường học, bệnh viện, siêu thị, công viên, rồi đếm quanh từng căn nhà.
>
> [CẦN NHẬN ĐỊNH: vùng giá cao và vùng nhiều tiện ích có trùng nhau không?] · hình `09-ban-do-mat-do`
>
> Nhóm em thử bỏ tên quận khỏi mô hình: sai số RMSE tăng từ 4,04 lên 5,45 tỷ. Thay tên quận bằng các con số tiện ích thì còn 4,16 tỷ.
>
> [CẦN NHẬN ĐỊNH: hai con số này nói gì về tên quận?] · hình `09-thay-quan` · số liệu `09-tien-ich.so_sanh_mo_hinh`

**Hình, số liệu**: `09-ban-do-mat-do`, `09-thay-quan`. 6.119 điểm tiện ích. RMSE kiểm tra chéo trên 3.094 tin có tọa độ của tập xây dựng.

**Câu hỏi dễ bị hỏi**

- *Vậy sao không đưa tiện ích vào mô hình chính?* Khi đã có quận, thêm 16 cột tiện ích chỉ giảm RMSE từ 4,04 xuống 3,97 tỷ, mà số cột tăng từ 27 lên 43. Nhóm giữ mô hình gọn.
- *Gần tiện ích làm nhà đắt lên phải không?* Dữ liệu này không trả lời được. Tiện ích tập trung ở trung tâm, và khoảng cách tới trung tâm có tương quan với giá mỗi m² là −0,68, mạnh hơn mọi cột tiện ích.
- *Gần metro có đắt hơn không?* Chỉ 75 trong 3.094 tin nằm trong 1 km quanh ga, quá ít để nói.
- *Số liệu tiện ích có đủ không?* OpenStreetMap do cộng đồng đóng góp, chỗ đầy đủ chỗ thiếu. Khoảng cách là đường chim bay.

### Dự phòng B. Hẻm rộng thì giá rao khác thế nào?

**Thông điệp**: [CẦN NHẬN ĐỊNH: giá rao so với giá dự đoán đổi thế nào khi hẻm rộng dần?] · hình `10-gia-theo-do-rong` · số liệu `10-do-rong-hem.ti_so_gia`

**Trên slide**

- Tiêu đề tạm: Hẻm rộng thì giá rao khác thế nào?
- Hình `10-gia-theo-do-rong`
- Dòng cách đọc: mốc 1 là giá rao bằng đúng giá mô hình dự đoán

**Lời nói**, khoảng 45 giây

> Mô hình 5 biến chưa biết con hẻm trước nhà rộng bao nhiêu, vì trang tin không có ô để khai. Nhưng nhiều người đăng tự viết trong mô tả, kiểu “hẻm xe hơi 6 mét”. Nhóm em viết quy tắc đọc con số đó, được 974 tin.
>
> Hình này so giá rao với giá mô hình dự đoán, chỉ xét nhà hẻm. Ở hẻm từ 8 mét trở lên, giá rao điển hình gấp 1,24 lần giá dự đoán.
>
> [CẦN NHẬN ĐỊNH: các nhóm còn lại nằm thế nào so với mốc 1, điều đó nói gì về thông tin mô hình còn thiếu?] · hình `10-gia-theo-do-rong`

**Hình, số liệu**: `10-gia-theo-do-rong`. Hẻm từ 8 m: 50 tin, tỉ số 1,24, khoảng tin cậy 95% từ 1,15 tới 1,32. Tính trên tập xây dựng.

**Câu hỏi dễ bị hỏi**

- *Sao không đưa độ rộng vào mô hình chính?* Hơn hai phần ba số tin còn hiển thị không ghi độ rộng. Chỉ xét 697 tin có ghi thì RMSE giảm từ 3,16 xuống 2,97 tỷ, sai số phần trăm từ 19,4% xuống 17,1%. Xét mọi tin còn hiển thị thì RMSE không giảm.
- *Rút con số từ mô tả có đúng không?* Nhóm đọc lại 40 đoạn chọn ngẫu nhiên, cả 40 đúng.
- *Sao giá mỗi m² của bốn nhóm hẻm không khác nhau rõ?* Vì chưa xét quận và diện tích. Nhà ở hẻm nhỏ cũng nhỏ hơn: diện tích trung vị 32 m² ở hẻm dưới 3 m, 60 m² ở hẻm từ 8 m. Phải so với giá dự đoán của căn nhà tương tự.
- *Tin có ghi độ rộng có giống tin không ghi không?* Không hẳn. Tin có ghi có nhiều nhà hẻm hơn, 76% so với 67%, và nhiều môi giới hơn, 88% so với 82%.

---

## Demo 5 phút

Dùng notebook `phan-tich/08-demo.ipynb`, mở ở chế độ nền sáng, phóng chữ lớn.

**Trước khi quay**

- Restart kernel, xóa hết output. Output cũ để lại thì người xem thấy giá trước khi kịp đoán.
- Chạy ô chuẩn bị, ô ở mục 1 và ô rút tin ở đầu mục 4. Thu gọn ô chuẩn bị.
- Các ô còn lại chạy trực tiếp, mỗi ô dưới 1 giây.

| Phút | Việc trên màn hình | Lời dẫn |
|---|---|---|
| 0:00–0:30 | Slide 3, rồi chuyển sang mục 1 của notebook, đã chạy sẵn | “Đây là căn nhà lúc nãy. Mọi người còn nhớ con số mình đoán không? Nhóm em sẽ hỏi mô hình đã học từ 3.097 tin.” |
| 0:30–1:30 | Mục 2: chỉ vào 56 m², Quận Bình Tân, nhà ngõ, hẻm, 3 tầng, 3 phòng ngủ, rồi chạy ô. Còn thời gian thì chạy thêm ô kiểm khoảng giá | “Mô hình trả lời 4,66 tỷ. Ai đoán gần nhất ạ? Bên cạnh là khoảng giá thường gặp, từ 3,12 tới 6,82 tỷ. Khoảng này tính sao cho cứ 10 tin thì chừng 8 tin có giá rao nằm trong đó.” Có chạy ô kiểm thì nói thêm: “Nhóm em thử lại trên 1.328 tin để riêng thì được 82%.” |
| 1:30–2:45 | Mục 3: chạy ô, chỉ lần lượt từng cột từ trên xuống | “Giờ chỉ đổi quận thôi. Dời sang Quận 10, giá dự đoán từ 4,66 lên 8,80 tỷ. Đúng 1,89 lần như trên slide. Giữ nguyên Quận 10, thêm một tầng nữa thì lên 9,59 tỷ, tức là gấp 1,09 lần. Cũng khớp với mức 9% mỗi tầng lúc nãy.” |
| 2:45–3:30 | Mục 4, “Tin thứ nhất”: chạy ô đầu, chỉ hiện thông tin căn nhà. Dừng khoảng 15 giây cho người xem đoán | “Còn đây là một tin thật, mô hình chưa thấy bao giờ. Nhà trong hẻm ở Gò Vấp. Đất 65 mét vuông, bốn tầng, bốn phòng ngủ. Theo mọi người, chủ nhà rao bao nhiêu? Mình cứ nói ra hoặc gõ vào khung chat nhé.” |
| 3:30–4:15 | Chạy ô kế tiếp, hiện giá dự đoán và giá rao | “Mô hình đoán 7,76 tỷ. Giá rao thật là 7,90 tỷ. Vậy là mô hình đoán thấp hơn 1,8%. Có ai đoán sát hơn mô hình không ạ?” |
| 4:15–5:00 | Mục 5: chạy ô, rồi về slide 18 | “Nhưng cũng có tin mô hình sai nhiều. Đây là tin lệch nhiều tỷ nhất, trong các tin để riêng có ghi đủ năm thông tin. Nhà mặt tiền ở Quận 3, đất 135 mét vuông, năm tầng, năm phòng ngủ. Mô hình đoán 32,38 tỷ, còn giá rao là 80 tỷ. Thấp hơn tới 59,5%.” [CẦN NHẬN ĐỊNH: vì sao ca này mô hình sai?] · thẻ ở mục 5 của `08-demo` · số liệu `08-demo.ca_sai_nhieu` |

**Số liệu**: khóa `08-demo` trong `so-lieu.json`.

**Đổi thông tin tại chỗ ở mục 2**: chỉ sửa số, hoặc chữ trong ngoặc kép. Phần lẻ của diện tích viết bằng dấu chấm, như 56.5. Gõ sai tên quận thì notebook hiện danh sách tên hợp lệ. Mục 3 luôn dùng căn nhà đầu bài nên không bị ảnh hưởng.

**Tin dự phòng**, dùng khi còn thời gian hoặc có người muốn xem thêm

| Tin | Thông tin | Giá dự đoán | Giá rao | Dự đoán so với giá rao |
|---|---|---:|---:|---|
| Thứ hai | Nhà ngõ, hẻm, Quận Gò Vấp, 84 m², 2 tầng, 3 phòng ngủ | 7,49 tỷ | 6,95 tỷ | Cao hơn 7,8% |
| Thứ ba | Nhà ngõ, hẻm, Quận Bình Thạnh, 60 m², 2 tầng, 2 phòng ngủ | 6,48 tỷ | 6,70 tỷ | Thấp hơn 3,3% |

**Câu hỏi dễ bị hỏi**

- *Tin này chọn thế nào?* “Nhóm em không chọn tay. Nhóm em chốt cách chọn trước khi xem kết quả: lấy các tin nhà hẻm ghi đủ năm thông tin trong phần để riêng, được 653 tin, rồi cho máy rút ngẫu nhiên. Không phải tin nào cũng sát như vậy. Tính trên cả 1.328 tin thì một nửa số tin lệch hơn 18,1%.”

Dự phòng: quay sẵn một bản demo, dùng khi notebook lỗi lúc trình bày.

## Các chỗ còn trống

### Cần nhận định

| Slide | Câu hỏi | Hình |
|---:|---|---|
| 8 | Phần lớn tin nằm ở khoảng giá nào, đuôi kéo về phía nào? | `02-pp-price_vnd` |
| 8 | Vì sao trung bình cao hơn trung vị tới 2 tỷ? | `02-pp-price_vnd` |
| 9 | Hình dạng đường cong đổi thế nào so với slide 8? | `02-pp-log_gia` |
| 9 | Hai vạch trung vị và trung bình nằm thế nào với nhau? | `02-pp-log_gia` |
| 10 | Bốn loại hình xếp thứ tự giá trung vị thế nào? | `04-box-house_type` |
| 10 | Hộp nhà mặt phố và hộp nhà ngõ, hẻm lệch nhau hay chồng nhau? | `04-box-house_type` |
| 11 | Đường sai số đổi dáng ở đâu, nói gì về số biến cần dùng? | `05-them-bien` |
| 11 | Biến nào làm sai số giảm mạnh nhất, vì sao? | `05-them-bien` |
| 12 | Đất thêm 10% mà giá tăng chưa tới 10%, hiểu thế nào? | `06-he-so-bien-so` |
| 13 | Nhóm quận nào trên mốc 1, nhóm nào dưới? | `06-he-so-quan` |
| 13 | Thứ tự các quận có giống mình nghĩ không? | `06-he-so-quan` |
| 14 | Hai đường tách nhau từ bậc nào, điều đó nói gì? | `07-bac-rmse` |
| 14 | Chọn bậc nào, vì sao không chọn bậc cao hơn? | `07-bac-rmse`, bảng ở slide 14 |
| 15 | Các chấm loe ra hay giữ đều khi giá dự đoán tăng? | `07-residual-kiem-tra` |
| 15 | Mô hình sai nhiều ở nhà giá thấp hay giá cao? | `07-residual-kiem-tra`, `07-sai-so-theo-gia` |
| 16 | Với căn nhà mới, mô hình thường sai bao nhiêu phần trăm? | Số trên slide 16 |
| 16 | Sai số gần hay xa mức kiểm tra chéo, nói gì về mô hình? | Số trên slide 16 |
| 17 | Hạn chế nào ảnh hưởng nhiều nhất? | Không có |
| 17 | Kết luận chung trong một câu? | Không có |
| Demo | Vì sao ca này mô hình sai? | Thẻ ở mục 5 của `08-demo` |
| Dự phòng A | Vùng giá cao và vùng nhiều tiện ích có trùng nhau không? | `09-ban-do-mat-do` |
| Dự phòng A | Bỏ tên quận rồi thay bằng tiện ích, sai số đổi như vậy nói gì về tên quận? | `09-thay-quan` |
| Dự phòng B | Giá rao so với giá dự đoán đổi thế nào khi hẻm rộng dần? | `10-gia-theo-do-rong` |
| Dự phòng B | Điều đó nói gì về thông tin mô hình còn thiếu? | `10-gia-theo-do-rong` |

### Chờ thông tin của nhóm

| Slide | Cần gì |
|---:|---|
| 1, 2 | Khoa, số nhóm, họ tên, MSSV, ảnh, phần việc của từng người |
| 3 | Đề tài, bộ dữ liệu có dùng cho môn khác không |

## Hình cho slide

Mười hình nằm ở `thuyet-trinh/hinh/`, vẽ riêng cho slide: khổ 9,5 × 5,1 inch, 1900 × 1020 px, chữ từ 18 pt, không có tiêu đề vì slide đã có. Đặt vừa khung 1366 × 729 px thì chữ lên slide đúng cỡ đó. Dữ liệu và màu giống bản trong `phan-tich/hinh/`, bản đó dùng cho báo cáo.

| File trong `hinh/` | Slide | Khác bản notebook |
|---|---:|---|
| `quy-trinh.png` | 6 | Không có bản notebook. Rút gọn từ hình quy trình của báo cáo, còn bảy bước và nhánh 30% tin để riêng |
| `02-pp-price_vnd.png` | 8 | Trung vị, trung bình ghi cạnh vạch, có đơn vị. Trục dọc không ghi số |
| `02-pp-log_gia.png` | 9 | Trục dưới ghi 1, 10, 100 tỷ thay cho giá trị log. Khung trục trùng từng pixel với hình của slide 8 |
| `04-box-house_type.png` | 10 | Không vẽ chấm ngoại lệ, có ghi chú. Trung vị ghi trên hộp |
| `05-them-bien.png` | 11 | Tên năm biến được chọn viết ngang, tám biến sau gộp một nhãn, vẫn đủ tám chấm |
| `06-he-so-bien-so.png` | 12 | Chữ to hơn |
| `06-he-so-quan.png` | 13 | Mười quận thay vì 22: chín quận có từ 150 tin trong tập xây dựng, thêm Quận 10 |
| `07-bac-rmse.png` | 14 | Tên hai đường ghi cạnh đường, chỉ ghi số ở các bậc cần nhìn |
| `07-residual-kiem-tra.png` | 15 | Khung trục tròn số, ghi chú số tin ngoài khung chuyển vào lời nói |
| `06-residual-da-bien-log-gia.png` | Hỏi đáp | Cùng khung trục với hình của slide 15, vẽ trên các tin đã học |

Vẽ lại, chạy từ thư mục đồ án:

```
python thuyet-trinh/ve_hinh.py                  # tất cả, gồm cả hình quy trình của báo cáo
python thuyet-trinh/ve_hinh.py 06-he-so-quan    # một hình
```

## Slide mẫu trên Canva

- Thiết kế: **Giá rao bán nhà ở TP.HCM: ba slide mẫu**, khổ 1920 × 1080, 3 trang.
- Link sửa: <https://www.canva.com/design/DAHejyZX0eM/edit>. Chỉ chủ tài khoản mở được, chưa chia sẻ cho ai.
- Trang 1 là slide 3, trang 2 là slide 4, trang 3 là slide 12 của kịch bản.
- Cách dựng slide mới: nhân bản trang có cùng kiểu bố cục, thay chữ, giữ nguyên vị trí các khối.

### Quy ước chung

Cỡ chữ trong Canva tính theo px của khổ 1920. Trên slide PowerPoint khổ 13,33 inch, 2 px bằng 1 pt.

| Khối | Font | Cỡ | Màu | Trái, trên (px) | Rộng (px) |
|---|---|---:|---|---|---:|
| Tiêu đề | Montserrat đậm | 72 px = 36 pt | `#222222` | 120, 80 | 1600 |
| Nội dung phụ, dòng cách đọc | Inter thường | 48 px = 24 pt | `#555555` | 120, 940 | 1500 |
| Số trang | Inter thường, căn phải | 36 px = 18 pt | `#555555` | 1680, 950 | 120 |

- Nền trắng. Lề trái, phải 120 px, lề trên 80 px. Mọi khối căn trái theo lề 120 px.
- Một màu nhấn `#0072B2`, trùng màu xanh của biểu đồ. Mỗi slide chỉ nhấn một thứ.
- Tiêu đề nằm trên một dòng, riêng slide mở đầu được hai dòng. Không animation, không khối trang trí, icon hay ảnh minh họa.
- Số trang ghi theo số slide trong kịch bản, là chữ gõ tay, nên phải sửa khi đổi thứ tự.

### Ba kiểu bố cục

| Kiểu | Khối riêng của kiểu | Dùng cho slide |
|---|---|---|
| **A. Câu hỏi** | Câu hỏi: Montserrat đậm 120 px, dòng 1,15, tại 120, 80, rộng 1680. Dòng dẫn: Inter 64 px, `#222222`, tại 120, 500. Dòng nhấn: Montserrat đậm 104 px, `#0072B2`, tại 120, 610 | 3, 18, và 1 khi thay nội dung bìa |
| **B. Con số lớn** | Con số: Montserrat đậm 300 px, `#0072B2`, tại 111, 240, lùi trái 9 px để nét chữ thẳng lề. Nhãn: Inter 64 px, `#222222`, tại 120, 616 | 4, 5, 7, 16 |
| **C. Một hình** | Hình: khung 1366 × 729 px tại 120, 190. Dưới hình là dòng cách đọc | 6, 8, 9, 10, 11, 12, 13, 14, 15 |

- Slide 17 dùng tiêu đề chung và ba dòng Inter 64 px, màu `#222222`, tại 120, bắt đầu từ 300, cách nhau 140 px.
- Slide 2 dùng tiêu đề chung và hai cột rộng 780 px, bắt đầu tại 120 và 1020.
- Hình trong trang 3 là bản notebook của `06-he-so-bien-so`, đã cắt phần tiêu đề ngay trong Canva. Thay bằng `hinh/06-he-so-bien-so.png` thì đặt vừa khung, không cần cắt.
