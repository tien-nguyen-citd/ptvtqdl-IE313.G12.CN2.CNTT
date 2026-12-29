# Đối chiếu với tin gốc trên Nhà Tốt

Ngày mở trang đã ghi nhận theo giờ Việt Nam: 2026-12-19. Seed `20261215`. Mẫu 40 tin. Số tin thiếu thời điểm mở: 1.

## Trạng thái theo thành phố

| Thành phố | hien_thi | da_go | khong_mo_duoc |
| --- | --- | --- | --- |
| HCM | 26 | 2 | 0 |
| HN | 9 | 3 | 0 |
| Tổng | 35 | 5 | 0 |

## Tỷ lệ khớp theo trường

Bảng đếm kết quả trên toàn mẫu. Tin không có chữ trang để so được tính vào `chi_du_lieu` hoặc `trong` tùy trường. Tỷ lệ khớp bằng số ô `khop` chia cho tổng số ô `khop` và `lech`.

| Trường | khop | lech | chi_du_lieu | chi_trang | trong | Tỷ lệ khớp |
| --- | --- | --- | --- | --- | --- | --- |
| price_vnd | 34 | 1 | 5 | 0 | 0 | 34/35 (97.14%) |
| land_area_m2 | 34 | 0 | 5 | 0 | 1 | 34/34 (100.00%) |
| width_m | 26 | 0 | 2 | 0 | 12 | 26/26 (100.00%) |
| length_m | 22 | 0 | 1 | 0 | 17 | 22/22 (100.00%) |
| floors | 27 | 0 | 4 | 0 | 9 | 27/27 (100.00%) |
| bedrooms | 31 | 0 | 3 | 0 | 6 | 31/31 (100.00%) |
| toilets | 20 | 0 | 1 | 0 | 19 | 20/20 (100.00%) |
| legal_status | 22 | 0 | 3 | 0 | 15 | 22/22 (100.00%) |
| house_type | 35 | 0 | 5 | 0 | 0 | 35/35 (100.00%) |
| Chung | 251 | 1 | 29 | 0 | 79 | 251/252 (99.60%) |

## Các tin có giá trị lệch

| Mã tin | Trường | Dữ liệu | Trang | Nhãn thời gian |
| --- | --- | --- | --- | --- |
| 136372716 | price_vnd | 1900000000 | 1,8 tỷ | Cập nhật 6 ngày trước |

## Nhãn vị trí của tin còn hiển thị

| is_main_street | house_type | Nhãn trên trang | Số tin |
| --- | --- | --- | --- |
| (trống) | Nhà mặt phố, mặt tiền | Hẻm xe hơi | 2 |
| (trống) | Nhà mặt phố, mặt tiền | Nhà mặt phố, mặt tiền | 8 |
| (trống) | Nhà ngõ, hẻm | Hẻm xe hơi | 3 |
| (trống) | Nhà ngõ, hẻm | Nhà ngõ, hẻm | 4 |
| (trống) | Nhà phố liền kề | (trống) | 1 |
| 0 | Nhà ngõ, hẻm | Nhà ngõ, hẻm | 1 |
| 1 | Nhà mặt phố, mặt tiền | Hẻm xe hơi | 2 |
| 1 | Nhà mặt phố, mặt tiền | Nhà mặt phố, mặt tiền | 2 |
| 1 | Nhà ngõ, hẻm | Hẻm xe hơi | 7 |
| 1 | Nhà ngõ, hẻm | Nhà ngõ, hẻm | 5 |

## Nhãn người đăng của tin còn hiển thị

| is_broker | Nhãn trên trang | Số tin |
| --- | --- | --- |
| 0 | Cá nhân | 3 |
| 1 | (trống) | 18 |
| 1 | Môi Giới | 14 |

## Nhãn phòng vệ sinh của tin trong mẫu có mã 7

| Mã tin | toilets | Nhãn trên trang |
| --- | --- | --- |
| 135938485 | 7 | Nhiều hơn 6 phòng |
| 136006192 | 7 | Nhiều hơn 6 phòng |

## Ghi chú khi kiểm tra lại

Thêm bằng tay sau khi đọc lại chữ trang của cả 35 tin hiển thị, trước khi xóa chữ trang.

- Tin `136372716`: trang ghi "Giá 1,8 tỷ, đã giảm 100 triệu, giá cũ 1,9 tỷ". Giá trong dữ liệu là giá trước lần giảm này.
- Nhãn người đăng trống ở 18 tin có `is_broker` = 1. Trong đó 16 tin có khối người đăng ghi "Tham gia: từ tháng …" và "Chuyên: <khu vực>" thay cho chữ "Môi Giới", 2 tin không tách được khối người đăng. Không tin nào có nhãn "Đối tác".
- Trang không có ô thông số riêng cho vị trí. Cột nhãn vị trí lấy từ "Loại hình nhà ở" và "Đặc điểm nhà/đất", nên không có nhãn nào ứng với cờ `is_main_street`.
- Một bộ đọc viết riêng, không dùng code của `doi_chieu.py`, cho cùng kết quả ở mọi ô: 251/252.
