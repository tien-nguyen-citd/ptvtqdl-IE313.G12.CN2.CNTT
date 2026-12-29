# %% [markdown]
# # 05 · Chọn dạng biến và chọn biến cho mô hình
#
# Notebook 04 đưa ra các biến đạt tiêu chí tương quan hoặc ANOVA. Notebook này đo từng lựa
# chọn bằng sai số dự đoán, theo bốn bước:
#
# 1. Để dành tập kiểm tra.
# 2. So giá với log giá, diện tích với log diện tích.
# 3. Thêm dần từng biến, dừng khi sai số không giảm đáng kể.
# 4. So các cách điền ô trống và các cách mô tả vị trí.
#
# Sai số ở đây luôn đo trên các tin mà mô hình **chưa thấy** lúc fit.

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Markdown, display
from joblib import Parallel, delayed

import chung
import mo_hinh as mh


NOTEBOOK = "05-chon-bien"
NGUONG_GIAM = 0.01   # thêm một biến phải giảm RMSE ít nhất 1% thì mới tính là đáng kể
SO_LUONG = 4         # số tiến trình chạy song song
MAU, MAU_PHU, MAU_CHU = "#0072B2", "#9FB8C8", "#222222"
ma_hinh = []


def so_vn(so, le=2):
    """Viết số với dấu phẩy thập phân và dấu chấm hàng nghìn."""
    return f"{so:,.{le}f}".translate(str.maketrans(",.", ".,")).replace("-", "−")


def luu_hinh(fig, ma):
    chung.luu_hinh(fig, ma)
    ma_hinh.append(ma)

# %% [markdown]
# ## 1. Để dành tập kiểm tra
#
# Chia ngẫu nhiên 70% tin làm tập xây dựng và 30% làm tập kiểm tra. Tập kiểm tra không
# tham gia bất kỳ lựa chọn nào trong notebook này, chỉ dùng một lần ở bước đánh giá cuối.
# Nếu chọn mô hình bằng chính tập kiểm tra thì con số cuối cùng sẽ đẹp hơn thực tế.
#
# Trong tập xây dựng, sai số đo bằng **kiểm tra chéo**: chia dữ liệu thành 5 phần, lần lượt giữ
# ra một phần để thử và fit trên bốn phần còn lại. Làm lại 3 lần với cách chia khác nhau, được
# 15 lần đo rồi lấy trung bình. Mọi mô hình dùng cùng 15 cách chia.

# %%
xay_dung, kiem_tra = mh.chia_tap(mh.doc_du_lieu())
gia = mh.gia_ty(xay_dung)
display(pd.DataFrame({
    "Số tin": [len(xay_dung), len(kiem_tra)],
    "Giá trung vị (tỷ đồng)": [gia.median(), mh.gia_ty(kiem_tra).median()],
    "Giá trung bình (tỷ đồng)": [gia.mean(), mh.gia_ty(kiem_tra).mean()],
}, index=["Tập xây dựng", "Tập kiểm tra"]).round(2))
SO_TIN = {"xay_dung": len(xay_dung), "kiem_tra": len(kiem_tra)}
del kiem_tra  # không dùng tới trong notebook này

# %% [markdown]
# ## 2. Biến ứng viên
#
# Ứng viên là các biến đạt tiêu chí của notebook 04 với log giá: `|r| > 0,3` cho biến liên tục,
# hoặc p-value của ANOVA dưới 0,05 cho biến phân loại, cờ và biến đếm. Notebook 04 thăm dò trên
# toàn bộ dữ liệu, còn ở đây tiêu chí được **tính lại chỉ trên tập xây dựng**, để tập kiểm tra
# không tham gia cả vào vòng lọc này.
#
# Cột trống quá `NGUONG_KHUYET` bị loại, vì phần lớn giá trị của cột sẽ là giá trị điền vào.

# %%
bang_uv = mh.bang_ung_vien(xay_dung)
ung_vien = bang_uv.index[bang_uv["ung_vien"]].tolist()
display(bang_uv.assign(
    ti_le_trong=bang_uv["ti_le_trong"].map("{:.1%}".format),
    ung_vien=bang_uv["ung_vien"].map({True: "Giữ", False: f"Loại, trống quá {mh.NGUONG_KHUYET:.0%}"}),
).rename(columns={"ten": "Tên", "vai_tro": "Vai trò", "ti_le_trong": "Tỉ lệ trống", "ung_vien": "Ứng viên"}))
print(f"Còn {len(ung_vien)} ứng viên.")

