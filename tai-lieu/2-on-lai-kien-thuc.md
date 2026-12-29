# 2. Ôn lại kiến thức qua chính đồ án

Mỗi mục là một khái niệm có dùng trong đồ án, giải thích bằng số và hình của đồ án. Không cần đọc một mạch, quên chỗ nào thì tra chỗ đó.

| Muốn ôn | Mục | Notebook | Xem lại trên lớp |
|---|---|---|---|
| Phân phối, trung vị, log, box plot | 1, 2 | 02 | Buổi 6, chương 5 |
| Tương quan, p-value, heatmap, regplot | 3 | 03 | Buổi 7, chương 5 |
| ANOVA, η², pivot | 4 | 04 | Buổi 7, chương 5. η² lớp không học |
| Hồi quy, z-score, one-hot, Pipeline, đa thức | 5, 6 | 06 | Buổi 4 chương 2, buổi 8 chương 6 |
| MSE, R², chia tập, kiểm tra chéo | 7, 8 | 05, 07 | Buổi 9, chương 6 và 7 |
| Quá khớp, Ridge, Grid Search, residual plot | 9, 10 | 06, 07 | **Lớp chưa học**, nhóm làm trước theo slide chương 6, 7 |

Cuối file có ba bài tự làm kèm đáp án.

## 1. Phân phối, trung vị và log

![Phân phối giá rao bán](../phan-tich/hinh/02-pp-price_vnd.png)

**Phân phối** cho biết các giá trị tập trung ở đâu, trải rộng tới đâu. Hình trên là đường mật độ (KDE), hiểu như histogram được vẽ mượt: chỗ nào đường cao thì chỗ đó nhiều tin.

- **Trung bình** cộng hết rồi chia đều. Vài căn rất đắt là đủ kéo nó lên. Giá có trung bình 8,02 tỷ.
- **Trung vị** là giá của tin đứng giữa khi xếp từ rẻ tới đắt. Vài căn rất đắt không ảnh hưởng tới nó. Giá có trung vị 6,00 tỷ.
- **Độ lệch** (skewness) đo mức mất cân đối, bằng 0 là đối xứng. Số dương là đuôi dài về bên phải, gọi là **lệch phải**. Giá có độ lệch 4,70.

**Lấy log10** nghĩa là đổi từ “bao nhiêu” sang “gấp mấy lần 10”. Tính bằng đồng thì 1 tỷ, 10 tỷ, 100 tỷ thành 9, 10, 11, cách đều nhau. Cách nhìn này hợp với giá nhà: chênh 1 tỷ là rất lớn với căn 2 tỷ, nhưng không đáng kể với căn 50 tỷ. Sau khi lấy log, độ lệch còn 0,05, xem [02-pp-log_gia](../phan-tich/hinh/02-pp-log_gia.png).

## 2. Box plot

![Box plot theo loại hình nhà](../phan-tich/hinh/04-box-house_type.png)

- **Hộp** chứa một nửa số tin ở giữa, từ phân vị 25 (Q1) tới phân vị 75 (Q3). Bề rộng hộp là IQR.
- **Vạch đậm** trong hộp là trung vị.
- **Râu** kéo dài tối đa 1,5 lần IQR. Chấm nằm ngoài râu là **ngoại lệ**.

Ngoại lệ không có nghĩa là dữ liệu sai. Một căn biệt thự 40 tỷ có thể hoàn toàn thật.

Để ý trục giá của hình này theo **thang log**: khoảng cách từ 1 lên 10 tỷ bằng khoảng cách từ 10 lên 100 tỷ.

Khi so các nhóm, nhìn hai thứ: vạch trung vị lệch nhau bao nhiêu, và các hộp chồng lên nhau nhiều hay ít.

## 3. Tương quan giữa hai biến số

**Hệ số Pearson r** nằm từ −1 tới 1.

