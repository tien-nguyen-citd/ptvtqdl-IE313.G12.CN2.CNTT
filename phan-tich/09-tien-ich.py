# %% [markdown]
# # 09 · Tiện ích quanh nhà và giá rao bán tại TP.HCM
#
# Phần mở rộng đo tương quan của các cột tiện ích với giá rao bán và so sánh sai số
# khi thêm các cột này hoặc bỏ biến quận, huyện. Mô hình chính vẫn dùng 5 biến đã
# chọn ở notebook 05 và 06.

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Markdown, display
from joblib import Parallel, delayed
from matplotlib.colors import Normalize, TwoSlopeNorm
from matplotlib.ticker import FuncFormatter, MultipleLocator
from threadpoolctl import threadpool_limits

import chung
import mo_hinh as mh


NOTEBOOK = "09-tien-ich"
MAU, MAU_PHU, MAU_CHU, MAU_CAM = "#0072B2", "#9FB8C8", "#222222", "#D55E00"
MAU_TUYEN = "#252B38"
TEN_NHOM = {
    "school": "Trường học, mẫu giáo",
    "university": "Đại học",
    "hospital": "Bệnh viện",
    "market": "Chợ, siêu thị",
    "mall": "Trung tâm thương mại",
    "convenience": "Cửa hàng tiện lợi",
    "park": "Công viên",
    "metro": "Ga metro",
}
COT_KHOANG_CACH = [f"dist_{nhom}_km" for nhom in TEN_NHOM]
COT_DEM = [f"n_{nhom}_1km" for nhom in TEN_NHOM]
COT_TIEN_ICH = COT_KHOANG_CACH + COT_DEM
COT_TRUNG_TAM = "dist_center_km"
COT_GIA_M2 = "price_per_m2_million"
TEN_COT = {cot: f"Gần nhất · {ten}" for cot, ten in zip(COT_KHOANG_CACH, TEN_NHOM.values())}
TEN_COT.update({cot: f"Trong 1 km · {ten}" for cot, ten in zip(COT_DEM, TEN_NHOM.values())})
TEN_COT[COT_TRUNG_TAM] = "Khoảng cách tới trung tâm"
ma_hinh = []


def so_vn(so, le=2):
    """Viết số với dấu phẩy thập phân và dấu chấm hàng nghìn."""
    return f"{so:,.{le}f}".translate(str.maketrans(",.", ".,")).replace("-", "−")


def bang_vn(bang, le=2):
    return bang.map(lambda o: "—" if pd.isna(o) else so_vn(o, le) if isinstance(o, float) else o)


def luu_hinh(fig, ma):
    chung.luu_hinh(fig, ma)
    ma_hinh.append(ma)

# %% [markdown]
# ## 1. Nguồn và cách ghép
#
# Điểm tiện ích lấy từ OpenStreetMap theo giấy phép [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
# Bảng đếm dùng toàn bộ file điểm đã thu trong khung TP.HCM và vùng lân cận.
# OpenStreetMap do cộng đồng đóng góp, nên mức độ đầy đủ có thể khác giữa các khu vực.
#
# Ghép trái bộ tin sạch với bảng tiện ích bằng `list_id` và kiểm tra khóa một-một.
# Chia tập sau khi ghép, bỏ tập kiểm tra ngay. Các bảng theo tin, hình và mô hình
# dùng các tin đủ tọa độ trong tập xây dựng. Tọa độ tin đã làm tròn đến 3 chữ số
# thập phân. Đếm số cặp tọa độ khác nhau và số tin cùng vị trí với ít nhất một tin khác.
#
# Với mỗi nhóm, bảng ghép lưu khoảng cách đường chim bay theo công thức Haversine
# tới điểm gần nhất, làm tròn đến 0,001 km, và số điểm cách tin tối đa 1 km trước
# khi làm tròn khoảng cách. Khai báo 16 cột tiện ích trong `mh.BIEN_SO` để pipeline
# nhận chúng là biến số và dùng cùng cách tiền xử lý với các biến số khác.

# %%
osm = pd.read_csv(chung.DU_LIEU / "tien-ich-osm.csv", encoding="utf-8-sig")
tien_ich = pd.read_csv(chung.DU_LIEU / "tien-ich-theo-tin.csv", encoding="utf-8-sig")
xay_dung, kiem_tra = mh.chia_tap(mh.doc_du_lieu().merge(tien_ich, on="list_id", how="left", validate="one_to_one"))
del kiem_tra, tien_ich
tin = xay_dung.dropna(subset=["lat", "lon"]).copy()
assert tin[COT_TIEN_ICH].notna().all().all(), "Có tin đủ tọa độ nhưng thiếu số đo tiện ích."
mh.BIEN_SO.update(COT_TIEN_ICH)