# %% [markdown]
# ## 3. Giá hay log giá, diện tích hay log diện tích
#
# Giá và diện tích đất đều lệch phải, nên mỗi đại lượng có hai dạng để thử. Bảng so bốn cách ghép,
# cùng dùng toàn bộ ứng viên, ở bậc 1 và bậc 2. Mô hình học log giá được đổi ngược về
# tỷ đồng trước khi tính sai số.
#
# Các thước đo:
#
# - **RMSE**: căn của trung bình bình phương sai số, tỷ đồng. Sai số lớn bị phạt nặng.
# - **MAE**: trung bình độ lớn sai số, tỷ đồng.
# - **R²**: phần biến thiên của giá mà mô hình giải thích được.
# - **Sai số phần trăm**: trung vị của |sai số| / giá thật.
# - **Dự đoán âm**: số giá dự đoán âm trung bình mỗi lần thử.

# %%
DANG = {
    "Giá · diện tích": (mh.COT_GIA, ()), "Giá · log diện tích": (mh.COT_GIA, mh.COT_LAY_LOG),
    "Log giá · diện tích": (mh.COT_LOG_GIA, ()), "Log giá · log diện tích": (mh.COT_LOG_GIA, mh.COT_LAY_LOG),
}
TEN_COT = {"rmse": "RMSE", "mae": "MAE", "r2": "R²", "sai_so_phan_tram": "Sai số %", "so_du_doan_am": "Dự đoán âm"}


def tom_tat(ket_qua):
    """Trung bình các thước đo của từng mô hình qua 15 lần thử."""
    bang = pd.DataFrame({ten: kq[list(TEN_COT)].mean() for ten, kq in ket_qua.items()}).T
    if isinstance(next(iter(ket_qua)), tuple):
        bang.index = pd.MultiIndex.from_tuples(bang.index)
    return bang


kq_dang = {
    (ten, bac): mh.kiem_tra_cheo(mh.tao_pipeline(ung_vien, muc_tieu, bac=bac, cot_lay_log=cot_log), xay_dung)
    for ten, (muc_tieu, cot_log) in DANG.items() for bac in (1, 2)
}
bang_dang = tom_tat(kq_dang).rename_axis(["Dạng", "Bậc"])
display(bang_dang.rename(columns=TEN_COT).round(3))

# %%
fig, ax = plt.subplots(layout="constrained")
vi_tri = np.arange(len(DANG))
for i, (bac, mau) in enumerate(((1, MAU), (2, MAU_PHU))):
    cao = [bang_dang.loc[(ten, bac), "rmse"] for ten in DANG]
    thanh = ax.barh(vi_tri + (i - 0.5) * 0.38, cao, height=0.36, color=mau, label=f"Bậc {bac}")
    ax.bar_label(thanh, [so_vn(gia_tri) for gia_tri in cao], padding=6)
ax.set_yticks(vi_tri, DANG)
ax.invert_yaxis()
ax.yaxis.grid(False)
ax.margins(x=0.08)
ax.set(title="Sai số theo dạng của giá và diện tích đất",
       xlabel=f"RMSE khi kiểm tra chéo (tỷ đồng) · {len(ung_vien)} biến ứng viên")
ax.legend(loc="lower right")
luu_hinh(fig, "05-dang-bien")

# %% [markdown]
# Dạng dùng cho các bước sau là dạng có RMSE nhỏ nhất ở bậc 1.

# %%
dang_chon = min(DANG, key=lambda ten: bang_dang.loc[(ten, 1), "rmse"])
muc_tieu, cot_log = DANG[dang_chon]
assert (muc_tieu, cot_log) == (mh.COT_LOG_GIA, mh.COT_LAY_LOG)  # mặc định của mo_hinh.py
print("Dạng được chọn:", dang_chon)