- Dấu cho biết chiều: dương là cùng tăng, âm là một bên tăng thì bên kia giảm.
- Độ lớn cho biết các điểm bám sát **một đường thẳng** tới mức nào. Thang thầy dùng: dưới 0,3 là không rõ ràng, 0,3 tới 0,5 là yếu, 0,5 tới 0,8 là vừa, từ 0,8 là mạnh.
- Ví dụ: diện tích đất với giá có r = 0,55, mức vừa.

**p-value** trả lời câu: “nếu thật ra hai biến không liên quan, khả năng thấy kết quả mạnh cỡ này do ngẫu nhiên là bao nhiêu?”. Dưới 0,05 thì gọi là có ý nghĩa thống kê.

Hai cái bẫy:

1. Có hàng nghìn tin thì quan hệ rất yếu cũng cho p-value rất nhỏ. Phải nhìn cả r.
2. Tương quan **không phải** nhân quả.

### Heatmap

![Heatmap tương quan](../phan-tich/hinh/03-heatmap.png)

Mỗi ô là r của một cặp biến. Đỏ là dương, xanh là âm, càng đậm càng mạnh. Cách đọc:

1. Nhìn hai hàng cuối trước, đó là giá và log giá với từng biến.
2. Sau đó tìm các ô đậm giữa hai biến đầu vào. Hai biến tương quan mạnh với nhau thì mang thông tin gần trùng, gọi là **đa cộng tuyến**.

### Regplot

Mỗi chấm là một tin, đường thẳng là đường hồi quy khớp nhất với các chấm. Ví dụ [03-reg-land_area_m2](../phan-tich/hinh/03-reg-land_area_m2.png).

## 4. So sánh giữa các nhóm

**ANOVA** kiểm tra trung bình của các nhóm có khác nhau thật không, hay chỉ do ngẫu nhiên. Nó so độ chênh **giữa** các nhóm với độ dao động **bên trong** mỗi nhóm. Tỉ số giữa hai độ chênh đó gọi là F, F càng lớn thì p-value càng nhỏ. p-value dưới 0,05 là có ít nhất một nhóm khác.

**η²** (eta bình phương) trả lời câu tiếp theo: khác nhiều hay ít. Nó là phần biến thiên của giá mà việc chia nhóm giải thích được, từ 0 tới 1.

| Biến, xét với log giá | p-value | η² | Hiểu là |
|---|---|---:|---|
| Môi giới đăng hay không | 0,037 | 0,001 | Có khác, nhưng rất ít |
| Loại hình nhà | gần bằng 0 | 0,201 | Có khác, và khác đáng kể |

![Cỡ hiệu ứng của các biến phân loại](../phan-tich/hinh/04-eta2.png)

Mỗi thanh là η² của một biến với log giá, thanh dài là tách giá tốt hơn. Các thanh **không cộng lại được**, vì nhiều biến mang thông tin trùng nhau.

**Pivot** là bảng giá trung bình theo hai chiều, như quận và loại hình. Ô nào dưới 5 tin thì nhóm để trống vì trung bình của vài tin không đáng tin.

## 5. Hồi quy tuyến tính

Hồi quy đơn biến tìm đường thẳng khớp nhất với dữ liệu:

```
giá (tỷ) = 3,6905 + 0,0606 × diện tích
```

- **`fit`** là bước học: tìm hai con số 3,6905 và 0,0606 sao cho tổng bình phương sai số nhỏ nhất.
- **`predict`** là bước dùng: thay diện tích vào để ra giá.

Đa biến thì thêm biến, mỗi biến một hệ số. Trước khi đưa vào hồi quy, dữ liệu phải qua mấy bước:

| Bước | Làm gì | Vì sao |
|---|---|---|
| Điền ô trống | `floors` trống thì điền 3, là trung vị | Hồi quy không nhận ô trống |
| Lấy log | 56 m² thành 1,748 | Quan hệ với log giá gần đường thẳng hơn |
| Chuẩn hóa z-score | (giá trị − trung bình) / độ lệch chuẩn | Đưa các cột về cùng độ lớn |
| One-hot | Mỗi quận thành một cột 0/1 | Đánh số quận 1, 2, 3 thì mô hình tưởng Quận 12 gấp 12 lần Quận 1 |