ngay_thu = sorted(pd.to_datetime(osm["crawled_at"]).dt.strftime("%Y-%m-%d").unique())
so_diem = osm["group"].value_counts().reindex(TEN_NHOM, fill_value=0)
so_toa_do = len(tin[["lat", "lon"]].drop_duplicates())
so_tin_chung_toa_do = int(tin.duplicated(["lat", "lon"], keep=False).sum())
ngay_vn = ", ".join(pd.Timestamp(ngay).strftime("%d/%m/%Y") for ngay in ngay_thu)
display(Markdown(
    f"**Ngày thu** {ngay_vn}. **Số điểm OSM** {so_vn(len(osm), 0)}.\n\n"
    f"**Tập xây dựng** {so_vn(len(xay_dung), 0)} tin, gồm {so_vn(len(tin), 0)} tin đủ tọa độ "
    f"tại {so_vn(so_toa_do, 0)} vị trí. Có {so_vn(so_tin_chung_toa_do, 0)} tin "
    "chung vị trí với ít nhất một tin khác."
))
display(so_diem.rename(index=TEN_NHOM).rename_axis("Nhóm tiện ích").rename("Số điểm OSM").to_frame())

# %% [markdown]
# ## 2. Phân phối các số đo tiện ích
#
# Mỗi dòng tóm tắt một cột. Các dòng khoảng cách tính theo km, các dòng đếm tính
# theo số điểm tiện ích. Tỉ lệ bằng 0 lấy số tin có cột đếm bằng 0 chia cho số tin
# đủ tọa độ. Với metro, mốc 1 km dùng cột đếm và mốc 2 km dùng khoảng cách đã làm tròn.
# Hai mốc đều tính cả điểm ở đúng ranh bán kính.

# %%
phan_phoi = tin[COT_TIEN_ICH].agg(["min", "median", "mean", "max"]).T
phan_phoi["ti_le_bang_0_pct"] = tin[COT_DEM].eq(0).mean() * 100
display(bang_vn(phan_phoi.rename(index=TEN_COT, columns={
    "min": "Nhỏ nhất", "median": "Trung vị", "mean": "Trung bình", "max": "Lớn nhất",
    "ti_le_bang_0_pct": "Bằng 0 (%)",
}).rename_axis("Số đo"), 3))

so_tin_gan_metro = {
    "1_km": int(tin["n_metro_1km"].gt(0).sum()),
    "2_km": int(tin["dist_metro_km"].le(2).sum()),
}
display(pd.DataFrame({
    "Bán kính (km)": [1, 2],
    "Số tin quanh ga metro": list(so_tin_gan_metro.values()),
}).set_index("Bán kính (km)"))

# %% [markdown]
# ## 3. Bản đồ giá và tiện ích
#
# Hai hình dùng chung khung kinh độ 106,54–106,835° và vĩ độ 10,68–10,905°,
# gồm nội thành, các vùng ven đông tin và tuyến metro số 1. Giữ tỉ lệ trục
# 1 / cos(vĩ độ giữa). Mỗi chấm là một tin, các tin cùng tọa độ có thể chồng lên nhau.
# Vòng tròn nhỏ viền xám đánh dấu tin thiếu giá trên m² trên cả hai bản đồ giá.
# Thang giá trên m² cắt ở phân vị 5 và 95 của các tin đủ tọa độ và có giá trên m².
# Các giá trị ngoài khoảng nhận màu ở hai đầu thang.
#
# Hình đầu chồng điểm ga metro, bệnh viện và trung tâm thương mại trong khung.
# Đường tuyến nối các ga theo thứ tự từ Bến Thành đến Bến xe Suối Tiên.
# Hình đôi dùng cùng khung, cùng thang giá và tô màu bản đồ bên phải theo tổng của
# 8 cột đếm trong 1 km. Thang số điểm bắt đầu ở 0 và cắt ở phân vị 95.

