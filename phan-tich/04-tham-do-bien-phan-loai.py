# %% [markdown]
# # 04 · Thăm dò biến phân loại và giá rao bán
#
# Notebook lần lượt trình bày box plot, gom nhóm và pivot, ANOVA kèm cỡ hiệu ứng η²,
# rồi bảng biến đạt tiêu chí.

# %%
import json
from textwrap import fill

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from IPython.display import Markdown, display
from matplotlib.patches import Patch
from matplotlib.ticker import FixedLocator, NullFormatter
from scipy import special, stats

import chung


NOTEBOOK = "04-tham-do-bien-phan-loai"
DAU_VAO = chung.DU_LIEU / "nha-o-ban-sach.csv"
KHOA_DOI_CHIEU = "03-tham-do-bien-so"
COT_GIA = "price_vnd"
COT_LOG_GIA = "log_gia"
MUC_TIEU = {COT_GIA: "Giá", COT_LOG_GIA: "Log giá"}
MAU, MAU_PHU = "#0072B2", "#59616A"
O_TRONG = "(trống)"

COT_CHU = {
    "district": "Quận, huyện",
    "house_type": "Loại hình nhà ở",
    "legal_status": "Giấy tờ pháp lý",
    "furnishing": "Tình trạng nội thất",
    "direction": "Hướng cửa chính",
}
COT_CO_O_TRONG = {"is_main_street": "Cờ is_main_street"}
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
}
COT_DEM = {
    "floors": "Số tầng",
    "bedrooms": "Số phòng ngủ",
    "toilets": "Số phòng vệ sinh",
    "n_features": "Số đặc điểm được ghi",
}
COT_SO = (
    "land_area_m2", "living_area_m2", "width_m", "length_m", "floors",
    "bedrooms", "toilets", "n_images", "days_listed", "dist_center_km", "n_features",
)
TEN_COT = COT_CHU | COT_CO_O_TRONG | COT_CO | COT_DEM
COT_SO_XEM_LA_PHAN_LOAI = (*COT_CO_O_TRONG, *COT_CO, *COT_DEM)
COT_LOAI = {
    "Mã tin": ("list_id",),
    "Tọa độ": ("lat", "lon"),
    "Nhiều nhóm theo notebook 02": ("ward", "ward_new", "street", "project_name"),
    "Ngày giờ": ("posted_at", "refreshed_at", "crawled_at"),
    "Đã tách thành cờ feat_*": ("features",),
    "Rò rỉ biến mục tiêu": ("price_per_m2_million", "original_price_vnd"),
}
CAP_PIVOT = (("house_type", "legal_status"), ("district", "house_type"))
NHAN_MA_CUOI = {"bedrooms": {11: ">10"}, "toilets": {7: ">6"}}
HE_SO_TY = 1_000_000_000
MOC_TRUC_TY = (0.5, 1, 2, 5, 10, 20, 50, 100)
HE_SO_IQR = 1.5
NGUONG_NHOM_NHO = 10
NGUONG_O_PIVOT = 5
NGUONG_P = 0.05
NGUONG_R = 0.3
DUNG_SAI_R = 1e-12
CACH_CHINH = "bo_o_trong"
CACH_NHOM_TRONG = "nhom_o_trong"
CACH_BO_NHOM_NHO = "bo_nhom_nho"
CACH_TINH = {
    CACH_CHINH: "Bỏ ô trống",
    CACH_NHOM_TRONG: "Ô trống thành nhóm",
    CACH_BO_NHOM_NHO: "Bỏ nhóm nhỏ sau khi bỏ ô trống",
}

