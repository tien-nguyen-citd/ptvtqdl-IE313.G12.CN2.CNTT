# Bảng 1. Mô tả bộ dữ liệu

| STT | Tên cột | Kiểu | Phạm vi | Giải thích |
| --- | --- | --- | --- | --- |
| 1 | list_id | Int | 83.600.691 – 136.414.103 | Mã tin trên Nhà Tốt, để đối chiếu với tin gốc. |
| 2 | city | Object | HCM | Thành phố nơi có nhà được rao bán, với HCM là TP.HCM. |
| 3 | district | Object | 22 nhóm (ví dụ “Quận Bình Tân”, “Quận Gò Vấp”, “Quận 12”) | Quận, huyện theo địa giới trước khi sắp xếp. |
| 4 | ward | Object | 158 giá trị khác nhau | Phường, xã theo địa giới trước khi sắp xếp. |
| 5 | ward_new | Object | 101 giá trị khác nhau | Phường, xã theo địa giới sau khi sắp xếp. |
| 6 | street | Object | 1.259 giá trị khác nhau | Tên đường, không có số nhà. |
| 7 | lat | Float | 10,377 – 11,115 độ | Vĩ độ làm tròn đến ba chữ số thập phân. |
| 8 | lon | Float | 106,384 – 106,973 độ | Kinh độ làm tròn đến ba chữ số thập phân. |
| 9 | house_type | Object | “Nhà biệt thự”, “Nhà mặt phố, mặt tiền”, “Nhà ngõ, hẻm”, “Nhà phố liền kề” | Loại hình nhà ở. |
| 10 | land_area_m2 | Float | 10 – 1.000 m² | Diện tích đất. Ô trống hoặc ghi nhầm bằng chiều dài thì đã điền bằng chiều ngang nhân chiều dài. |
| 11 | living_area_m2 | Float | 10 – 1.800 m² | Diện tích sử dụng do người đăng ghi, có thể là diện tích đất hoặc tổng diện tích sàn. |
| 12 | width_m | Float | 2 – 43 m | Chiều ngang (m). |
| 13 | length_m | Float | 2 – 72 m | Chiều dài (m). |
| 14 | floors | Int | 1 – 12 tầng | Tổng số tầng. |
| 15 | bedrooms | Int | 1 – 11 (11: nhiều hơn 10 phòng) | Số phòng ngủ, với mã 11 nghĩa là “Nhiều hơn 10 phòng” theo nhãn trên trang tin. |
| 16 | toilets | Int | 1 – 7 (7: nhiều hơn 6 phòng) | Số phòng vệ sinh, với mã 7 nghĩa là “Nhiều hơn 6 phòng” theo nhãn trên trang tin. |
| 17 | legal_status | Object | “Giấy tờ viết tay”, “Không có sổ”, “Sổ chung / công chứng vi bằng”, “Đang chờ sổ”, “Đã có sổ” | Giấy tờ pháp lý. |
| 18 | furnishing | Object | “Bàn giao thô”, “Hoàn thiện cơ bản”, “Nội thất cao cấp”, “Nội thất đầy đủ” | Tình trạng nội thất. |
| 19 | direction | Object | 8 nhóm (ví dụ “Hướng Đông Nam”, “Hướng Đông”, “Hướng Đông Bắc”) | Hướng cửa chính. |
| 20 | is_main_street | Int | 0, 1 (có ô trống) | Cờ của trang đăng tin, chưa rõ nghĩa vì trang tin không hiển thị ô thông tin tương ứng. |
| 21 | features | Object | 47 nhóm (ví dụ “Hẻm xe hơi”, “Hẻm xe hơi; Nhà nở hậu”, “Nhà nở hậu”) | Đặc điểm nhà, đất, nhiều giá trị cách nhau bởi dấu chấm phẩy. |
| 22 | project_name | Object | 48 giá trị khác nhau | Tên dự án, khu dân cư, nếu có. |
| 23 | is_broker | Int | 0, 1 | Giá trị 1 cho biết tin của môi giới hoặc doanh nghiệp. |
| 24 | n_images | Int | 0 – 15 ảnh | Số ảnh của tin. |
| 25 | has_video | Int | 0, 1 | Giá trị 1 cho biết tin có video. |
| 26 | posted_at | Datetime | 20/07/2026 – 15/12/2026 | Thời điểm đăng lần đầu, giờ Việt Nam. |
| 27 | refreshed_at | Datetime | 17/11/2026 – 15/12/2026 | Thời điểm đẩy tin gần nhất, giờ Việt Nam. |
| 28 | price_vnd | Int | 0,5 – 95 tỷ đồng | Giá rao bán tính bằng đồng, dùng làm biến mục tiêu. |
| 29 | original_price_vnd | Int | 2,65 triệu đồng – 125 tỷ đồng | Giá trước lần đổi giá gần nhất, có thể trùng với giá rao hiện tại. Chỉ dùng để thăm dò và loại khỏi mô hình để tránh rò rỉ biến mục tiêu. |
| 30 | price_per_m2_million | Float | 2,358 – 804,167 triệu đồng/m² | Giá trên mỗi mét vuông do trang đăng tin tính. Chỉ dùng để thăm dò và loại khỏi mô hình để tránh rò rỉ biến mục tiêu. |
| 31 | days_listed | Float | 0,3 – 148,5 ngày | Tính số ngày từ khi đăng lần đầu đến khi thu thập để xét giá theo thời gian tin đã đăng. |
| 32 | price_reduced | Int | 0, 1 | So sánh giá rao hiện tại với giá trước lần đổi gần nhất để nhận diện tin đã giảm giá. Giá trị là 1 khi có cả hai mức giá và giá hiện tại thấp hơn, các trường hợp còn lại là 0. |
| 33 | dist_center_km | Float | 0,13 – 49,74 km | Tính khoảng cách đường chim bay theo công thức Haversine từ tọa độ nhà đến Chợ Bến Thành để xét giá theo vị trí. |
| 34 | n_features | Int | 0 – 5 đặc điểm | Đếm các đặc điểm nhà, đất được ghi trên tin để so sánh mức độ chi tiết của mô tả. |
| 35 | feat_hem_xe_hoi | Int | 0, 1 | Giá trị là 1 nếu tin ghi đặc điểm “Hẻm xe hơi”, ngược lại là 0, kể cả tin không ghi đặc điểm nào. Dùng cờ này để phân nhóm tin theo đặc điểm đó. |
| 36 | feat_nha_no_hau | Int | 0, 1 | Giá trị là 1 nếu tin ghi đặc điểm “Nhà nở hậu”, ngược lại là 0, kể cả tin không ghi đặc điểm nào. Dùng cờ này để phân nhóm tin theo đặc điểm đó. |
| 37 | feat_nha_top_hau | Int | 0, 1 | Giá trị là 1 nếu tin ghi đặc điểm “Nhà tóp hậu”, ngược lại là 0, kể cả tin không ghi đặc điểm nào. Dùng cờ này để phân nhóm tin theo đặc điểm đó. |
| 38 | feat_nha_dinh_quy_hoach_lo_gioi | Int | 0, 1 | Giá trị là 1 nếu tin ghi đặc điểm “Nhà dính quy hoạch / lộ giới”, ngược lại là 0, kể cả tin không ghi đặc điểm nào. Dùng cờ này để phân nhóm tin theo đặc điểm đó. |
| 39 | feat_nha_chua_hoan_cong | Int | 0, 1 | Giá trị là 1 nếu tin ghi đặc điểm “Nhà chưa hoàn công”, ngược lại là 0, kể cả tin không ghi đặc điểm nào. Dùng cờ này để phân nhóm tin theo đặc điểm đó. |
| 40 | feat_nha_nat | Int | 0, 1 | Giá trị là 1 nếu tin ghi đặc điểm “Nhà nát”, ngược lại là 0, kể cả tin không ghi đặc điểm nào. Dùng cờ này để phân nhóm tin theo đặc điểm đó. |
| 41 | feat_dat_chua_chuyen_tho | Int | 0, 1 | Giá trị là 1 nếu tin ghi đặc điểm “Đất chưa chuyển thổ”, ngược lại là 0, kể cả tin không ghi đặc điểm nào. Dùng cờ này để phân nhóm tin theo đặc điểm đó. |
| 42 | feat_hien_trang_khac | Int | 0, 1 | Giá trị là 1 nếu tin ghi đặc điểm “Hiện trạng khác”, ngược lại là 0, kể cả tin không ghi đặc điểm nào. Dùng cờ này để phân nhóm tin theo đặc điểm đó. |
| 43 | is_price_not_valid | Int | 0 | Cờ báo giá không hợp lệ của trang, với 0 là không gắn cờ và 1 là có gắn cờ. |
| 44 | ad_type | Object | s | Mã loại tin, trong đó s là tin bán. |
| 45 | crawled_at | Datetime | 15/12/2026 – 15/12/2026 | Thời điểm thu thập, giờ Việt Nam. |