# %%
KHUNG_LON = (106.54, 106.835)
KHUNG_LAT = (10.68, 10.905)
THU_TU_GA = [
    "Bến Thành", "Nhà Hát Thành Phố", "Ba Son", "Công viên Văn Thánh", "Tân Cảng", "Thảo Điền",
    "An Phú", "Rạch Chiếc", "Phước Long", "Bình Thái", "Thủ Đức", "Khu Công Nghệ Cao",
    "Đại học Quốc gia", "Bến xe Suối Tiên",
]
NGUON_OSM = "© OpenStreetMap contributors"
gia_m2 = tin[COT_GIA_M2]
tong_diem = tin[COT_DEM].sum(axis=1)
thang_gia = Normalize(*gia_m2.quantile([0.05, 0.95]))
thang_dem = Normalize(0, tong_diem.quantile(0.95))
trong_khung = tin["lon"].between(*KHUNG_LON) & tin["lat"].between(*KHUNG_LAT)
diem = tin.loc[trong_khung]
ga = osm.loc[osm["group"].eq("metro")].set_index("name")
assert ga.index.is_unique, "Danh sách OSM có tên ga metro trùng nhau."
ga = ga.loc[THU_TU_GA]
nhan_khung = (
    f"{so_vn(len(diem), 0)} tin trong khung · {so_vn((~trong_khung).sum(), 0)} tin ngoài khung"
    f" · {so_vn(diem[COT_GIA_M2].isna().sum(), 0)} tin trong khung thiếu giá trên m²"
)


def ve_ban_do(ax, mau, thang_mau, hien_vi_do=True):
    """Dùng một khung và tỉ lệ địa lý cho mọi bản đồ."""
    co_mau = mau.notna()
    cham = ax.scatter(diem.loc[co_mau, "lon"], diem.loc[co_mau, "lat"],
                      c=mau[co_mau], cmap="viridis", norm=thang_mau, s=16, linewidths=0)
    if (~co_mau).any():
        ax.scatter(diem.loc[~co_mau, "lon"], diem.loc[~co_mau, "lat"], s=24,
                   facecolors="none", edgecolors="#666666", linewidths=1,
                   label="Tin thiếu giá trên m²")
    ax.set(xlim=KHUNG_LON, ylim=KHUNG_LAT, xlabel="Kinh độ (°)")
    ax.set_aspect(1 / np.cos(np.deg2rad(np.mean(KHUNG_LAT))))
    ax.xaxis.set_major_locator(MultipleLocator(0.06))
    ax.yaxis.set_major_locator(MultipleLocator(0.04))
    for truc in (ax.xaxis, ax.yaxis):
        truc.set_major_formatter(FuncFormatter(lambda x, _: so_vn(x, 2)))
    if hien_vi_do:
        ax.set_ylabel("Vĩ độ (°)")
    ax.tick_params(labelleft=hien_vi_do)
    return cham


def dat_thang_mau(fig, cham, vi_tri, nhan, mo_rong, moc):
    thanh = fig.colorbar(cham, cax=fig.add_axes(vi_tri), orientation="horizontal",
                        extend=mo_rong, ticks=moc, format=FuncFormatter(lambda x, _: so_vn(x, 0)))
    thanh.set_label(nhan)


def ghi_nguon_ban_do(fig):
    fig.text(0.075, 0.046, nhan_khung, color=MAU_CHU)
    fig.text(0.925, 0.046, NGUON_OSM, ha="right", color=MAU_CHU)

# %%
fig = plt.figure(figsize=(16, 9))
fig.suptitle("Giá trên m² và tiện ích quanh các tin rao bán", fontsize=25, y=0.96, weight="bold")
ax = fig.add_axes([0.095, 0.155, 0.535, 0.72])
cham = ve_ban_do(ax, diem[COT_GIA_M2], thang_gia)
ax.plot(ga["lon"], ga["lat"], color="white", linewidth=4.5, zorder=3)
ax.plot(ga["lon"], ga["lat"], color=MAU_TUYEN, linewidth=2.2, zorder=4, label="Tuyến metro số 1")
for nhom, ky_hieu, mau, co in [("hospital", "P", MAU_CAM, 45), ("mall", "D", "#AA3D85", 37)]:
    lop = osm.loc[osm["group"].eq(nhom) & osm["lon"].between(*KHUNG_LON) & osm["lat"].between(*KHUNG_LAT)]
    ax.scatter(lop["lon"], lop["lat"], marker=ky_hieu, s=co, color=mau, edgecolors="white",
               linewidths=0.6, zorder=5, label=TEN_NHOM[nhom])