# %% [markdown]
# ## 1. Chia loại biến
#
# Bảng ghi số giá trị khác nhau và số ô trống của từng biến phân loại. Các cột số chỉ
# có vài giá trị, gồm các cờ 0/1 và các biến đếm trong `COT_DEM`, được quy ước xem là
# biến phân loại qua `COT_SO_XEM_LA_PHAN_LOAI`.
#
# Giá rao bán tính theo đồng. Log giá là `log10(price_vnd)`, tính trong
# bộ nhớ. Mã 11 của `bedrooms` là “nhiều hơn 10 phòng”,
# mã 7 của `toilets` là “nhiều hơn 6 phòng”, tương ứng nhãn `>10` và `>6`.
# Giá trị 0 của `n_features` gồm cả tin không ghi đặc điểm.
#
# Các cột ngoài danh sách xét gồm
#
# - `list_id` là mã tin.
# - `lat`, `lon` là tọa độ.
# - `ward`, `ward_new`, `street`, `project_name` có nhiều nhóm theo notebook 02.
# - `posted_at`, `refreshed_at`, `crawled_at` là cột ngày giờ.
# - `features` đã được tách thành cờ `feat_*`.
# - `price_per_m2_million`, `original_price_vnd` làm rò rỉ biến mục tiêu.
# - Các cột chỉ có một giá trị trong bộ sạch được liệt kê bằng code bên dưới.

# %%
tin = pd.read_csv(DAU_VAO, encoding="utf-8-sig", keep_default_na=False, na_values=[""])
cot_mot_gia_tri = tin.columns[tin.nunique().eq(1)].tolist()
tin[COT_LOG_GIA] = np.log10(tin[COT_GIA])


def chia_bien(df, target, cat_cols):
    """Chia các cột thành biến số và biến phân loại, bỏ các cột ngoài danh sách xét."""
    bo_qua = {target, *MUC_TIEU, *cot_mot_gia_tri}
    bo_qua.update(cot for ds_cot in COT_LOAI.values() for cot in ds_cot)
    cat_cols = set(cat_cols)
    cot_so = dict.fromkeys((*COT_SO, *COT_SO_XEM_LA_PHAN_LOAI))
    bien_so = [cot for cot in cot_so if cot in df and cot not in bo_qua | cat_cols]
    bien_phan_loai = [
        cot for cot in dict.fromkeys((*TEN_COT, *COT_SO))
        if cot in df and cot not in bo_qua and (cot in COT_CHU or cot in cat_cols)
    ]
    return bien_so, bien_phan_loai


bien_so, bien_phan_loai = chia_bien(tin, COT_GIA, COT_SO_XEM_LA_PHAN_LOAI)
print(f"{len(tin)} tin, {len(bien_so)} biến số, {len(bien_phan_loai)} biến phân loại.")
print("Biến số:", ", ".join(bien_so))
print("Cột chỉ có một giá trị trong bộ sạch:", ", ".join(cot_mot_gia_tri))
display(pd.DataFrame({
    "Tên": TEN_COT,
    "Giá trị khác nhau": tin[bien_phan_loai].nunique(),
    "Ô trống": tin[bien_phan_loai].isna().sum(),
}).reindex(bien_phan_loai).rename_axis("Cột"))
ma_hinh = []


def luu_hinh(fig, ma):
    if ma in ma_hinh:
        raise ValueError(f"Trùng mã hình {ma}")
    chung.viet_so_kieu_viet(fig)
    chung.luu_hinh(fig, ma)
    ma_hinh.append(ma)

# %% [markdown]
# ## 2. Box plot
#
# Hộp nằm ngang theo giá tỷ đồng trên trục log. Mọi hình dùng chung một khung trục giá.
# Râu hộp dài tối đa `HE_SO_IQR × IQR` và các điểm ngoài râu vẫn được vẽ. Nhãn bên trái
# ghi số tin `n` của từng nhóm. Nhóm dưới `NGUONG_NHOM_NHO` tin không vẽ hộp và được
# liệt kê dưới trục.
#
# Biến chữ xếp nhóm theo trung vị giá giảm dần, biến đếm xếp theo thứ tự số, nhóm
# `(trống)` đứng cuối. Các cờ 0/1 nằm chung một hình, mỗi cờ có hai hộp cho mức 0 và mức 1.