# %% [markdown]
# ## 4. Thêm dần từng biến
#
# Bắt đầu từ mô hình chưa có biến nào. Mỗi vòng thử thêm từng ứng viên còn lại và giữ biến
# cho RMSE kiểm tra chéo nhỏ nhất. Quy tắc dừng: vòng nào giảm RMSE dưới `NGUONG_GIAM` thì
# biến của vòng đó và các biến sau không được chọn. Vẫn chạy hết các ứng viên để thấy
# sai số đi thế nào sau điểm dừng.
#
# Cột “Sai số chuẩn” là sai số chuẩn của chênh lệch RMSE so với vòng trước.

# %%
def do_mot_bo(cac_bien):
    return mh.kiem_tra_cheo(mh.tao_pipeline(cac_bien), xay_dung)


thu_tu, kq_vong = [], []
with Parallel(n_jobs=SO_LUONG) as song_song:
    while len(thu_tu) < len(ung_vien):
        con_lai = [cot for cot in ung_vien if cot not in thu_tu]
        cac_kq = song_song(delayed(do_mot_bo)([*thu_tu, cot]) for cot in con_lai)
        tot_nhat = min(range(len(con_lai)), key=lambda i: cac_kq[i]["rmse"].mean())
        thu_tu.append(con_lai[tot_nhat])
        kq_vong.append(cac_kq[tot_nhat])

cac_dong = []
for i, (cot, kq) in enumerate(zip(thu_tu, kq_vong)):
    dong = {"bien": cot, "ten": mh.TEN_BIEN[cot], **{c: kq[c].mean() for c in ("rmse", "mae", "r2")},
            "giam": None, "sai_so_chuan": None}
    if i:
        dong["giam"] = 1 - dong["rmse"] / cac_dong[-1]["rmse"]
        dong["sai_so_chuan"] = mh.chenh_lech(kq, kq_vong[i - 1])[1]
    cac_dong.append(dong)
bang_vong = pd.DataFrame(cac_dong, index=pd.RangeIndex(1, len(cac_dong) + 1, name="Số biến"))
so_bien = next((i for i in range(1, len(cac_dong)) if cac_dong[i]["giam"] < NGUONG_GIAM), len(cac_dong))
bien_chon = thu_tu[:so_bien]
display(bang_vong.assign(
    giam=bang_vong["giam"].map(lambda g: "—" if pd.isna(g) else f"{g:.1%}"),
    sai_so_chuan=bang_vong["sai_so_chuan"].map(lambda s: "—" if pd.isna(s) else f"{s:.3f}"),
    chon=["Có" if i < so_bien else "Không" for i in range(len(bang_vong))],
).round(3).rename(columns={
    "bien": "Cột", "ten": "Biến thêm vào", "rmse": "RMSE", "mae": "MAE", "r2": "R²",
    "giam": "RMSE giảm", "sai_so_chuan": "Sai số chuẩn", "chon": "Được chọn",
}))
display(Markdown(f"**{so_bien} biến được chọn:** {', '.join(mh.TEN_BIEN[cot].lower() for cot in bien_chon)}."))

# %%
fig, ax = plt.subplots(layout="constrained")
x = np.arange(len(bang_vong))
y = bang_vong["rmse"].to_numpy()
ax.plot(x, y, color=MAU_PHU, linewidth=2.5, zorder=2)
ax.scatter(x[:so_bien], y[:so_bien], s=110, color=MAU, zorder=3, label="Được chọn")
ax.scatter(x[so_bien:], y[so_bien:], s=80, color=MAU_PHU, zorder=3, label="Không được chọn")
for i in range(so_bien + 1):
    # Đoạn dốc thì đặt nhãn lệch phải để không đè lên đường, đoạn phẳng thì đặt ngay trên điểm.
    doc = i < so_bien - 1
    ax.annotate(so_vn(y[i]), (x[i], y[i]), xytext=(10, 10) if doc else (0, 14),
                textcoords="offset points", ha="left" if doc else "center", color=MAU_CHU)
ax.axvline(so_bien - 0.5, color=MAU_CHU, linewidth=1.5, linestyle="--")
ax.set_xticks(x, [f"+ {ten}" for ten in bang_vong["ten"]], rotation=40, ha="right", rotation_mode="anchor")
ax.set_ylim(0, y.max() * 1.12)
ax.set(title="Sai số khi thêm dần từng biến", ylabel="RMSE khi kiểm tra chéo (tỷ đồng)",
       xlabel=f"Nét đứt: từ đây mỗi biến thêm vào giảm RMSE dưới {NGUONG_GIAM:.0%}")