ax.scatter(ga["lon"], ga["lat"], marker="o", s=80, facecolors="white", edgecolors=MAU_TUYEN,
           linewidths=1.8, zorder=6, label="Ga metro")
ky_hieu, nhan = ax.get_legend_handles_labels()
chu_giai = dict(zip(nhan, ky_hieu))
thu_tu_nhan = ["Ga metro", "Tuyến metro số 1", "Bệnh viện", "Trung tâm thương mại", "Tin thiếu giá trên m²"]
fig.legend([chu_giai[ten] for ten in thu_tu_nhan if ten in chu_giai],
           [ten for ten in thu_tu_nhan if ten in chu_giai],
           loc="upper left", bbox_to_anchor=(0.68, 0.60), frameon=False, labelspacing=0.8)
dat_thang_mau(fig, cham, [0.695, 0.72, 0.235, 0.03], "Giá (triệu đồng/m²) · P5–P95",
              "both", [50, 100, 150, 200])
ghi_nguon_ban_do(fig)
luu_hinh(fig, "09-ban-do-tien-ich")

# %%
fig = plt.figure(figsize=(16, 9))
fig.suptitle("Giá trên m² và số điểm tiện ích quanh nhà", fontsize=25, y=0.96, weight="bold")
ax_gia = fig.add_axes([0.095, 0.265, 0.405, 0.59])
ax_dem = fig.add_axes([0.535, 0.265, 0.405, 0.59])
cham_gia = ve_ban_do(ax_gia, diem[COT_GIA_M2], thang_gia)
cham_dem = ve_ban_do(ax_dem, tong_diem.loc[diem.index], thang_dem, hien_vi_do=False)
ax_gia.set_title("Giá rao bán trên m²", pad=12)
ax_dem.set_title("Tổng số điểm tiện ích trong 1 km", pad=12)
dat_thang_mau(fig, cham_gia, [0.155, 0.145, 0.285, 0.027], "Giá (triệu đồng/m²) · P5–P95",
              "both", [50, 100, 150, 200])
dat_thang_mau(fig, cham_dem, [0.595, 0.145, 0.285, 0.027], "Số điểm tiện ích · cắt ở P95",
              "max", MultipleLocator(25))
ghi_nguon_ban_do(fig)
luu_hinh(fig, "09-ban-do-mat-do")

# %% [markdown]
# ## 4. Tương quan với giá và phần dư
#
# Tính Pearson cho 16 cột tiện ích và khoảng cách tới trung tâm, lần lượt với
# log₁₀ giá trên m², log₁₀ giá rao bán và phần dư log₁₀ giá. Mỗi hệ số dùng các
# cặp có đủ giá trị. Giá trên m² chỉ dùng để thăm dò.
#
# Phần dư bằng log₁₀ giá quan sát trừ log₁₀ giá dự đoán. Mô hình mốc học trên
# toàn bộ 3.094 tin đủ tọa độ của tập xây dựng rồi dự đoán trên chính các tin đó.
# Hình xếp dòng theo độ lớn của tương quan với log giá trên m². Màu thể hiện dấu
# và độ lớn của hệ số Pearson, từ −1 đến 1.

# %%
bien_moc = mh.bien_da_chon()
gia_ty = mh.gia_ty(tin)
with threadpool_limits(limits=1):
    pipe_moc = mh.tao_pipeline(bien_moc).fit(tin, gia_ty)
log_gia = mh.sang_log(gia_ty)
dich_tuong_quan = pd.DataFrame({
    "Log giá trên m²": np.log10(gia_m2),
    "Log giá rao bán": log_gia,
    "Phần dư log giá": log_gia - mh.sang_log(pipe_moc.predict(tin)),
})
tuong_quan = pd.DataFrame({
    ten: tin[COT_TIEN_ICH + [COT_TRUNG_TAM]].corrwith(dich_tuong_quan[ten], method="pearson")
    for ten in dich_tuong_quan
}).sort_values("Log giá trên m²", key=abs, ascending=False, kind="stable")