# %%
def chia_nhom_gia(cot):
    """Trả về các cặp (nhãn nhóm, dãy giá tỷ đồng) theo thứ tự vẽ."""
    gia = tin[COT_GIA] / HE_SO_TY
    nhom = [(muc, day) for muc, day in gia.groupby(tin[cot])]
    if cot in COT_CHU:
        nhom.sort(key=lambda cap: cap[1].median(), reverse=True)
    if tin[cot].isna().any():
        nhom.append((O_TRONG, gia[tin[cot].isna()]))
    nhan_ma = NHAN_MA_CUOI.get(cot, {})
    return [(muc if isinstance(muc, str) else nhan_ma.get(muc, f"{muc:g}"), day) for muc, day in nhom]


def ve_hop(cac_hop, tieu_de, bi_bo=()):
    """Vẽ các hộp nằm ngang từ danh sách (vị trí, nhãn, dãy giá, màu)."""
    vi_tri, nhan, cac_day, mau = zip(*cac_hop)
    fig, ax = plt.subplots(layout="constrained")
    hop = ax.boxplot(
        cac_day, positions=vi_tri, manage_ticks=False, orientation="horizontal",
        whis=HE_SO_IQR, widths=0.6, patch_artist=True,
        medianprops={"color": "#222222", "linewidth": 2.5},
        flierprops={"markersize": 4, "markeredgewidth": 0.7, "alpha": 0.4},
    )
    for patch, diem, m in zip(hop["boxes"], hop["fliers"], mau):
        patch.set(facecolor=m, edgecolor=m, alpha=0.32)
        diem.set_markeredgecolor(m)
    ax.set_yticks(vi_tri, [f"{ten}  ·  n={len(day)}" for ten, day in zip(nhan, cac_day)])

    gia = tin[COT_GIA] / HE_SO_TY
    ax.set(xscale="log", xlim=(gia.min() / 1.1, max(gia.max(), MOC_TRUC_TY[-1]) * 1.1),
           ylim=(max(vi_tri) + 0.6, min(vi_tri) - 0.6))
    ax.xaxis.set_major_locator(FixedLocator(MOC_TRUC_TY))
    ax.xaxis.set_major_formatter(lambda gia_tri, _: f"{gia_tri:g}")
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.grid(False)
    nhan_truc = "Giá rao bán (tỷ đồng, thang log)"
    if bi_bo:
        nhan_truc += "\n" + fill(f"Nhóm dưới {NGUONG_NHOM_NHO} tin, không vẽ hộp: " + ", ".join(bi_bo), width=120)
    ax.set_xlabel(nhan_truc)
    fig.suptitle(tieu_de, fontsize=plt.rcParams["axes.titlesize"])
    return fig, ax


def ve_boxplot(cot):
    nhom = chia_nhom_gia(cot)
    du_tin = [(nhan, day) for nhan, day in nhom if len(day) >= NGUONG_NHOM_NHO]
    bi_bo = [f"{nhan} (n={len(day)})" for nhan, day in nhom if len(day) < NGUONG_NHOM_NHO]
    fig, _ = ve_hop([(i, nhan, day, MAU) for i, (nhan, day) in enumerate(du_tin)],
                    f"Giá theo {TEN_COT[cot].lower()}", bi_bo)
    luu_hinh(fig, f"04-box-{cot}")

# %%
ve_boxplot("district")

# %%
ve_boxplot("house_type")

# %%
ve_boxplot("legal_status")

# %%
ve_boxplot("furnishing")

# %%
ve_boxplot("direction")

# %%
ve_boxplot("is_main_street")

# %%
ve_boxplot("floors")

# %%
ve_boxplot("bedrooms")

# %%
ve_boxplot("toilets")

# %%
ve_boxplot("n_features")

