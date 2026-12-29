# %% [markdown]
# # 02 · Thăm dò đơn biến dữ liệu nhà ở bán tại TP.HCM
#
# Đọc `nha-o-ban-sach.csv` (UTF-8 có BOM) và xem từng cột một, gồm biến số, log giá,
# biến phân loại, giá trị khuyết và vị trí trên bản đồ.
# Các ngưỡng, cột và phân vị dùng cho hình và bảng được đặt ở ô dưới.

# %%
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import display
from matplotlib.colors import Normalize
from matplotlib.ticker import PercentFormatter
from scipy.stats import gaussian_kde

import chung

sys.path.append(str(chung.DO_AN / "thu-thap"))
from dung_bang import CENTERS


NOTEBOOK = "02-tham-do-don-bien"
DAU_VAO = chung.DU_LIEU / "nha-o-ban-sach.csv"
MAU = "#0072B2"
MAU_TRUNG_VI, MAU_TRUNG_BINH = "#222222", "#D55E00"
O_TRONG = "(trống)"

COT_SO = {  # (tên, đơn vị trục)
    "price_vnd": ("Giá rao bán", "tỷ đồng"),
    "land_area_m2": ("Diện tích đất", "m²"),
    "living_area_m2": ("Diện tích sử dụng", "m²"),
    "width_m": ("Chiều ngang", "m"),
    "length_m": ("Chiều dài", "m"),
    "floors": ("Số tầng", "tầng"),
    "bedrooms": ("Số phòng ngủ", "phòng"),
    "toilets": ("Số phòng vệ sinh", "phòng"),
    "n_images": ("Số ảnh", "ảnh"),
    "days_listed": ("Thời gian đăng tin", "ngày"),
    "dist_center_km": ("Khoảng cách tới trung tâm", "km"),
    "n_features": ("Số đặc điểm được ghi", "đặc điểm"),
    "price_per_m2_million": ("Giá trên m²", "triệu đồng/m²"),
}
COT_DEM = ("floors", "bedrooms", "toilets", "n_images", "n_features")
NHAN_MA_CUOI = {"bedrooms": {11: ">10"}, "toilets": {7: ">6"}}
HE_SO_IQR = 1.5
Q1, Q3 = 0.25, 0.75
NGUONG_LECH_CAO = 0.5
PHAN_VI_TRUC = 0.98
COT_CAT_TRUC = (
    "price_vnd", "land_area_m2", "living_area_m2", "width_m", "length_m",
    "days_listed", "price_per_m2_million",
)
HE_SO_TY = 1_000_000_000
LOG_MOC_TY = (1, 10, 100)

COT_PHAN_LOAI = {
    "house_type": "Loại hình nhà ở",
    "legal_status": "Giấy tờ pháp lý",
    "furnishing": "Tình trạng nội thất",
    "direction": "Hướng cửa chính",
    "district": "Quận, huyện",
}
COT_NHIEU_NHOM = ("ward", "ward_new", "street", "project_name")
SO_DU_AN = 10
COT_CO = {
    "is_broker": "Môi giới hoặc doanh nghiệp",
    "has_video": "Có video",
    "price_reduced": "Giảm giá",
    "feat_hem_xe_hoi": "Hẻm xe hơi",
    "feat_nha_no_hau": "Nhà nở hậu",
    "feat_nha_top_hau": "Nhà tóp hậu",
    "feat_nha_dinh_quy_hoach_lo_gioi": "Nhà dính quy hoạch/lộ giới",
    "feat_nha_chua_hoan_cong": "Nhà chưa hoàn công",
    "feat_nha_nat": "Nhà nát",
    "feat_dat_chua_chuyen_tho": "Đất chưa chuyển thổ",
    "feat_hien_trang_khac": "Hiện trạng khác",
    "is_main_street": "is_main_street = 1",
}
COT_MAU_BAN_DO = "price_per_m2_million"
PHAN_VI_MAU = (0.05, 0.95)
PHAN_VI_KHUNG = (0.005, 0.995)
TEN_TRUNG_TAM, (VI_DO_TRUNG_TAM, KINH_DO_TRUNG_TAM) = "Chợ Bến Thành", CENTERS["HCM"]

# %% [markdown]
# ## Đọc dữ liệu
#
# Ô CSV rỗng được đọc là giá trị khuyết.

# %%
tin = pd.read_csv(DAU_VAO, encoding="utf-8-sig", keep_default_na=False, na_values=[""])
print(f"Bộ dữ liệu sạch có {len(tin)} tin, {tin.shape[1]} cột.")
ma_hinh = []


