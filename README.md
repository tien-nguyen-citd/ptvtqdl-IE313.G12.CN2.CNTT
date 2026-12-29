# Đồ án: dự đoán giá rao bán nhà ở tại TP.HCM

Đây là toàn bộ phần đồ án tính tới ngày 29/12/2026. Ông đọc file này trước, rồi đọc tiếp bốn file trong `tai-lieu/`.

## Đồ án làm gì

Nhập vào năm thông tin của một căn nhà gồm diện tích đất, quận, loại hình, số tầng, số phòng ngủ, mô hình trả ra mức giá mà căn nhà như vậy thường được rao bán ở TP.HCM.

Nhóm tự thu dữ liệu từ tin đăng trên Nhà Tốt, làm sạch, thăm dò, chọn biến, xây mô hình hồi quy bằng scikit-learn rồi đo sai số trên những tin mô hình chưa thấy.

| Kết quả chính | |
|---|---|
| Dữ liệu sau làm sạch | 4.425 tin, 45 cột |
| Mô hình | Hồi quy tuyến tính, học log giá từ 5 biến |
| Sai số phần trăm điển hình | **18,1%**, nghĩa là một nửa số tin sai ít hơn mức này |
| RMSE, MAE | 3,76 tỷ và 1,90 tỷ đồng |
| R² | 0,805 |

Ba dòng cuối đo trên 1.328 tin để riêng từ đầu.

## Đã xong gì, còn gì

| Phần | Tình trạng |
|---|---|
| Thu thập, đối chiếu tin gốc, làm sạch, từ điển dữ liệu | Xong |
| 10 notebook, từ làm sạch tới demo | Xong phần code |
| Nhận định theo từng hình | **Chưa viết**, chia hai người |
| Dàn ý báo cáo, kịch bản thuyết trình | Có bản nháp, chờ buổi 10 rồi chỉnh |
| Báo cáo Word, slide, video | Chưa làm, bắt đầu sau buổi 10 |

## Đọc theo thứ tự này

1. [tai-lieu/1-de-tai.md](tai-lieu/1-de-tai.md): đồ án đã làm những gì và vì sao làm như vậy. Đây là file quan trọng nhất.
2. [tai-lieu/2-on-lai-kien-thuc.md](tai-lieu/2-on-lai-kien-thuc.md): ôn lại các khái niệm, cách đọc từng loại hình. Mở song song với file 1, gặp chỗ nào quên thì tra.
3. [tai-lieu/3-yeu-cau-mon-hoc.md](tai-lieu/3-yeu-cau-mon-hoc.md): thầy chấm thế nào, phải nộp gì, lỗi nào bị trừ điểm.
4. [tai-lieu/4-viec-can-lam.md](tai-lieu/4-viec-can-lam.md): việc của ông, việc của tôi, mốc thời gian, cách gửi bài lại.

Ít thời gian thì đọc file 4 trước để biết việc, rồi đọc file 1.

## Trong thư mục có gì

| Thư mục | Nội dung |
|---|---|
| `tai-lieu/` | Bốn file ở trên |
| `phan-tich/` | 10 notebook, hình trong `hinh/`, mọi con số trong `so-lieu.json`, code dựng mô hình dùng chung trong `mo_hinh.py`. Có [README riêng](phan-tich/README.md) mô tả từng notebook |
| `du-lieu/` | Dữ liệu thô, bảng trước và sau làm sạch, [từ điển 45 cột](du-lieu/tu-dien-du-lieu.md) |
| `thu-thap/` | Script thu thập. Notebook 01 và 02 có dùng code ở đây nên đừng xóa |
| `bao-cao/` | [Dàn ý báo cáo](bao-cao/dan-y.md), bản nháp |
| `thuyet-trinh/` | [Kịch bản 10 phút và demo 5 phút](thuyet-trinh/kich-ban.md), bản nháp, kèm hình cho slide |
| `mau-cua-truong/` | File mẫu báo cáo và mẫu slide của môn |
| `nhan-dinh.md` | File để ông viết nhận định |

## Mở và chạy

**Chỉ xem**: mở file `.ipynb` trong `phan-tich/` bằng VS Code hoặc Jupyter. Kết quả và hình đã lưu sẵn, không cần chạy.

**Chạy lại**: tôi dùng Python 3.14.5. Các phiên bản khác tôi chưa thử.

```sh
cd phan-tich
python -m pip install -r requirements.txt
python dung_notebook.py 08-demo
```

Lệnh cuối chạy notebook demo trong vài giây. Mở `08-demo.ipynb`, thấy căn nhà đầu bài được dự đoán **4,66 tỷ** là máy ông đã chạy đúng.

Muốn chạy hết thì làm lần lượt từ `01-lam-sach` tới `10-do-rong-hem`, trên máy tôi hết khoảng 4 phút. Notebook 07 lâu nhất, hơn 2 phút.

## Cần giữ

- **Đừng chạy lại các lệnh thu thập** trong `thu-thap/`. Chúng gọi máy chủ thật và có thể ghi đè dữ liệu ngày 15/12/2026, lúc đó mọi con số trong báo cáo sẽ lệch.
- **Dữ liệu chỉ dùng trong nhóm.** Đừng đưa lên GitHub công khai, Kaggle hay chỗ nào người ngoài xem được. Dữ liệu không có tên hay số điện thoại người đăng, nhưng vẫn là nội dung lấy từ trang của người khác.
- **Giữ lại file zip gốc.** Chạy notebook sẽ ghi đè hình và số liệu, lỡ hỏng thì giải nén lại.