# %%
cac_hop = []
for i, (cot, ten) in enumerate(COT_CO.items()):
    (_, day_0), (_, day_1) = chia_nhom_gia(cot)
    cac_hop += [(2.5 * i, f"{ten}  ·  0", day_0, MAU_PHU), (2.5 * i + 1, "1", day_1, MAU)]
fig, ax = ve_hop(cac_hop, "Giá theo các cờ 0/1")
ax.legend(handles=[Patch(facecolor=MAU_PHU, alpha=0.45, label="Mức 0"),
                   Patch(facecolor=MAU, alpha=0.45, label="Mức 1")],
          loc="lower center", bbox_to_anchor=(0.5, 1), ncols=2)
luu_hinh(fig, "04-box-co")

# %% [markdown]
# ## 3. Gom nhóm và pivot
#
# Lấy các tin đủ hai nhãn nhóm, gom bằng `groupby`, tính số tin,
# giá trung bình và trung vị, rồi dùng `pivot` cho từng đại lượng.
# Bảng số tin và bảng trung vị giữ các ô có ít tin. Tổ hợp không có tin
# là NaN. Heatmap tô màu theo giá trung bình, ghi giá đó cùng số tin cho các ô có
# ít nhất `NGUONG_O_PIVOT` tin, với thang màu tuần tự riêng cho mỗi hình.

# %%
def gom_nhom_pivot(dong, cot):
    gom = tin.groupby([dong, cot], as_index=False).agg(
        n=(COT_GIA, "size"),
        trung_binh=(COT_GIA, "mean"),
        trung_vi=(COT_GIA, "median"),
    )
    gom[["trung_binh", "trung_vi"]] /= HE_SO_TY
    return {
        ten: gom.pivot(index=dong, columns=cot, values=ten)
        for ten in ("n", "trung_binh", "trung_vi")
    }


def hien_pivot(dong, cot):
    cac_bang = gom_nhom_pivot(dong, cot)
    gia, so_tin = cac_bang["trung_binh"], cac_bang["n"]
    chu = gia.map("{:.2f}".format) + so_tin.map("  (n={:.0f})".format)
    fig, ax = plt.subplots(layout="constrained")
    ax.grid(False)
    sns.heatmap(
        gia, mask=~so_tin.ge(NGUONG_O_PIVOT), annot=chu, fmt="",
        cmap="Blues", linewidths=0.65, linecolor="#dddddd",
        cbar_kws={"label": "Giá trung bình (tỷ đồng)"},
        xticklabels=True, yticklabels=True, ax=ax,
    )
    ax.set_xticklabels([fill(nhan, width=22) for nhan in gia.columns], rotation=0)
    ax.tick_params(axis="y", labelrotation=0)
    ax.set(
        title=f"Giá trung bình theo {TEN_COT[dong].lower()} × {TEN_COT[cot].lower()}",
        ylabel=TEN_COT[dong],
        xlabel=f"{TEN_COT[cot]}\nÔ dưới {NGUONG_O_PIVOT} tin để trống",
    )
    luu_hinh(fig, f"04-pivot-{dong}-{cot}")
    display(Markdown("**Số tin**"), so_tin.astype("Int64"))
    display(Markdown("**Giá trung vị (tỷ đồng)**"), cac_bang["trung_vi"].round(2))
    return cac_bang


pivot = {}

# %%
pivot[CAP_PIVOT[0]] = hien_pivot(*CAP_PIVOT[0])

# %%
pivot[CAP_PIVOT[1]] = hien_pivot(*CAP_PIVOT[1])