def luu_hinh(fig, ma):
    if ma in ma_hinh:
        raise ValueError(f"Trùng mã hình {ma}")
    chung.viet_so_kieu_viet(fig)
    chung.luu_hinh(fig, ma)
    ma_hinh.append(ma)


# %% [markdown]
# ## 1. Biến số
#
# Mỗi biến có hai hình. Hình đầu là đường mật độ KDE kèm vạch trung vị và trung bình,
# riêng biến đếm trong `COT_DEM` vẽ cột phần trăm trên số tin có giá trị, đầu cột ghi
# số tin và tỉ lệ. Hình sau là box plot, dưới trục ghi số tin có giá trị `n` và ba tứ phân vị.
#
# Các cột trong `COT_CAT_TRUC` dùng phân vị `PHAN_VI_TRUC` của chính cột đó làm cận phải
# của cả hai hình, và hình ghi số tin nằm ngoài khung. KDE và các số đo vẫn dùng toàn bộ
# giá trị có mặt. Hai cận ngoại lệ là Q1 − 1,5 × IQR và Q3 + 1,5 × IQR. Độ lệch trong
# khoảng mở (−0,5, 0,5) mang nhãn gần đối xứng, độ cao trong khoảng này mang nhãn gần
# phân phối chuẩn.
#
# Bảng tính trên đơn vị gốc, gồm đồng cho `price_vnd`, còn hình giá dùng tỷ đồng.
# Mã 11 của `bedrooms` là “nhiều hơn 10 phòng”, mã 7 của `toilets` là
# “nhiều hơn 6 phòng”. Hình ghi `>10` và `>6`, bảng dùng mã số gốc.
#
# Khi `features` trống, `n_features` và tất cả cột `feat_*` bằng 0.
# Giá trị 0 ở các cột này gồm cả tin không ghi đặc điểm.
# `price_per_m2_million` và `original_price_vnd` chỉ dùng để thăm dò.

# %%
def phan_loai(so, gan_khong, duong, am):
    if pd.isna(so):
        return None
    if abs(so) < NGUONG_LECH_CAO:
        return gan_khong
    return duong if so > 0 else am


def do_cot(s):
    q1, q3 = s.quantile([Q1, Q3])
    iqr = q3 - q1
    min_hop = q1 - HE_SO_IQR * iqr
    max_hop = q3 + HE_SO_IQR * iqr
    skew, kurt = s.skew(), s.kurt()
    return {
        "Số tin có giá trị": int(s.count()),
        "Tỉ lệ khuyết (%)": 100 * s.isna().mean(),
        "mean": s.mean(),
        "median": s.median(),
        "std": s.std(),
        "min": s.min(),
        "max": s.max(),
        "skew": skew,
        "Độ lệch": phan_loai(skew, "gần đối xứng", "lệch cao", "lệch thấp"),
        "kurt": kurt,
        "Độ cao": phan_loai(kurt, "gần phân phối chuẩn", "nhọn", "dẹt"),
        "Min của hộp": min_hop,
        "Max của hộp": max_hop,
        "Ngoại lệ thấp": int(s.lt(min_hop).sum()),
        "Ngoại lệ cao": int(s.gt(max_hop).sum()),
    }


def gioi_han_truc(s, phan_vi=None):
    trai = s.min()
    phai = s.max() if phan_vi is None else s.quantile(phan_vi)
    le = 0.03 * (phai - trai or 1)
    can_trai = max(0, trai - le) if trai >= 0 else trai - le
    return can_trai, phai + le if phan_vi is None else phai


def ve_kde(ax, s, gioi_han):
    x = np.linspace(*gioi_han, num=512)
    y = gaussian_kde(s)(x)
    ax.plot(x, y, color=MAU, linewidth=2.5)
    ax.fill_between(x, y, color=MAU, alpha=0.18, linewidth=0)
    ax.axvline(s.median(), color=MAU_TRUNG_VI, linewidth=2, label=f"Trung vị {s.median():.4g}")
    ax.axvline(s.mean(), color=MAU_TRUNG_BINH, linewidth=2, linestyle="--",
               label=f"Trung bình {s.mean():.4g}")
    ax.set(ylabel="Mật độ", ylim=(0, None))
    ax.legend(loc="upper right")