## Thống kê chung

Bộ dữ liệu gồm 4.425 dòng và 45 cột.

| Kiểu | Số cột | Ý nghĩa |
| --- | --- | --- |
| Int | 21 | Số nguyên |
| Float | 9 | Số thực |
| Object | 12 | Văn bản |
| Datetime | 3 | Ngày và giờ |

| Nhóm | Số cột | Ý nghĩa |
| --- | --- | --- |
| goc | 26 | Thông tin gốc từ tin đăng |
| suy-ra | 12 | Thông tin tính hoặc tách từ các trường gốc |
| phu | 1 | Thông tin bổ sung để phân nhóm |
| tham-do | 2 | Thông tin chỉ dùng để thăm dò |
| meta | 4 | Thông tin định danh và kiểm tra |

### Ô khuyết

Bảng ghi số ô khuyết và tỉ lệ trên 4.425 dòng của các cột có ô khuyết.

| Tên cột | Số ô khuyết | Tỉ lệ |
| --- | --- | --- |
| ward | 3 | 0,07% |
| ward_new | 1 | 0,02% |
| street | 36 | 0,81% |
| lat | 4 | 0,09% |
| lon | 4 | 0,09% |
| land_area_m2 | 9 | 0,20% |
| living_area_m2 | 2.266 | 51,21% |
| width_m | 1.038 | 23,46% |
| length_m | 1.159 | 26,19% |
| floors | 1.190 | 26,89% |
| bedrooms | 37 | 0,84% |
| toilets | 1.409 | 31,84% |
| legal_status | 1.224 | 27,66% |
| furnishing | 2.444 | 55,23% |
| direction | 3.323 | 75,10% |
| is_main_street | 1.945 | 43,95% |
| features | 1.882 | 42,53% |
| project_name | 4.341 | 98,10% |
| posted_at | 752 | 16,99% |
| original_price_vnd | 1.859 | 42,01% |
| price_per_m2_million | 9 | 0,20% |
| days_listed | 752 | 16,99% |
| dist_center_km | 4 | 0,09% |