# %% [markdown]
# ## 4. ANOVA một yếu tố
#
# Với mỗi biến, `stats.f_oneway` nhận các dãy giá theo nhóm, rồi nhận các dãy log giá
# theo nhóm. Bảng ghi số nhóm, tổng số tin `n`, số tin của nhóm nhỏ nhất, F, p-value,
# kết quả so sánh p với `NGUONG_P` và cỡ hiệu ứng η².
#
# η² = biến thiên giữa các nhóm / tổng biến thiên, tức phần biến thiên của giá mà biến
# phân loại giải thích được, từ 0 đến 1. Biến thiên giữa các nhóm là tổng bình phương
# độ lệch của trung bình nhóm so với trung bình chung, nhân số tin của nhóm. Tổng biến
# thiên là tổng bình phương độ lệch của từng tin so với trung bình chung. Khi mẫu lớn,
# một chênh lệch nhỏ cũng cho p-value rất nhỏ, nên η² dùng để so độ mạnh giữa các biến.
# η² không tham gia tiêu chí chọn biến ở mục 5.
#
# Có ba cách tính, mỗi cách một bảng, xếp theo η² với log giá giảm dần:
#
# - Cách chính bỏ tin trống ở cột đang xét.
# - Cách thứ hai tính cả nhóm `(trống)`, chỉ gồm các cột có ô trống.
# - Cách thứ ba lấy các nhóm của cách chính có ít nhất `NGUONG_NHOM_NHO` tin.
#
# Trường hợp còn dưới hai nhóm có trạng thái “Không tính được” và dấu — ở các ô kết quả.

# %%
def log10_duoi_f(f, bac_tu, bac_mau):
    """Tính log10 của đuôi phân phối F qua beta không đầy đủ."""
    a, b = bac_mau / 2, bac_tu / 2
    x = bac_mau / (bac_mau + bac_tu * f)
    # Tách x**a ra trước, giữ phần còn lại trong miền biểu diễn của float.
    h = special.hyp2f1(a + b, 1, a + 1, x)
    return (a * np.log(x) + b * np.log1p(-x) + np.log(h) - np.log(a)
            - special.betaln(a, b)) / np.log(10)


def do_anova(cac_nhom):
    kich_thuoc = [len(nhom) for nhom in cac_nhom]
    k, n = len(kich_thuoc), sum(kich_thuoc)
    dong = {
        "so_nhom": k, "n": n, "nhom_nho_nhat": min(kich_thuoc, default=None),
        "F": None, "p_value": None, "dat_nguong_p": None, "eta2": None,
    }
    if k < 2 or n == k:
        ly_do = "dưới 2 nhóm" if k < 2 else "mỗi nhóm chỉ có 1 tin"
        return {**dong, "trang_thai": f"Không tính được ({ly_do})"}
    if all(nhom.nunique() == 1 for nhom in cac_nhom):
        return {**dong, "trang_thai": "Không tính được (phương sai trong nhóm bằng 0)"}
    f, p = stats.f_oneway(*cac_nhom)
    gop = pd.concat(cac_nhom)
    giua_nhom = sum(len(nhom) * (nhom.mean() - gop.mean()) ** 2 for nhom in cac_nhom)
    eta2 = giua_nhom / ((gop - gop.mean()) ** 2).sum()
    dong.update(F=float(f), p_value=float(p), dat_nguong_p=bool(p < NGUONG_P), eta2=float(eta2))
    if p == 0:
        log_p = log10_duoi_f(f, k - 1, n - k)
        if log_p >= np.log10(np.nextafter(0.0, 1.0)):
            dong["p_value"] = float(10.0 ** log_p)
        else:
            mu = int(np.floor(log_p))
            dong.update(p_value=None, p_value_khoa_hoc={
                "he_so": float(10.0 ** (log_p - mu)), "so_mu": mu,
            })
    return dong


def xet_bien_phan_loai(df, target, cols, cach):
    """Tính ANOVA theo từng biến với quy tắc ô trống và nhóm nhỏ đã nêu."""
    ket_qua = {}
    for cot in cols:
        cac_nhom = [
            day for _, day in df.groupby(cot, dropna=cach != CACH_NHOM_TRONG)[target]
            if cach != CACH_BO_NHOM_NHO or len(day) >= NGUONG_NHOM_NHO
        ]
        ket_qua[cot] = do_anova(cac_nhom)
    return ket_qua