fig, ax = plt.subplots(figsize=(16, 9))
fig.subplots_adjust(left=0.30, right=0.88, top=0.86, bottom=0.065)
fig.suptitle("Tương quan Pearson với giá và phần dư", fontsize=25, y=0.967, weight="bold")
anh = ax.imshow(tuong_quan, cmap="RdBu_r", norm=TwoSlopeNorm(vmin=-1, vcenter=0, vmax=1), aspect="auto")
ax.set_xticks(range(len(tuong_quan.columns)), tuong_quan.columns, fontsize=16)
ax.set_yticks(range(len(tuong_quan)), tuong_quan.rename(index=TEN_COT).index)
ax.xaxis.tick_top()
ax.tick_params(which="both", length=0, pad=7)
ax.grid(False)
ax.set_xticks(np.arange(0.5, len(tuong_quan.columns) - 0.5), minor=True)
ax.set_yticks(np.arange(0.5, len(tuong_quan) - 0.5), minor=True)
ax.grid(which="minor", color="white", linewidth=1.5)
ax.set_axisbelow(False)
for i, dong in enumerate(tuong_quan.to_numpy()):
    for j, r in enumerate(dong):
        ax.text(j, i, so_vn(r, 2), ha="center", va="center", fontsize=15,
                color="white" if abs(r) >= 0.62 else MAU_CHU)
fig.colorbar(anh, cax=fig.add_axes([0.908, 0.065, 0.018, 0.795]),
             ticks=[-1, -0.5, 0, 0.5, 1], format=FuncFormatter(lambda x, _: so_vn(x, 1)))
luu_hinh(fig, "09-tuong-quan")

# %% [markdown]
# ## 5. So sánh mô hình khi thêm tiện ích hoặc bỏ quận
#
# Dùng hồi quy tuyến tính trên log₁₀ giá và đổi dự đoán về tỷ đồng để tính sai số.
# Kiểm tra chéo 5 phần, lặp 3 lần trên cùng 3.094 tin và cùng cách chia cho mọi
# mô hình. Dùng 4 luồng để các lần chạy cùng thấy khai báo cột số trong notebook.
#
# Số cột hồi quy là số cột sau tiền xử lý khi fit trên toàn bộ tập đang xét.
# RMSE, MAE, R² và sai số phần trăm là trung bình qua các phần. Sai số phần trăm
# ở mỗi phần là trung vị của sai số tuyệt đối chia cho giá quan sát, nhân 100.
# Chênh RMSE lấy RMSE của từng mô hình trừ RMSE của mốc 5 biến theo từng cặp phần.
# Sai số chuẩn của chênh có hiệu chỉnh Nadeau–Bengio cho các phần dùng chung dữ liệu.

# %%
TEN_MOC = "5 biến"
TEN_BO_QUAN = "Bỏ quận"
TEN_BO_QUAN_TRUNG_TAM = "Bỏ quận + khoảng cách trung tâm"
TEN_BO_QUAN_TIEN_ICH = "Bỏ quận + 16 cột tiện ích"
TEN_BO_QUAN_CA_HAI = "Bỏ quận + khoảng cách trung tâm + 16 cột tiện ích"
bien_bo_quan = [cot for cot in bien_moc if cot != "district"]
cac_bo_bien = {
    TEN_MOC: bien_moc,
    "5 biến + 16 cột tiện ích": bien_moc + COT_TIEN_ICH,
    "5 biến + 8 cột khoảng cách": bien_moc + COT_KHOANG_CACH,
    "5 biến + 8 cột đếm": bien_moc + COT_DEM,
    "5 biến + khoảng cách trung tâm": bien_moc + [COT_TRUNG_TAM],
    TEN_BO_QUAN: bien_bo_quan,
    TEN_BO_QUAN_TRUNG_TAM: bien_bo_quan + [COT_TRUNG_TAM],
    TEN_BO_QUAN_TIEN_ICH: bien_bo_quan + COT_TIEN_ICH,
    TEN_BO_QUAN_CA_HAI: bien_bo_quan + [COT_TRUNG_TAM] + COT_TIEN_ICH,
}
cac_pipe = {ten: mh.tao_pipeline(cac_bien) for ten, cac_bien in cac_bo_bien.items()}
with threadpool_limits(limits=1):
    ket_qua_cheo = Parallel(n_jobs=4, prefer="threads")(
        delayed(mh.kiem_tra_cheo)(pipe, tin) for pipe in cac_pipe.values()
    )
    so_cot_hoi_quy = {TEN_MOC: len(mh.lay_hoi_quy(pipe_moc).coef_)}
    for ten, pipe in list(cac_pipe.items())[1:]:
        so_cot_hoi_quy[ten] = len(mh.lay_hoi_quy(pipe.fit(tin, gia_ty)).coef_)