## Dữ liệu bổ sung

Các cột dưới đây nằm ở tệp riêng, dùng cho phần phân tích mở rộng, không vào mô hình chính.

### Tiện ích quanh nhà, từ OpenStreetMap

Tệp `tien-ich-theo-tin.csv` gồm 4.425 dòng, mỗi dòng một tin, khóa `list_id`.

| STT | Tên cột | Kiểu | Phạm vi | Giải thích | Ô trống |
| --- | --- | --- | --- | --- | --- |
| 1 | dist_school_km | Float | 0,003 – 7,385 km | Khoảng cách đường chim bay tới trường học, mẫu giáo gần nhất. | 4 |
| 2 | n_school_1km | Int | 0 – 48 điểm | Số điểm trường học, mẫu giáo trong bán kính 1 km. | 4 |
| 3 | dist_university_km | Float | 0,013 – 41,113 km | Khoảng cách đường chim bay tới đại học gần nhất. | 4 |
| 4 | n_university_1km | Int | 0 – 8 điểm | Số điểm đại học trong bán kính 1 km. | 4 |
| 5 | dist_hospital_km | Float | 0,011 – 8,87 km | Khoảng cách đường chim bay tới bệnh viện gần nhất. | 4 |
| 6 | n_hospital_1km | Int | 0 – 20 điểm | Số điểm bệnh viện trong bán kính 1 km. | 4 |
| 7 | dist_market_km | Float | 0,009 – 8,252 km | Khoảng cách đường chim bay tới chợ, siêu thị gần nhất. | 4 |
| 8 | n_market_1km | Int | 0 – 52 điểm | Số điểm chợ, siêu thị trong bán kính 1 km. | 4 |
| 9 | dist_mall_km | Float | 0,016 – 22,096 km | Khoảng cách đường chim bay tới trung tâm thương mại gần nhất. | 4 |
| 10 | n_mall_1km | Int | 0 – 11 điểm | Số điểm trung tâm thương mại trong bán kính 1 km. | 4 |
| 11 | dist_convenience_km | Float | 0,005 – 14,921 km | Khoảng cách đường chim bay tới cửa hàng tiện lợi gần nhất. | 4 |
| 12 | n_convenience_1km | Int | 0 – 73 điểm | Số điểm cửa hàng tiện lợi trong bán kính 1 km. | 4 |
| 13 | dist_park_km | Float | 0,01 – 9,908 km | Khoảng cách đường chim bay tới công viên gần nhất. | 4 |
| 14 | n_park_1km | Int | 0 – 46 điểm | Số điểm công viên trong bán kính 1 km. | 4 |
| 15 | dist_metro_km | Float | 0,247 – 49,621 km | Khoảng cách đường chim bay tới ga metro đang chạy gần nhất. | 4 |
| 16 | n_metro_1km | Int | 0 – 2 điểm | Số điểm ga metro đang chạy trong bán kính 1 km. | 4 |

### Độ rộng hẻm, đường trước nhà

Tệp `do-rong-duong.csv` gồm 3.100 dòng, mỗi dòng một tin, khóa `list_id`.

| STT | Tên cột | Kiểu | Phạm vi | Giải thích | Ô trống |
| --- | --- | --- | --- | --- | --- |
| 1 | road_width_m | Float | 1,5 – 32 m | Độ rộng hẻm hoặc đường trước nhà, rút từ tiêu đề và mô tả của tin. Ô trống là tin không ghi. | 2.126 |
| 2 | road_type | Object | “duong”, “hem” | Độ rộng nói về hẻm (hem) hay đường (duong). | 2.126 |