ax.legend()
luu_hinh(fig, "05-them-bien")

# %% [markdown]
# ## 5. Bậc đa thức, cách điền ô trống và cách mô tả vị trí
#
# Ba nhóm thử nghiệm trên bộ biến vừa chọn. Mỗi dòng đổi đúng một thứ so với mô hình gốc (bậc 1, điền trung
# vị, vị trí là quận). Cột “Chênh RMSE” là chênh lệch so với mô hình gốc, số âm là sai số nhỏ hơn, kèm
# sai số chuẩn của chênh lệch đó. KNN điền theo trung bình của 10 tin giống nhất.

# %%
goc = mh.tao_pipeline(bien_chon)
THU = {
    ("Mô hình gốc", "Bậc 1, trung vị, quận"): goc,
    ("Bậc đa thức", "Bậc 2"): mh.tao_pipeline(bien_chon, bac=2),
    ("Bậc đa thức", "Bậc 3"): mh.tao_pipeline(bien_chon, bac=3),
    ("Điền ô trống", "Trung bình"): mh.tao_pipeline(bien_chon, cach_dien_so="mean"),
    ("Điền ô trống", "KNN"): mh.tao_pipeline(bien_chon, cach_dien_so="knn"),
    ("Vị trí", "Bỏ quận"): mh.tao_pipeline([cot for cot in bien_chon if cot != "district"]),
    ("Vị trí", "Quận và khoảng cách tới trung tâm"): mh.tao_pipeline([*bien_chon, "dist_center_km"]),
    ("Vị trí", "Quận và phường"): mh.tao_pipeline([*bien_chon, "ward"]),
    ("Vị trí", "Phường thay quận"): mh.tao_pipeline([cot for cot in bien_chon if cot != "district"] + ["ward"]),
}
kq_thu = dict(zip(THU, Parallel(n_jobs=SO_LUONG)(
    delayed(mh.kiem_tra_cheo)(pipe, xay_dung) for pipe in THU.values()
)))
so_cot = {ten: len(mh.lay_hoi_quy(pipe.fit(xay_dung, gia)).coef_) for ten, pipe in THU.items()}
moc = next(iter(kq_thu.values()))
bang_thu = tom_tat(kq_thu).rename_axis(["Nhóm", "Cách làm"])
bang_thu.insert(0, "so_cot", pd.Series(so_cot))
chenh = {ten: mh.chenh_lech(kq, moc) for ten, kq in kq_thu.items()}
bang_thu["chenh_rmse"] = [chenh[ten][0] for ten in bang_thu.index]
bang_thu["sai_so_chuan"] = [chenh[ten][1] for ten in bang_thu.index]
display(bang_thu.rename(columns={
    **TEN_COT, "so_cot": "Số cột", "chenh_rmse": "Chênh RMSE", "sai_so_chuan": "Sai số chuẩn",
}).round(3))

# %% [markdown]
# ## Ghi số liệu
#
# Khóa `05-chon-bien` trong `so-lieu.json` lưu cách chia tập, kết quả từng bước và danh sách
# biến được chọn. `mo_hinh.bien_da_chon` đọc danh sách này cho các notebook sau.

# %%
chung.ghi_so_lieu(
    NOTEBOOK,
    so_tin=SO_TIN,
    kiem_tra_cheo={"so_phan": mh.SO_PHAN, "so_lan_lap": mh.SO_LAN_LAP},
    ung_vien=ung_vien,
    bi_loai={cot: float(bang_uv.loc[cot, "ti_le_trong"]) for cot in bang_uv.index if cot not in ung_vien},
    dang_bien=[{"dang": ten, "bac": bac, **dong} for (ten, bac), dong in bang_dang.to_dict(orient="index").items()],
    dang_duoc_chon=dang_chon,
    them_dan_bien=cac_dong,
    nguong_giam=NGUONG_GIAM,
    bien_duoc_chon=bien_chon,
    thu_tren_bo_da_chon=[
        {"nhom": nhom, "cach_lam": cach, **dong}
        for (nhom, cach), dong in bang_thu.to_dict(orient="index").items()
    ],
    ma_hinh=ma_hinh,
)
print("Đã ghi", NOTEBOOK)