def ve_box(ax, s):
    """Vẽ một hộp nằm ngang và trả về dòng ghi n cùng ba tứ phân vị."""
    hop = ax.boxplot(
        s, orientation="horizontal", whis=HE_SO_IQR, widths=0.5, patch_artist=True,
        medianprops={"color": MAU_TRUNG_VI, "linewidth": 2.5},
        flierprops={"markersize": 5, "markeredgewidth": 0.8, "markeredgecolor": MAU, "alpha": 0.45},
    )
    hop["boxes"][0].set(facecolor=MAU, edgecolor=MAU, alpha=0.32)
    ax.set_yticks([])
    q1, q2, q3 = s.quantile([Q1, 0.5, Q3])
    return f"n = {len(s)} · Q1 = {q1:.4g} · Trung vị = {q2:.4g} · Q3 = {q3:.4g}"


def tham_do(cot):
    s = tin[cot].dropna() / (HE_SO_TY if cot == "price_vnd" else 1)
    ten, don_vi = COT_SO[cot]
    nhan_truc = f"{ten} ({don_vi})"
    if cot in COT_CAT_TRUC:
        gioi_han = gioi_han_truc(s, PHAN_VI_TRUC)
        so_ngoai = int((~s.between(*gioi_han)).sum())
        nhan_truc += f"\nCận phải là P{100 * PHAN_VI_TRUC:g} · {so_ngoai} tin ngoài khung"
    else:
        gioi_han = gioi_han_truc(s)

    pp, ax_pp = plt.subplots(layout="constrained")
    box, ax_box = plt.subplots(layout="constrained")
    if cot in COT_DEM:
        dem = s.value_counts().sort_index()
        ti_le = 100 * dem / len(s)
        cac_cot = ax_pp.bar(ti_le.index, ti_le, width=0.7, color=MAU)
        ax_pp.bar_label(cac_cot, [f"{n}\n{p:.1f}%" for n, p in zip(dem, ti_le)], padding=3)
        ax_pp.margins(y=0.1)
        ax_pp.set_ylabel("Tỉ lệ trên số tin có giá trị")
        ax_pp.yaxis.set_major_formatter(PercentFormatter(xmax=100))
        ax_pp.xaxis.grid(False)
        gioi_han = ti_le.index.min() - 0.6, ti_le.index.max() + 0.6
        nhan = [NHAN_MA_CUOI.get(cot, {}).get(v, f"{v:g}") for v in ti_le.index]
        for ax in (ax_pp, ax_box):
            ax.set_xticks(ti_le.index, nhan)
    else:
        ve_kde(ax_pp, s, gioi_han)
    tu_phan_vi = ve_box(ax_box, s)

    ax_pp.set(title=f"Phân phối {ten.lower()}", xlabel=nhan_truc, xlim=gioi_han)
    ax_box.set(title=f"Box plot · {ten}", xlabel=f"{nhan_truc}\n{tu_phan_vi}", xlim=gioi_han)
    luu_hinh(pp, f"02-pp-{cot}")
    luu_hinh(box, f"02-box-{cot}")

# %%
tham_do("price_vnd")

# %%
tham_do("land_area_m2")

# %%
tham_do("living_area_m2")

# %%
tham_do("width_m")

# %%
tham_do("length_m")

# %%
tham_do("floors")

# %%
tham_do("bedrooms")

# %%
tham_do("toilets")

# %%
tham_do("n_images")

# %%
tham_do("days_listed")

# %%
tham_do("dist_center_km")

# %%
tham_do("n_features")

# %%
tham_do("price_per_m2_million")

# %% [markdown]
# ### Bảng số đo của các biến số
#
# Tỉ lệ khuyết dùng tổng số tin làm mẫu số. Các số đo còn lại dùng những tin có
# giá trị. `std` là độ lệch chuẩn mẫu, `kurt` là độ cao theo quy ước Fisher của pandas.

# %%
so_do = {cot: do_cot(tin[cot]) for cot in COT_SO}
with pd.option_context("display.max_columns", None):
    display(pd.DataFrame.from_dict(so_do, orient="index").rename_axis("Cột").round(4))

# %% [markdown]
# ## 2. Giá và log giá
#
# Vẽ KDE và box plot của `log10(price_vnd)`. Trục trên của hai hình đánh dấu 1, 10 và
# 100 tỷ đồng. Bảng đặt độ lệch và độ cao của giá cạnh các số đo tương ứng của log giá.
# Log giá chỉ tính trong bộ nhớ, không ghi vào CSV.

# %%
log_gia = np.log10(tin["price_vnd"].dropna())
moc_log = np.log10(np.array(LOG_MOC_TY) * HE_SO_TY)
trai, phai = gioi_han_truc(log_gia)
khung_log = min(trai, moc_log[0]), max(phai, moc_log[-1] + 0.03)


