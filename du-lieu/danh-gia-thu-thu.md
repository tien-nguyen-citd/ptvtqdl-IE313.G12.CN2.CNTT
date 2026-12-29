# Đánh giá dữ liệu pha `thu-thu`

Sinh tự động bởi `thu-thap/danh_gia.py` từ `nha-o-ban-thu-thu.csv`, 2026-12-15T21:55:39+07:00.

## Số tin qua từng bước

| Bước | Số tin |
|---|---|
| Lấy về | 104 |
| Bỏ trùng mã tin | 0 |
| Bỏ tin không phải tin bán | 0 |
| Còn lại | 104 |
| Trong đó HCM | 59 |
| Trong đó HN | 45 |

## Tỉ lệ có giá trị của từng cột

Chỉ cột nhóm `goc` được tính vào số cột của cổng đi tiếp. Cột `suy-ra`, `phu`, `tham-do`, `meta` chỉ để tham khảo.

| Cột | Nhóm | Tất cả | HCM | HN |
|---|---|---|---|---|
| `city` | goc | **100%** | **100%** | **100%** |
| `district` | goc | **100%** | **100%** | **100%** |
| `ward` | goc | **100%** | **100%** | **100%** |
| `ward_new` | phu | 100% | 100% | 100% |
| `street` | goc | **94%** | **100%** | **87%** |
| `lat` | goc | **100%** | **100%** | **100%** |
| `lon` | goc | **100%** | **100%** | **100%** |
| `house_type` | goc | **100%** | **100%** | **100%** |
| `land_area_m2` | goc | **99%** | **100%** | **98%** |
| `living_area_m2` | goc | 35% | 44% | 22% |
| `width_m` | goc | **64%** | **71%** | 56% |
| `length_m` | goc | 50% | **63%** | 33% |
| `floors` | goc | 59% | **63%** | 53% |
| `bedrooms` | goc | **90%** | **100%** | **78%** |
| `toilets` | goc | 51% | **61%** | 38% |
| `legal_status` | goc | 58% | **68%** | 44% |
| `furnishing` | goc | 39% | 39% | 40% |
| `direction` | goc | 17% | 22% | 11% |
| `is_main_street` | goc | 45% | 54% | 33% |
| `features` | goc | 49% | 59% | 36% |
| `project_name` | goc | 4% | 3% | 4% |
| `is_broker` | goc | **100%** | **100%** | **100%** |
| `n_images` | goc | **100%** | **100%** | **100%** |
| `has_video` | goc | **100%** | **100%** | **100%** |
| `posted_at` | goc | **86%** | **86%** | **84%** |
| `refreshed_at` | goc | **100%** | **100%** | **100%** |
| `price_vnd` | goc | **100%** | **100%** | **100%** |
| `original_price_vnd` | tham-do | 70% | 66% | 76% |
| `price_per_m2_million` | tham-do | 99% | 100% | 98% |
| `days_listed` | suy-ra | 86% | 86% | 84% |
| `price_reduced` | suy-ra | 100% | 100% | 100% |
| `dist_center_km` | suy-ra | 100% | 100% | 100% |
| `n_features` | suy-ra | 100% | 100% | 100% |

## Giá rao bán

| | Số tin | Giá không hợp lệ | Nhỏ nhất (tỷ) | Trung vị (tỷ) | Lớn nhất (tỷ) |
|---|---|---|---|---|---|
| Tất cả | 104 | 1.0% | 0,76 | 7,99 | 79,00 |
| HCM | 59 | 1.7% | 0,76 | 7,89 | 26,00 |
| HN | 45 | 0.0% | 1,00 | 9,00 | 79,00 |

## Tin trùng

- Trùng mã tin, đã bỏ: 0 trên 104 tin lấy về (0.0%).
- Gần trùng, cùng city, ward, street, price_vnd, land_area_m2, bedrooms: 1 tin (1.0%). Chưa bỏ, để bước làm sạch xử lý.

## Trường cá nhân

- Cột có tên gợi tới thông tin cá nhân: không có.
- Chuỗi giống số điện thoại trong các cột chữ: 0 chỗ.

## Phân bố mẫu

- HCM: 5 quận, huyện. Huyện Bình Chánh 12, Huyện Củ Chi 12, Quận Tân Bình 12, Quận Tân Phú 12, Quận 10 11
- HN: 5 quận, huyện. Huyện Mê Linh 9, Huyện Sóc Sơn 9, Quận Cầu Giấy 9, Quận Hai Bà Trưng 9, Quận Long Biên 9
- Tin của môi giới: 79%.
- Số ngày từ lúc đăng: trung vị 18, lớn nhất 368.
- Giá trị còn ở dạng mã vì chưa có nhãn: không có.

## Cổng đi tiếp

| Điều kiện | Ngưỡng | Kết quả | Đạt |
|---|---|---|---|
| Số cột gốc có giá trị ở từ 60% số tin trở lên | Từ 15 trở lên | Tất cả: 16, HCM: 20, HN: 15 | Đạt |
| Tin có giá không hợp lệ | Dưới 5% | 1.0% | Đạt |
| Tin trùng, tính cả gần trùng | Dưới 5% | 1.0% | Đạt |
| Trường cá nhân | Không cần tới trường nào | Không lưu | Đạt |

**Kết luận: qua cổng.**