anova = {cot: {cach: {} for cach in CACH_TINH} for cot in bien_phan_loai}
for cach in CACH_TINH:
    for target in MUC_TIEU:
        for cot, dong in xet_bien_phan_loai(tin, target, bien_phan_loai, cach).items():
            anova[cot][cach][target] = dong


def hien_p_value(dong):
    if "p_value_khoa_hoc" in dong:
        p = dong["p_value_khoa_hoc"]
        return f"{p['he_so']:.6g}e{p['so_mu']}"
    p = dong["p_value"]
    return "—" if p is None else f"{p:.6e}"


def xep_theo_eta2(cach):
    return sorted(bien_phan_loai, key=lambda cot: -(anova[cot][cach][COT_LOG_GIA]["eta2"] or 0))


def hien_anova(cach):
    nhan_nguong = f"p < {NGUONG_P:g}".replace(".", ",")
    cac_dong = {}
    for cot in xep_theo_eta2(cach):
        if cach == CACH_NHOM_TRONG and not tin[cot].isna().any():
            continue
        for target, ten in MUC_TIEU.items():
            dong = anova[cot][cach][target]
            cac_dong[cot, ten] = {
                "Số nhóm": dong["so_nhom"], "n": dong["n"],
                "Nhóm nhỏ nhất": dong["nhom_nho_nhat"],
                "F": "—" if dong["F"] is None else f"{dong['F']:.4f}",
                "p-value": hien_p_value(dong),
                nhan_nguong: {True: "Có", False: "Không", None: "—"}[dong["dat_nguong_p"]],
                "η²": "—" if dong["eta2"] is None else f"{dong['eta2']:.4f}",
                "Trạng thái": dong.get("trang_thai", ""),
            }
    display(Markdown(f"### {CACH_TINH[cach]}"))
    with pd.option_context("display.max_rows", None, "display.max_columns", None):
        display(pd.DataFrame.from_dict(cac_dong, orient="index").rename_axis(["Cột", "Đại lượng"]))

# %%
hien_anova(CACH_CHINH)

# %%
hien_anova(CACH_NHOM_TRONG)

# %%
hien_anova(CACH_BO_NHOM_NHO)

# %% [markdown]
# ### Cỡ hiệu ứng η² với log giá
#
# Mỗi biến phân loại là một thanh, xếp η² giảm dần. η² tính với log giá theo cách chính,
# tức bỏ tin trống ở cột đang xét. Đầu thanh ghi η² và số tin `n` tham gia phép tính.

# %%
thu_tu = xep_theo_eta2(CACH_CHINH)
ket_qua = [anova[cot][CACH_CHINH][COT_LOG_GIA] for cot in thu_tu]
eta2 = [dong["eta2"] for dong in ket_qua]
fig, ax = plt.subplots(layout="constrained")
thanh = ax.barh([TEN_COT[cot] for cot in thu_tu], eta2, height=0.7, color=MAU)
ax.bar_label(thanh, [f"{dong['eta2']:.3f}  ·  n={dong['n']}" for dong in ket_qua], padding=6)
ax.set(title="Cỡ hiệu ứng η² của các biến phân loại với log giá",
       xlabel="η² (phần biến thiên của log giá giải thích được, bỏ ô trống)",
       xlim=(0, 1.2 * max(eta2)))
ax.yaxis.grid(False)
ax.margins(y=0.02)
ax.invert_yaxis()
luu_hinh(fig, "04-eta2")

# %% [markdown]
# ## 5. Hàm `select_feature`
#
# Hàm trả tên các **biến đạt tiêu chí** theo biến mục tiêu, danh sách cột số xem là phân loại và cách xử lý ô trống ở nhánh ANOVA.
# Nhánh số tính Pearson bằng `stats.pearsonr` trên các tin đủ hai giá
# trị và so `|r|` với `NGUONG_R` theo dấu >. Nhánh phân loại dùng
# `stats.f_oneway` và so p-value với `NGUONG_P` theo dấu <.
#
# Ô kiểm đối chiếu Pearson của các biến số với notebook 03 cho hai biến mục tiêu.
# Bảng tiếp theo chạy hàm theo cách chính về ô trống. Bảng cuối liệt kê các
# biến chỉ đạt khi quy ước cột số xem là phân loại.

