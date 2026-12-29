# 4. Việc cần làm và cách chia

Phần code đã xong. Còn lại là đọc hình viết nhận định, rồi báo cáo, slide, video. Dưới đây là cách tôi đề xuất chia đôi, ông thấy chỗ nào không hợp thì nói để đổi.

## 1. Chia việc

| Việc | Ông | Tôi |
|---|---|---|
| Kiểm chứng độc lập mô hình | Tự viết code dựng lại mô hình | Đối chiếu kết quả |
| Nhận định theo hình | 8 hình: thăm dò và đọc hệ số | 9 hình: chọn biến và đánh giá |
| Báo cáo | Mô tả bộ dữ liệu, Phân tích thăm dò, các phụ lục | Giới thiệu, Phương pháp, Kết quả, Kết luận |
| Slide và lời nói | Slide 4, 5, 7, 8, 9, 10: dữ liệu, làm sạch, thăm dò | Các slide còn lại và demo |
| Đọc chéo | Đọc phần của tôi, hỏi chỗ không hiểu | Đọc phần của ông |
| Video | Cùng quay | Cùng quay |

Việc nào ai làm thì ghi đúng như vậy vào phụ lục phân công của báo cáo.

## 2. Mốc

| Khi nào | Ông làm |
|---|---|
| Trước buổi 10, dự kiến 04/01 | Đọc tài liệu, chạy lại được notebook 08, viết nhận định cho 3 hình có dấu ★ ở mục 4 |
| 07/01 | Xong 8 nhận định và notebook kiểm chứng |
| 13/01 | Xong bản cuối báo cáo và slide |
| 15/01 | Quay xong video |
| 18/01 | Nộp |

Các mốc từ 13/01 có thể chỉnh lại sau buổi 10.

## 3. Kiểm chứng độc lập mô hình

**Mục đích**: hai người viết code riêng mà ra cùng kết quả thì nhiều khả năng kết quả đúng. Thầy khuyên cách này ở buổi 9. Làm xong ông cũng nắm được mô hình để trả lời câu hỏi.

**Luật**: chưa đọc code trong `phan-tich/mo_hinh.py`, là chỗ tôi viết phần dựng mô hình, và trong notebook 05, 06, 07 cho tới khi xong. Dùng AI hỗ trợ viết code thì được, nhưng đừng đưa các file đó cho nó.

Tạo `phan-tich/kiem-chung.ipynb` và làm theo mô tả:

1. Đọc `../du-lieu/nha-o-ban-sach.csv`. Giữ nguyên thứ tự dòng, không lọc gì thêm.
2. Chia bằng `train_test_split` với `test_size=0.3`, `random_state=42`.
3. Dùng 5 cột: `land_area_m2`, `district`, `house_type`, `floors`, `bedrooms`.
4. Điền ô trống của ba cột số bằng trung vị **của tập xây dựng**.
5. Lấy log10 của diện tích đất và của giá.
6. Đổi `district` và `house_type` thành các cột 0/1.
7. Fit `LinearRegression` trên tập xây dựng để dự đoán log giá.
8. Dự đoán trên tập kiểm tra, đổi ngược bằng lũy thừa của 10, chia một tỷ để ra tỷ đồng.
9. Tính RMSE, MAE, R² theo tỷ đồng, và trung vị của sai số phần trăm.

Kết quả phải khớp:

| Chỗ kiểm | Giá trị |
|---|---|
| Số tin mỗi tập | 3.097 và 1.328 |
| Trung vị của diện tích đất, số tầng, số phòng ngủ | 56, 3, 3 |
| Nhà ngõ, hẻm ở Quận Bình Tân, 56 m², 3 tầng, 3 phòng ngủ | 4,66 tỷ |
| RMSE | 3,76 tỷ |
| MAE | 1,90 tỷ |
| R² | 0,805 |
| Sai số phần trăm điển hình | 18,1% |

Bước chuẩn hóa z-score bỏ qua được, vì ở bậc 1 nó không làm đổi giá dự đoán.

Lệch thì xem lại bước 4 và bước 8 trước. Vẫn lệch thì gửi tôi, hai người cùng dò.

## 4. Nhận định cho 8 hình

Viết vào `nhan-dinh.md` ở thư mục ngoài cùng, đã có sẵn tiêu đề từng hình. **Giữ nguyên dòng tiêu đề**, chỉ viết bên dưới.

Mỗi hình viết 2 tới 4 câu, đủ ba ý:

1. **Thấy gì**, kèm con số.
2. **Nghĩa là gì** với bài toán dự đoán giá.
3. **Kéo theo điều gì** cho bước sau, hoặc cho người mua, người bán.