22 quận, huyện chỉ cần 21 cột. Khi cả 21 cột bằng 0 thì biết là quận còn lại, gọi là **nhóm mốc**.

**Pipeline** gói các bước trên thành một khối. Lợi ích chính: trung vị, trung bình, độ lệch chuẩn chỉ học từ dữ liệu đưa vào `fit`. `transform` là bước biến đổi dữ liệu bằng các con số đã học đó, `fit_transform` là học lại rồi biến đổi luôn. Căn nhà mới chỉ được đi qua `transform`. Gọi nhầm `fit_transform` thì các con số bị tính lại từ đúng một căn, kết quả sai.

**Đọc hệ số trên thang log.** Cộng trên log là nhân trên giá. Thêm một tầng thì log giá tăng 0,03745, đổi ngược là 10^0,03745 = 1,0901, tức giá tăng 9,0%.

## 6. Hồi quy đa thức

Bậc 2 thêm các cột bình phương và tích của các biến số, rồi vẫn hồi quy tuyến tính như cũ. Đường dự đoán uốn cong được, nên khớp dữ liệu đã học hơn. Đổi lại, số cột tăng nhanh: bậc 1 có 27 cột, bậc 2 có 33, bậc 3 có 43, bậc 6 có 107, dù vẫn chỉ 5 biến.

## 7. Các thước đo sai số

**Phần dư** là giá rao trừ giá dự đoán. Bốn thước đo dùng trong đồ án, số ở cột cuối là của mô hình chính trên tập kiểm tra:

| Thước đo | Hiểu nôm na | Kết quả |
|---|---|---:|
| **MAE** | Trung bình mỗi căn lệch bao nhiêu | 1,90 tỷ |
| **RMSE** | Bình phương từng phần dư, lấy trung bình thì ra MSE, lấy căn thì ra RMSE. Giống MAE nhưng phạt nặng các ca sai lớn | 3,76 tỷ |
| **Sai số phần trăm** | Trung vị của độ lệch chia cho giá rao. Một nửa số tin sai ít hơn mức này | 18,1% |
| **R²** | Mô hình giải thích được bao nhiêu phần biến thiên của giá. 1 là hoàn hảo, 0 là ngang với luôn đoán giá trung bình | 0,805 |

RMSE lớn gần gấp đôi MAE vì có một số căn sai rất nhiều. Theo thầy, R² từ khoảng 0,7 là dùng được, nhưng đó chỉ là mức tham khảo.

## 8. Chia tập và kiểm tra chéo

**Vì sao phải chia.** Chấm mô hình bằng chính các tin nó đã học thì giống cho làm lại đề đã biết đáp án. Phải để riêng một phần nó chưa thấy.

**Vì sao chia một lần chưa đủ.** Chỉ đổi `random_state` khi chia, R² chạy từ 0,697 tới 0,789 dù mô hình không đổi. Vì vậy báo cáo luôn ghi rõ tỉ lệ chia và `random_state`.

**Kiểm tra chéo** giải quyết chuyện hên xui đó:

1. Chia tập xây dựng thành 5 phần.
2. Học trên 4 phần, đo trên phần còn lại. Đổi vai lần lượt 5 lượt.
3. Chia lại theo cách khác, tổng cộng 3 lần, được 15 lần đo. Lấy trung bình.

**Sai số chuẩn** cho biết con số chênh lệch giữa hai mô hình dao động cỡ nào nếu chia dữ liệu theo cách khác. Chênh lệch lớn hơn khoảng hai lần sai số chuẩn thì khó là do may rủi. Ví dụ bậc 3 kém bậc 1 là 0,30 tỷ nhưng sai số chuẩn tới 0,38 tỷ, nên chưa thể nói chắc là kém.

**Chỉ so sánh các mô hình dùng cùng tập biến đầu vào.** Thầy dặn kỹ điều này ở buổi 8 và buổi 9.