# %%
def xet_bien_so(df, target, cols):
    """Tính Pearson trên từng cặp có đủ dữ liệu."""
    ket_qua = {}
    for cot in cols:
        cap = df[[cot, target]].dropna()
        ket_qua[cot] = float(stats.pearsonr(cap[cot], cap[target]).statistic)
    return ket_qua


def select_feature(df, target, cat_cols, cach_o_trong):
    """Trả về tên các biến đạt tiêu chí Pearson hoặc ANOVA."""
    bien_so, bien_phan_loai = chia_bien(df, target, cat_cols)
    r = xet_bien_so(df, target, bien_so)
    thong_ke = xet_bien_phan_loai(df, target, bien_phan_loai, cach_o_trong)
    return [
        *(cot for cot, he_so in r.items() if abs(he_so) > NGUONG_R),
        *(cot for cot, dong in thong_ke.items() if dong["dat_nguong_p"]),
    ]

# %%
moc_pearson = json.loads(chung.SO_LIEU.read_text(encoding="utf-8"))[KHOA_DOI_CHIEU]["tuong_quan"]
for target, ten in MUC_TIEU.items():
    sai_so = max(abs(r - moc_pearson[cot][target]["r"]) for cot, r in xet_bien_so(tin, target, COT_SO).items())
    print(f"{ten}: sai khác lớn nhất của r trên {len(COT_SO)} biến số là {sai_so:.1e}.")
    assert sai_so <= DUNG_SAI_R

# %%
dat_tieu_chi, chi_dat_khi_quy_uoc = {}, {}
for target in MUC_TIEU:
    dat_tieu_chi[target] = select_feature(tin, target, COT_SO_XEM_LA_PHAN_LOAI, CACH_CHINH)
    khong_quy_uoc = select_feature(tin, target, (), CACH_CHINH)
    chi_dat_khi_quy_uoc[target] = [cot for cot in dat_tieu_chi[target] if cot not in khong_quy_uoc]

with pd.option_context("display.max_rows", None, "display.max_colwidth", None):
    display(pd.DataFrame({
        ten: {cot: "Đạt" if cot in dat_tieu_chi[target] else "Không đạt" for cot in (*bien_so, *bien_phan_loai)}
        for target, ten in MUC_TIEU.items()
    }).rename_axis("Biến"))
    display(pd.Series({ten: ", ".join(chi_dat_khi_quy_uoc[target]) or "—" for target, ten in MUC_TIEU.items()})
            .rename("Chỉ đạt khi có quy ước").to_frame())

# %% [markdown]
# ## Ghi số liệu
#
# Khóa `04-tham-do-bien-phan-loai` lưu số tin, ANOVA kèm η², bảng pivot, danh
# sách biến đạt tiêu chí và mã hình. Khi p-value dương vượt miền biểu
# diễn của `float`, `p_value` là `null` và `p_value_khoa_hoc` lưu hệ số
# cùng số mũ dưới dạng số. Trường hợp không tính được có F và p-value
# là `null` và có trạng thái đi kèm. Các ô NaN của pivot ghi `null`.

# %%
chung.ghi_so_lieu(
    NOTEBOOK,
    so_tin=len(tin),
    anova=anova,
    pivot={
        dong: {cot: {
            ten: bang.astype(object).where(bang.notna(), None).to_dict(orient="index")
            for ten, bang in cac_bang.items()
        }}
        for (dong, cot), cac_bang in pivot.items()
    },
    bien_dat_tieu_chi=dat_tieu_chi,
    chi_dat_khi_quy_uoc=chi_dat_khi_quy_uoc,
    ma_hinh=ma_hinh,
)