| Hình | Câu hỏi gợi ý | Lấy số ở đâu trong `so-lieu.json` |
|---|---|---|
| ★ [02-pp-price_vnd](../phan-tich/hinh/02-pp-price_vnd.png) | Phần đông nhà rao ở mức giá nào? Trung bình và trung vị cách nhau bao nhiêu, vì sao? | `02-tham-do-don-bien`, mục `so_do.price_vnd` |
| [02-pp-log_gia](../phan-tich/hinh/02-pp-log_gia.png) | Hình dạng khác hình trên ở đâu? Điều đó ủng hộ lựa chọn nào của mô hình? | `02-tham-do-don-bien`, mục `gia_va_log_gia` |
| [02-khuyet](../phan-tich/hinh/02-khuyet.png) | Người đăng hay bỏ trống thông tin gì? Thông tin nào người mua cần mà thiếu nhiều? | `02-tham-do-don-bien`, mục `ti_le_khuyet` |
| ★ [03-heatmap](../phan-tich/hinh/03-heatmap.png) | Biến nào đi cùng giá rõ nhất? Cặp biến đầu vào nào mang thông tin trùng nhau? | `03-tham-do-bien-so`, mục `tuong_quan`. Các cặp biến đầu vào đọc trên hình |
| [04-box-house_type](../phan-tich/hinh/04-box-house_type.png) | Bốn loại nhà khác nhau về mức giá, hay cả về độ phân tán? Hộp nào chồng lên nhau? | Bài 1 ở cuối [file 2](2-on-lai-kien-thuc.md) |
| [04-eta2](../phan-tich/hinh/04-eta2.png) | Biến nào tách giá tốt, biến nào gần như không? Có gì trái với ông nghĩ ban đầu không? | `04-tham-do-bien-phan-loai`, mục `anova` |
| [06-he-so-bien-so](../phan-tich/hinh/06-he-so-bien-so.png) | Giải thích một con số cho người không học thống kê thế nào? Con số nào phải nói kèm điều kiện? | `06-mo-hinh`, mục `doc_he_so.bien_so` |
| ★ [06-he-so-quan](../phan-tich/hinh/06-he-so-quan.png) | Thứ tự này khác thứ tự giá trung vị ở [04-box-district](../phan-tich/hinh/04-box-district.png) ở đâu, vì sao? Quận nào cần dè dặt khi nói? | `06-mo-hinh`, mục `doc_he_so.quan` |

Phần này tự viết, không dùng AI, lý do ở mục 7 của [file 3](3-yeu-cau-mon-hoc.md). Viết chưa hay cũng không sao, miễn là ông tự nói lại được khi bị hỏi.

**Xem thử**: chạy lại notebook tương ứng thì nhận định hiện ngay dưới hình, ví dụ:

```sh
cd phan-tich
python dung_notebook.py 02-tham-do-don-bien
```

Tôi viết 9 hình còn lại: `05-dang-bien`, `05-them-bien`, `06-residual-da-bien-log-gia`, `06-phan-phoi-da-bien-log-gia`, `07-bac-rmse`, `07-so-sanh`, `07-du-doan-thuc-te`, `07-sai-so-theo-gia`, `07-residual-kiem-tra`.

## 5. Báo cáo và slide, sau buổi 10

Hai bản nháp dưới đây viết trước buổi 10, nên coi là khung để sửa:

- [Dàn ý báo cáo](../bao-cao/dan-y.md): phần của ông là mục 2, mục 4 và hai phụ lục, khoảng 3,5 trang chưa tính phụ lục. Đã có sẵn hai đoạn mẫu, các bảng, số liệu.
- [Kịch bản thuyết trình](../thuyet-trinh/kich-ban.md): có lời nói mẫu và câu hỏi dễ bị hỏi cho từng slide. Chỗ ghi `[CẦN NHẬN ĐỊNH: …]` sẽ lấy từ `nhan-dinh.md` của hai người. Slide 12, 13 do tôi nói nhưng dùng nhận định của ông.

## 6. Gửi lại cho tôi

- Chỉ gửi hai file: `nhan-dinh.md` và `kiem-chung.ipynb`. Tôi ghép vào bản chung.
- **Đừng sửa các file khác.** Thấy lỗi hay muốn đổi gì thì nhắn tôi tên file và chỗ cần sửa, để hai người không lệch bản.
- Muốn thử nghiệm thì tạo notebook mới.
- Có thay đổi lớn, nhất là sau buổi 10, tôi sẽ gửi bản zip mới.

Kẹt chỗ nào quá nửa tiếng thì nhắn tôi luôn.