def tao_hinh_log(tieu_de):
    fig, ax = plt.subplots(layout="constrained")
    fig.suptitle(tieu_de, fontsize=plt.rcParams["axes.titlesize"])
    ax.set_xlim(khung_log)
    ax.secondary_xaxis("top").set_xticks(moc_log, [f"{moc} tỷ" for moc in LOG_MOC_TY])
    return fig, ax


NHAN_LOG = "log₁₀(giá rao bán theo đồng)"
fig, ax = tao_hinh_log("Phân phối log giá rao bán")
ve_kde(ax, log_gia, khung_log)
ax.set_xlabel(NHAN_LOG)
luu_hinh(fig, "02-pp-log_gia")

fig, ax = tao_hinh_log("Box plot · Log giá rao bán")
ax.set_xlabel(f"{NHAN_LOG}\n{ve_box(ax, log_gia)}")
luu_hinh(fig, "02-box-log_gia")

gia_va_log_gia = {
    "skew giá": so_do["price_vnd"]["skew"], "skew log giá": log_gia.skew(),
    "kurt giá": so_do["price_vnd"]["kurt"], "kurt log giá": log_gia.kurt(),
}
display(pd.DataFrame(
    {"Giá": [gia_va_log_gia["skew giá"], gia_va_log_gia["kurt giá"]],
     "Log giá": [gia_va_log_gia["skew log giá"], gia_va_log_gia["kurt log giá"]]},
    index=["skew", "kurt"],
).round(4))

# %% [markdown]
# ## 3. Biến phân loại
#
# Mỗi nhóm giá trị là một thanh, xếp giảm dần theo số tin. Độ dài thanh là tỉ lệ trên
# tổng số tin, đầu thanh ghi số tin và tỉ lệ. Ô rỗng được đếm dưới nhãn `(trống)`.

# %%
def ve_thanh(so_tin, tieu_de):
    so_tin = so_tin.sort_values(ascending=False, kind="stable")
    ti_le = 100 * so_tin / len(tin)
    fig, ax = plt.subplots(layout="constrained")
    thanh = ax.barh(so_tin.index, ti_le, height=0.7, color=MAU)
    ax.bar_label(thanh, [f"{n} tin · {p:.1f}%" for n, p in zip(so_tin, ti_le)], padding=6)
    ax.set(title=tieu_de, xlabel=f"Tỉ lệ trên tổng số {len(tin)} tin", xlim=(0, 1.16 * ti_le.max()))
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100))
    ax.yaxis.grid(False)
    ax.margins(y=0.02)
    ax.invert_yaxis()
    return fig


def tham_do_phan_loai(cot):
    dem = tin[cot].fillna(O_TRONG).value_counts()
    luu_hinh(ve_thanh(dem, f"Số tin theo {COT_PHAN_LOAI[cot].lower()}"), f"02-cot-{cot}")


# %%
tham_do_phan_loai("house_type")

# %%
tham_do_phan_loai("legal_status")

# %%
tham_do_phan_loai("furnishing")

# %%
tham_do_phan_loai("direction")

# %%
tham_do_phan_loai("district")

# %% [markdown]
# ### Các cờ và biến nhiều nhóm
#
# Hình đếm số tin có cờ bằng 1. Cờ `is_main_street` chưa rõ nghĩa và có ba trạng thái
# 0, 1 và trống, nên có thêm một thanh cho trạng thái trống. Bảng đếm cả ba trạng thái.
# Các cột `feat_*` bằng 0 bao gồm cả các tin có `features` trống.
#
# Với phường, xã, đường và dự án, bảng đếm số tên khác nhau và số ô trống.
# Bảng dự án hiển thị `SO_DU_AN` tên có nhiều tin nhất.

# %%
dem_co = pd.DataFrame({
    ten: {"0": tin[cot].eq(0).sum(), "1": tin[cot].eq(1).sum(), O_TRONG: tin[cot].isna().sum()}
    for cot, ten in COT_CO.items()
}).T
display(dem_co.rename(index={COT_CO["is_main_street"]: "is_main_street"}).rename_axis("Cờ"))

so_tin_mang_co = dem_co["1"].copy()
so_tin_mang_co["is_main_street trống"] = dem_co.loc[COT_CO["is_main_street"], O_TRONG]
luu_hinh(ve_thanh(so_tin_mang_co, "Số tin mang từng cờ"), "02-cot-co-0-1")

nhieu_nhom = tin[list(COT_NHIEU_NHOM)]
display(pd.DataFrame({"Số tên khác nhau": nhieu_nhom.nunique(), "Ô trống": nhieu_nhom.isna().sum()})
        .rename_axis("Cột"))