## 9. Quá khớp, Ridge, Grid Search

![Sai số theo bậc](../phan-tich/hinh/07-bac-rmse.png)

**Quá khớp** (overfitting) là khi mô hình học thuộc cả những dao động ngẫu nhiên của dữ liệu đã học. Dấu hiệu: sai số trên tin đã học (đường cam) thấp dần, còn sai số trên tin chưa thấy (đường xanh) lại tăng. Hai đường đi sát nhau là tốt, tách nhau ra là quá khớp.

**Ridge** là hồi quy tuyến tính có thêm mức phạt cho hệ số lớn, giúp mô hình bớt học thuộc. `alpha` là mức phạt, càng lớn càng phạt mạnh.

**Grid Search** thử hết mọi tổ hợp tham số, ở đây là 3 bậc × 13 mức `alpha`, mỗi tổ hợp đo bằng kiểm tra chéo rồi lấy tổ hợp tốt nhất. Kết quả là mức phạt nhỏ nhất, tức gần như không cần Ridge.

## 10. Hai hình đánh giá mô hình

**Residual plot**: trục ngang là giá dự đoán, trục dọc là phần dư. Chấm nằm trên vạch 0 là tin rao cao hơn dự đoán. Xem [07-residual-kiem-tra](../phan-tich/hinh/07-residual-kiem-tra.png).

- Chấm rải đều hai bên vạch là tốt.
- Chấm uốn cong là còn quan hệ cong chưa bắt được.
- Chấm xòe như cái phễu là sai số lớn dần theo giá.

**Distribution plot**: vẽ hai đường mật độ, một của giá rao, một của giá dự đoán. Hai đường gần nhau là mô hình tạo ra dải giá giống thật. Hình này **không** cho biết từng căn đoán đúng hay sai. Xem [06-phan-phoi-da-bien-log-gia](../phan-tich/hinh/06-phan-phoi-da-bien-log-gia.png).

## Bài tự làm

Tạo một notebook trong `phan-tich/`, ô đầu tiên:

```python
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("../du-lieu/nha-o-ban-sach.csv", encoding="utf-8-sig")
df["log_gia"] = np.log10(df["price_vnd"])
```

**Bài 1.** Đếm số tin và tính trung vị giá theo loại hình nhà, đơn vị tỷ đồng.

<details><summary>Đáp án</summary>

```python
print(df["house_type"].value_counts())
print(df.groupby("house_type")["price_vnd"].median() / 1e9)
```

| Loại hình | Số tin | Trung vị (tỷ) |
|---|---:|---:|
| Nhà ngõ, hẻm | 3.102 | 5,20 |
| Nhà mặt phố, mặt tiền | 1.043 | 9,20 |
| Nhà phố liền kề | 185 | 7,47 |
| Nhà biệt thự | 95 | 18,00 |

</details>

**Bài 2.** Tính r giữa diện tích đất và giá, rồi giữa log diện tích và log giá. Nhớ bỏ các dòng trống diện tích.

<details><summary>Đáp án</summary>

```python
co = df.dropna(subset=["land_area_m2"])
print(stats.pearsonr(co["land_area_m2"], co["price_vnd"]).statistic)
print(stats.pearsonr(np.log10(co["land_area_m2"]), co["log_gia"]).statistic)
```

Ra 0,55 và 0,58.

</details>

**Bài 3.** Chạy ANOVA xem log giá có khác nhau giữa các loại hình không, rồi tự tính η².

<details><summary>Đáp án</summary>

```python
cac_nhom = [nhom["log_gia"] for _, nhom in df.groupby("house_type")]
print(stats.f_oneway(*cac_nhom))

chung = df["log_gia"].mean()
giua_nhom = sum(len(n) * (n.mean() - chung) ** 2 for n in cac_nhom)
tong = ((df["log_gia"] - chung) ** 2).sum()
print(giua_nhom / tong)
```

F = 371,5, p-value khoảng 3,6 × 10⁻²¹⁵, η² = 0,201.

</details>