ket_qua = dict(zip(cac_pipe, ket_qua_cheo))
ket_qua_moc = ket_qua[TEN_MOC]
cac_dong = []
for ten, kq in ket_qua.items():
    trung_binh = kq[["rmse", "mae", "r2", "sai_so_phan_tram"]].mean().to_dict()
    chenh, sai_so_chuan = mh.chenh_lech(kq, ket_qua_moc)
    cac_dong.append({"mo_hinh": ten, "so_cot": so_cot_hoi_quy[ten], **trung_binh,
                     "chenh_rmse": chenh, "sai_so_chuan": sai_so_chuan})
so_sanh = pd.DataFrame(cac_dong).set_index("mo_hinh")
display(bang_vn(so_sanh.rename_axis("Mô hình").rename(columns={
    "so_cot": "Số cột hồi quy", "rmse": "RMSE (tỷ đồng)", "mae": "MAE (tỷ đồng)", "r2": "R²",
    "sai_so_phan_tram": "Sai số (%)", "chenh_rmse": "Chênh RMSE (tỷ đồng)",
    "sai_so_chuan": "Sai số chuẩn (tỷ đồng)",
}), 3))

# %% [markdown]
# Tỉ lệ bù chênh RMSE lấy mức giảm RMSE từ mô hình bỏ quận chia cho phần RMSE
# tăng khi bỏ quận, nhân 100. Mốc 0% ứng với RMSE của mô hình bỏ quận và mốc
# 100% ứng với RMSE của mô hình 5 biến. Vạch trên hình dài một sai số chuẩn của
# chênh lệch với mốc 5 biến về mỗi phía.

# %%
rmse_moc = so_sanh.loc[TEN_MOC, "rmse"]
rmse_bo_quan = so_sanh.loc[TEN_BO_QUAN, "rmse"]
cac_bo_sung = [TEN_BO_QUAN_TRUNG_TAM, TEN_BO_QUAN_TIEN_ICH, TEN_BO_QUAN_CA_HAI]
bu_chenh_pct = 100 * (rmse_bo_quan - so_sanh.loc[cac_bo_sung, "rmse"]) / (rmse_bo_quan - rmse_moc)
display(bang_vn(bu_chenh_pct.rename("Tỉ lệ bù chênh RMSE (%)").rename_axis("Mô hình").to_frame(), 1))

ve = so_sanh.loc[[TEN_MOC, TEN_BO_QUAN, TEN_BO_QUAN_TRUNG_TAM, TEN_BO_QUAN_TIEN_ICH]]
fig, ax = plt.subplots(figsize=(16, 9))
fig.subplots_adjust(left=0.31, right=0.94, top=0.83, bottom=0.20)
fig.suptitle("RMSE khi giữ hoặc bỏ biến quận", fontsize=25, y=0.95, weight="bold")
fig.text(0.5, 0.88, f"Kiểm tra chéo trên cùng {so_vn(len(tin), 0)} tin", ha="center", color=MAU_CHU)
ax.barh(ve.index, ve["rmse"], height=0.6, color=[MAU, MAU_PHU, "#5A94A3", "#5A94A3"], zorder=2)
vi_tri = np.arange(len(ve))
ax.errorbar(ve["rmse"].iloc[1:], vi_tri[1:], xerr=ve["sai_so_chuan"].iloc[1:],
            fmt="none", ecolor=MAU_CHU, capsize=5, linewidth=1.6, zorder=3)
for i, (rmse, se) in enumerate(zip(ve["rmse"], ve["sai_so_chuan"])):
    ax.annotate(so_vn(rmse), (rmse + se, i), xytext=(9, 0), textcoords="offset points",
                va="center", fontsize=17, weight="bold", color=MAU_CHU)
ax.set(xlabel="RMSE (tỷ đồng)", xlim=(0, (ve["rmse"] + ve["sai_so_chuan"]).max() * 1.16))
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: so_vn(x, 1)))
ax.yaxis.grid(False)
ax.tick_params(axis="y", length=0, pad=9)
ax.invert_yaxis()
fig.text(0.31, 0.075, "Vạch ngang · ±1 sai số chuẩn của chênh RMSE so với mốc 5 biến", color=MAU_CHU)
luu_hinh(fig, "09-thay-quan")