display(tin["project_name"].value_counts().head(SO_DU_AN).rename("Số tin").rename_axis("Dự án").to_frame())

# %% [markdown]
# ## 4. Giá trị khuyết
#
# Hình gồm các cột có ít nhất một ô trống, xếp giảm dần theo tỉ lệ ô trống trên tổng số tin.

# %%
so_khuyet = tin.isna().sum().loc[lambda s: s.gt(0)].sort_values(ascending=False, kind="stable")
luu_hinh(ve_thanh(so_khuyet, "Ô trống theo cột"), "02-khuyet")

# %% [markdown]
# ## 5. Bản đồ giá trên m²
#
# Hình dùng kinh độ và vĩ độ đã làm tròn 3 chữ số. Điểm vẽ cần có đủ tọa độ và giá
# trên m². Khung hình lấy khoảng phân vị `PHAN_VI_KHUNG` của vĩ độ. Bề ngang giãn cho đầy
# hình, giữ tỉ lệ trục 1 / cos(vĩ độ giữa). Chú thích dưới trục ghi số tin nằm ngoài khung và
# số tin thiếu dữ liệu để vẽ.
#
# Thang màu cắt theo `PHAN_VI_MAU` của giá trên m². Giá ngoài khoảng nhận màu ở hai đầu
# thang. Dấu sao là mốc trung tâm dùng để tính `dist_center_km`.

# %%
diem = tin.dropna(subset=["lat", "lon", COT_MAU_BAN_DO])
can_duoi, can_tren = tin[COT_MAU_BAN_DO].quantile(PHAN_VI_MAU)
nam, bac = diem["lat"].quantile(PHAN_VI_KHUNG)
kinh_do_giua = diem["lon"].quantile(PHAN_VI_KHUNG).mean()

fig, ax = plt.subplots(layout="constrained")
cham = ax.scatter(
    diem["lon"], diem["lat"], c=diem[COT_MAU_BAN_DO],
    norm=Normalize(vmin=can_duoi, vmax=can_tren), cmap="viridis", s=34, edgecolors="none",
)
ax.scatter(
    KINH_DO_TRUNG_TAM, VI_DO_TRUNG_TAM, marker="*", s=420, color="#FFF2A8", edgecolors="#161616",
    linewidths=1.5, zorder=3, label=TEN_TRUNG_TAM,
)
ax.set(title="Giá trên m² theo vị trí", xlabel="Kinh độ (°)\n ", ylabel="Vĩ độ (°)", ylim=(nam, bac))
ax.ticklabel_format(useOffset=False)
ax.legend(loc="lower left")
p_duoi, p_tren = (100 * p for p in PHAN_VI_MAU)
fig.colorbar(cham, ax=ax, extend="both").set_label(
    f"Giá (triệu đồng/m²) · cắt thang màu P{p_duoi:g} đến P{p_tren:g}"
)

# Dựng thử để biết kích thước khung, rồi suy ra khoảng kinh độ theo tỉ lệ trục.
fig.draw_without_rendering()
khung = ax.get_window_extent()
nua_ngang = (bac - nam) * khung.width / khung.height / np.cos(np.deg2rad((nam + bac) / 2)) / 2
ax.set_xlim(kinh_do_giua - nua_ngang, kinh_do_giua + nua_ngang)
trong_khung = diem["lon"].between(*ax.get_xlim()) & diem["lat"].between(*ax.get_ylim())
ax.set_xlabel(
    f"Kinh độ (°)\n{int(trong_khung.sum())} tin trong khung · {int((~trong_khung).sum())} tin ngoài khung"
    f" · {len(tin) - len(diem)} tin thiếu tọa độ hoặc giá trên m²"
)
luu_hinh(fig, "02-ban-do")

# %% [markdown]
# ## Ghi số liệu
#
# Ghi số tin, bảng số đo, độ lệch và độ cao của giá và log giá, tỉ lệ khuyết tính theo
# phần trăm và danh sách mã hình vào khóa `02-tham-do-don-bien` của `so-lieu.json`.

# %%
chung.ghi_so_lieu(
    NOTEBOOK,
    so_tin=len(tin),
    so_do={cot: {ten: None if pd.isna(v) else v for ten, v in dong.items()} for cot, dong in so_do.items()},
    gia_va_log_gia=gia_va_log_gia,
    ti_le_khuyet=(100 * so_khuyet / len(tin)).to_dict(),
    ma_hinh=ma_hinh,
)
