# Đánh giá dữ liệu pha `thu-du`

Sinh tự động bởi `thu-thap/danh_gia.py` từ `nha-o-ban-thu-du.csv`, 2026-12-15T22:14:42+07:00.

## Số tin qua từng bước

| Bước | Số tin |
|---|---|
| Lấy về | 6587 |
| Bỏ trùng mã tin | 0 |
| Bỏ tin không phải tin bán | 0 |
| Còn lại | 6587 |
| Trong đó HCM | 4569 |
| Trong đó HN | 2018 |

## Tỉ lệ có giá trị của từng cột

Chỉ cột nhóm `goc` được tính vào số cột của cổng đi tiếp. Cột `suy-ra`, `phu`, `tham-do`, `meta` chỉ để tham khảo.

| Cột | Nhóm | Tất cả | HCM | HN |
|---|---|---|---|---|
| `city` | goc | **100%** | **100%** | **100%** |
| `district` | goc | **100%** | **100%** | **100%** |
| `ward` | goc | **100%** | **100%** | **100%** |
| `ward_new` | phu | 100% | 100% | 100% |
| `street` | goc | **95%** | **99%** | **84%** |
| `lat` | goc | **100%** | **100%** | **100%** |
| `lon` | goc | **100%** | **100%** | **100%** |
| `house_type` | goc | **100%** | **100%** | **100%** |
| `land_area_m2` | goc | **99%** | **100%** | **97%** |
| `living_area_m2` | goc | 40% | 49% | 19% |
| `width_m` | goc | **67%** | **77%** | 43% |
| `length_m` | goc | 56% | **74%** | 13% |
| `floors` | goc | **75%** | **73%** | **81%** |
| `bedrooms` | goc | **88%** | **99%** | **62%** |
| `toilets` | goc | 54% | **68%** | 23% |
| `legal_status` | goc | **68%** | **72%** | 58% |
| `furnishing` | goc | 49% | 45% | 60% |
| `direction` | goc | 20% | 25% | 8% |
| `is_main_street` | goc | 45% | 56% | 20% |
| `features` | goc | 45% | 57% | 17% |
| `project_name` | goc | 2% | 2% | 2% |
| `is_broker` | goc | **100%** | **100%** | **100%** |
| `n_images` | goc | **100%** | **100%** | **100%** |
| `has_video` | goc | **100%** | **100%** | **100%** |
| `posted_at` | goc | **85%** | **83%** | **89%** |
| `refreshed_at` | goc | **100%** | **100%** | **100%** |
| `price_vnd` | goc | **100%** | **100%** | **100%** |
| `original_price_vnd` | tham-do | 62% | 58% | 70% |
| `price_per_m2_million` | tham-do | 99% | 100% | 97% |
| `days_listed` | suy-ra | 85% | 83% | 89% |
| `price_reduced` | suy-ra | 100% | 100% | 100% |
| `dist_center_km` | suy-ra | 100% | 100% | 100% |
| `n_features` | suy-ra | 100% | 100% | 100% |

## Giá rao bán

| | Số tin | Giá không hợp lệ | Nhỏ nhất (tỷ) | Trung vị (tỷ) | Lớn nhất (tỷ) |
|---|---|---|---|---|---|
| Tất cả | 6587 | 0.7% | 0,01 | 6,85 | 520,00 |
| HCM | 4569 | 1.1% | 0,20 | 6,00 | 333,33 |
| HN | 2018 | 0.0% | 0,01 | 9,50 | 520,00 |

## Tin trùng

- Trùng mã tin, đã bỏ: 0 trên 6587 tin lấy về (0.0%).
- Gần trùng, cùng city, ward, street, price_vnd, land_area_m2, bedrooms: 91 tin (1.4%). Chưa bỏ, để bước làm sạch xử lý.

## Trường cá nhân

- Cột có tên gợi tới thông tin cá nhân: không có.
- Chuỗi giống số điện thoại trong các cột chữ: 0 chỗ.

## Phân bố mẫu

- HCM: 22 quận, huyện. Quận Bình Tân 500, Quận 12 400, Quận Gò Vấp 400, Quận 8 350, Quận Tân Phú 350, Thành phố Thủ Đức 350, Quận Bình Thạnh 300, Quận 7 250, Quận Tân Bình 250, Huyện Hóc Môn 200, Huyện Nhà Bè 150, Quận 6 150 …
- HN: 26 quận, huyện. Quận Long Biên 287, Quận Đống Đa 223, Quận Hai Bà Trưng 218, Quận Hoàng Mai 183, Quận Cầu Giấy 169, Quận Hà Đông 135, Quận Thanh Xuân 129, Quận Ba Đình 100, Quận Nam Từ Liêm 92, Huyện Đông Anh 90, Huyện Thanh Trì 87, Quận Tây Hồ 71 …
- Tin của môi giới: 87%.
- Số ngày từ lúc đăng: trung vị 14, lớn nhất 368.
- Giá trị còn ở dạng mã vì chưa có nhãn: không có.

## Cổng đi tiếp

| Điều kiện | Ngưỡng | Kết quả | Đạt |
|---|---|---|---|
| Số cột gốc có giá trị ở từ 60% số tin trở lên | Từ 15 trở lên | Tất cả: 18, HCM: 20, HN: 16 | Đạt |
| Tin có giá không hợp lệ | Dưới 5% | 0.7% | Đạt |
| Tin trùng, tính cả gần trùng | Dưới 5% | 1.4% | Đạt |
| Trường cá nhân | Không cần tới trường nào | Không lưu | Đạt |

**Kết luận: qua cổng.**