# %% [markdown]
# ## 6. Thêm từng cột tiện ích
#
# Mỗi lượt giữ 5 biến mốc và thêm đúng một cột tiện ích. Mức giảm RMSE (%) bằng
# chênh lệch RMSE giữa mốc và mô hình bổ sung, chia cho RMSE mốc rồi nhân 100.
# Sai số chuẩn của chênh lệch được đổi sang điểm phần trăm theo cùng mẫu số.
# Vạch ngang thể hiện ±1 sai số chuẩn. Thử 16 cột rồi nhìn cột tốt nhất có thể làm
# mức giảm của cột đó được đánh giá cao hơn thực tế.

# %%
with threadpool_limits(limits=1):
    ket_qua_tung_cot = Parallel(n_jobs=4, prefer="threads")(
        delayed(mh.kiem_tra_cheo)(mh.tao_pipeline(bien_moc + [cot]), tin) for cot in COT_TIEN_ICH
    )

cac_dong = []
for cot, kq in zip(COT_TIEN_ICH, ket_qua_tung_cot):
    chenh, sai_so_chuan = mh.chenh_lech(kq, ket_qua_moc)
    cac_dong.append({"cot": cot, "rmse": kq["rmse"].mean(), "giam_rmse_pct": -100 * chenh / rmse_moc,
                     "sai_so_chuan_diem_pct": 100 * sai_so_chuan / rmse_moc})
tung_cot = pd.DataFrame(cac_dong).set_index("cot").sort_values("giam_rmse_pct", ascending=False, kind="stable")
display(bang_vn(tung_cot.rename(index=TEN_COT).rename_axis("Cột thêm vào").rename(columns={
    "rmse": "RMSE (tỷ đồng)", "giam_rmse_pct": "Giảm RMSE (%)",
    "sai_so_chuan_diem_pct": "Sai số chuẩn (điểm %)",
}), 3))

fig, ax = plt.subplots(figsize=(16, 9))
fig.subplots_adjust(left=0.31, right=0.94, top=0.89, bottom=0.165)
fig.suptitle("Mức giảm RMSE khi thêm từng cột tiện ích", fontsize=25, y=0.96, weight="bold")
muc_giam = tung_cot["giam_rmse_pct"]
sai_so = tung_cot["sai_so_chuan_diem_pct"]
ax.barh(tung_cot.rename(index=TEN_COT).index, muc_giam, height=0.65,
        color=np.where(muc_giam.ge(0), MAU, MAU_CAM), zorder=2)
ax.errorbar(muc_giam, np.arange(len(tung_cot)), xerr=sai_so, fmt="none", ecolor=MAU_CHU,
            capsize=3.5, linewidth=1.3, zorder=3)
ax.axvline(0, color=MAU_CHU, linewidth=1)
ax.set_xlabel("Mức giảm RMSE so với mô hình 5 biến (%)")
ax.xaxis.set_major_locator(MultipleLocator(0.25))
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: so_vn(x, 2)))
ax.yaxis.grid(False)
ax.tick_params(axis="y", length=0, pad=7)
ax.margins(y=0.015)
ax.invert_yaxis()
fig.text(0.31, 0.045, "Vạch ngang · ±1 sai số chuẩn của mức giảm", color=MAU_CHU)
luu_hinh(fig, "09-them-tung-cot")

# %% [markdown]
# ## 7. Ghi số liệu
#
# Ghi ngày thu, số điểm, số tin, số tọa độ, số tin gần metro, các bảng số đo và
# danh sách mã hình vào khóa `09-tien-ich` trong `so-lieu.json`.

# %%
chung.ghi_so_lieu(
    NOTEBOOK,
    ngay_thu=ngay_thu,
    so_diem_osm=len(osm),
    so_diem_tung_nhom=so_diem.to_dict(),
    so_tin_tap_xay_dung=len(xay_dung),
    so_tin=len(tin),
    so_toa_do_khac_nhau=so_toa_do,
    so_tin_chung_toa_do=so_tin_chung_toa_do,
    so_tin_gan_metro=so_tin_gan_metro,
    phan_phoi=phan_phoi.astype(object).where(phan_phoi.notna(), None).to_dict(orient="index"),
    tuong_quan=tuong_quan.to_dict(orient="index"),
    so_sanh_mo_hinh=so_sanh.to_dict(orient="index"),
    ti_le_bu_chenh_rmse_pct=bu_chenh_pct.to_dict(),
    them_tung_cot=tung_cot.to_dict(orient="index"),
    ma_hinh=ma_hinh,
)
