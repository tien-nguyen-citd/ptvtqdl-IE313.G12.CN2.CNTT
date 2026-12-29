# %% [markdown]
# # 10 · Độ rộng hẻm và giá rao bán nhà tại TP.HCM
#
# Trong các tin có cùng diện tích đất, quận, loại hình nhà, số tầng và số phòng ngủ,
# nhà ở hẻm rộng có được rao giá cao hơn không? Phần mở rộng đối chiếu giá rao với
# giá dự đoán của mô hình chính gồm 5 biến ở notebook 05 và 06.

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Markdown, display
from matplotlib.ticker import FuncFormatter, MaxNLocator
from scipy import stats
from sklearn.model_selection import KFold, cross_val_predict
from threadpoolctl import threadpool_limits

import chung
import mo_hinh as mh


NOTEBOOK = "10-do-rong-hem"
NHOM_DO_RONG = (3, 5, 8)  # Các cận trong do_rong.py, tính theo mét
CAN_NHOM = (0, *NHOM_DO_RONG)
TEN_NHOM = [
    f"Dưới {NHOM_DO_RONG[0]} m",
    *(f"{duoi} đến dưới {tren} m" for duoi, tren in zip(NHOM_DO_RONG, NHOM_DO_RONG[1:])),
    f"Từ {NHOM_DO_RONG[-1]} m",
]
SO_LAN_BOOTSTRAP = 2000
HAT_GIONG = mh.HAT_GIONG
NHA_HEM = "Nhà ngõ, hẻm"
COT_RONG = "road_width_m"
COT_CO_GHI = "co_ghi_do_rong"
COT_GIA_M2 = "price_per_m2_million"
CO_GHI, KHONG_GHI, KHONG_HIEN = "Có ghi độ rộng", "Không ghi", "Không còn hiển thị"
MAU, MAU_PHU, MAU_CHU = "#0072B2", "#9FB8C8", "#222222"
MA_HINH = ["10-do-phu", "10-phan-phoi", "10-gia-m2", "10-gia-theo-do-rong"]

mh.BIEN_SO.update({COT_RONG})
mh.BIEN_CO.update({COT_CO_GHI})


def so_vn(so, le=2):
    """Viết số với dấu phẩy thập phân và dấu chấm hàng nghìn."""
    return f"{so:,.{le}f}".translate(str.maketrans(",.", ".,")).replace("-", "−")


def bang_vn(bang, le=2):
    return bang.map(lambda o: so_vn(o, le) if isinstance(o, float)
                    else so_vn(o, 0) if isinstance(o, int) else o)


# %% [markdown]
# ## 1. Nguồn và độ phủ
#
# Giá và các cột của bộ sạch được thu ngày 15/12/2026. Độ rộng được thu lại
# ngày 24/12/2026, từ tiêu đề hoặc mô tả do người đăng tự ghi. Quy tắc tìm chữ
# nhận con số đi cùng từ chỉ hẻm hoặc đường và đơn vị mét, ưu tiên số đo hẻm
# rồi đến số đo đường. Nội dung tin chỉ được đọc khi rút số đo và được bỏ sau đó.
# Trong 40 đoạn trích chọn ngẫu nhiên từ các tin có số đo, cả 40 đều được đọc đúng con số khi soát tay.
#
# Bảng độ phủ dùng toàn bộ bộ sạch và chỉ đếm độ rộng và trạng thái hiển thị.
# Ghép trái theo `list_id` với khóa một-một, dùng quận từ bộ sạch. Tin khớp khóa
# và có ô độ rộng trống thuộc nhóm còn hiển thị nhưng không ghi độ rộng.
# Tin không khớp khóa thuộc nhóm không còn hiển thị ngày thu lại.

# %%
do_rong = pd.read_csv(chung.DU_LIEU / "do-rong-duong.csv", encoding="utf-8-sig")
ngay_thu_do_rong = sorted(do_rong["crawled_at"].str[:10].unique())
bo_sach = mh.doc_du_lieu()
ngay_thu_bo_sach = sorted(bo_sach["crawled_at"].str[:10].unique())
da_ghep = bo_sach.merge(
    do_rong.drop(columns=["district", "crawled_at"]),
    on="list_id", how="left", validate="one_to_one", indicator="khoa_do_rong",
)
del bo_sach, do_rong
da_ghep["con_hien_thi"] = da_ghep.pop("khoa_do_rong").eq("both")
da_ghep[COT_CO_GHI] = da_ghep[COT_RONG].notna().astype(int)
da_ghep["trang_thai_do_rong"] = np.select(
    [da_ghep[COT_CO_GHI].eq(1), da_ghep["con_hien_thi"]], [CO_GHI, KHONG_GHI], default=KHONG_HIEN,
)
do_phu = (
    da_ghep.assign(
        so_tin=1,
        khong_ghi=da_ghep["trang_thai_do_rong"].eq(KHONG_GHI),
        khong_con_hien_thi=~da_ghep["con_hien_thi"],
        do_rong_hem=da_ghep["road_type"].eq("hem") & da_ghep[COT_CO_GHI].eq(1),
        do_rong_duong=da_ghep["road_type"].eq("duong") & da_ghep[COT_CO_GHI].eq(1),
    )
    .groupby("house_type")[["so_tin", "con_hien_thi", COT_CO_GHI, "khong_ghi",
                            "khong_con_hien_thi", "do_rong_hem", "do_rong_duong"]]
    .sum().sort_values("so_tin", ascending=False)
)
xay_dung, kiem_tra = mh.chia_tap(da_ghep)
del kiem_tra, da_ghep

display(bang_vn(pd.concat([do_phu, do_phu.sum().to_frame().T.rename(index={0: "Tổng"})])
                .rename_axis("Loại hình nhà").rename(columns={
    "so_tin": "Bộ sạch", "con_hien_thi": "Còn hiển thị", COT_CO_GHI: CO_GHI,
    "khong_ghi": "Còn hiển thị, không ghi", "khong_con_hien_thi": KHONG_HIEN,
    "do_rong_hem": "Có số đo hẻm", "do_rong_duong": "Có số đo đường",
})))

fig, ax = plt.subplots()
fig.subplots_adjust(left=0.25, right=0.955, top=0.84, bottom=0.22)
fig.suptitle("Độ phủ của dữ liệu độ rộng theo loại hình nhà", fontsize=25, y=0.95, weight="bold")
vi_tri = np.zeros(len(do_phu))
for cot, nhan, mau in [
    (COT_CO_GHI, CO_GHI, MAU),
    ("khong_ghi", "Còn hiển thị, không ghi", MAU_PHU),
    ("khong_con_hien_thi", KHONG_HIEN, "#D9D9D9"),
]:
    ax.barh(do_phu.index, do_phu[cot], left=vi_tri, height=0.60, label=nhan, color=mau)
    vi_tri += do_phu[cot].to_numpy()
ax.set_xlabel("Số tin trong bộ sạch")
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: so_vn(x, 0)))
ax.invert_yaxis()
ax.yaxis.grid(False)
ax.tick_params(axis="y", length=0, pad=9)
fig.legend(loc="lower center", bbox_to_anchor=(0.58, 0.055), ncols=3, frameon=False)
chung.luu_hinh(fig, MA_HINH[0])

# %% [markdown]
# ## 2. Tin có ghi và tin không ghi độ rộng
#
# Từ đây các phép tính dùng tập xây dựng. Bảng này chỉ xét các tin còn hiển thị
# ngày 24/12/2026 và dùng cả số đo hẻm lẫn số đo đường để nhận diện nhóm có ghi.
# Mỗi trung vị tính trên các tin có giá trị của cột tương ứng.
# Tỉ lệ môi giới là trung bình của cờ môi giới trên các tin có giá trị cờ.
# Tỉ lệ nhà hẻm lấy số tin thuộc loại hình “Nhà ngõ, hẻm” chia cho số tin trong nhóm.

# %%
tin_hien_thi = xay_dung.loc[xay_dung["con_hien_thi"]].assign(
    gia_ty=mh.gia_ty(xay_dung), la_nha_hem=xay_dung["house_type"].eq(NHA_HEM),
)
TEN_COT_GIA = {
    "so_tin": "Số tin", "gia_ty": "Giá trung vị (tỷ đồng)",
    "gia_m2": "Giá/m² trung vị (triệu đồng/m²)", "dien_tich": "Diện tích đất trung vị (m²)",
}
so_sanh_ghi = tin_hien_thi.groupby("trang_thai_do_rong").agg(
    so_tin=("list_id", "size"), gia_ty=("gia_ty", "median"),
    dien_tich=("land_area_m2", "median"), gia_m2=(COT_GIA_M2, "median"),
    moi_gioi_pct=("is_broker", "mean"), nha_hem_pct=("la_nha_hem", "mean"),
).reindex([CO_GHI, KHONG_GHI])
so_sanh_ghi[["moi_gioi_pct", "nha_hem_pct"]] *= 100
so_khong_hien = int((~xay_dung["con_hien_thi"]).sum())
display(bang_vn(so_sanh_ghi.rename_axis("Tình trạng ghi độ rộng").rename(columns={
    **TEN_COT_GIA, "moi_gioi_pct": "Môi giới (%)", "nha_hem_pct": "Nhà hẻm (%)",
})))
display(Markdown(f"Số tin không còn hiển thị trong tập xây dựng · **{so_vn(so_khong_hien, 0)}**."))

# %% [markdown]
# ## 3. Phân phối độ rộng hẻm
#
# Hình và các nhóm số đo ở phần 3 đến 5 dùng tin thuộc loại hình “Nhà ngõ, hẻm”
# có số đo mang nhãn hẻm. Bảng đếm dưới đây ghi riêng ba nhóm còn lại của loại hình này.
# Cột histogram rộng nửa mét. Các vạch đứng đánh dấu cận 3 m, 5 m và 8 m.
# Mỗi nhóm tính cả cận dưới, còn cận trên được tính vào nhóm kế tiếp.

# %%
nha_hem = xay_dung.loc[xay_dung["house_type"].eq(NHA_HEM)]
hem_co_so_do = tin_hien_thi.loc[tin_hien_thi["la_nha_hem"] & tin_hien_thi["road_type"].eq("hem")
                                & tin_hien_thi[COT_CO_GHI].eq(1)].copy()
hem_co_so_do["nhom_do_rong"] = pd.cut(hem_co_so_do[COT_RONG], bins=[*CAN_NHOM, np.inf],
                                     labels=TEN_NHOM, right=False)
hem_khong_ghi = nha_hem.loc[nha_hem["trang_thai_do_rong"].eq(KHONG_GHI)]
dem_nha_hem = pd.Series({
    "Có số đo hẻm": len(hem_co_so_do),
    "Chỉ có số đo đường": int(nha_hem["road_type"].eq("duong").sum()),
    "Còn hiển thị, không ghi": len(hem_khong_ghi),
    KHONG_HIEN: int((~nha_hem["con_hien_thi"]).sum()),
})
display(bang_vn(dem_nha_hem.rename("Số tin").rename_axis("Nhà ngõ, hẻm").to_frame()))

fig, ax = plt.subplots()
fig.subplots_adjust(left=0.10, right=0.95, top=0.85, bottom=0.14)
fig.suptitle("Phân phối độ rộng hẻm", fontsize=25, weight="bold", y=0.95)
can_cot = np.arange(0, np.ceil(hem_co_so_do[COT_RONG].max()) + 0.5, 0.5)
ax.hist(hem_co_so_do[COT_RONG], bins=can_cot, color=MAU, edgecolor="white")
for can in NHOM_DO_RONG:
    ax.axvline(can, color=MAU_CHU, linestyle="--", linewidth=1.7)
moc_truc = sorted({*CAN_NHOM, *np.arange(10, can_cot[-1] + 1, 2)})
ax.set_xticks(moc_truc)
ax.set(xlim=(0, max(can_cot[-1], moc_truc[-1]) + 0.2), xlabel="Độ rộng hẻm (m)", ylabel="Số tin")
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: so_vn(x, 0)))
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.xaxis.grid(False)
chung.luu_hinh(fig, MA_HINH[1])

# %% [markdown]
# ## 4. Giá theo nhóm độ rộng hẻm
#
# Bảng tính số tin và trung vị giá rao, giá trên m² và diện tích đất theo từng
# nhóm số đo hẻm. Cột “Có giá/m²” đếm số tin dùng cho trung vị giá/m², biểu đồ hộp
# và ANOVA. Hộp trải từ phân vị 25 đến phân vị 75, với vạch giữa là trung vị.
# Râu kéo tới giá trị xa nhất nằm trong khoảng 1,5 lần độ dài hộp về mỗi phía.
# Điểm ngoài râu được vẽ riêng.
#
# ANOVA một yếu tố so sánh trung bình log₁₀ giá/m² giữa bốn nhóm. F là tỉ số
# giữa bình phương trung bình giữa nhóm và trong nhóm. P-value lấy theo phân phối F.
# η² là tổng bình phương giữa nhóm chia cho tổng bình phương quanh trung bình chung.

# %%
theo_nhom = hem_co_so_do.groupby("nhom_do_rong", observed=False)
bang_nhom = theo_nhom.agg(
    so_tin=("list_id", "size"), so_tin_co_gia_m2=(COT_GIA_M2, "count"), gia_ty=("gia_ty", "median"),
    gia_m2=(COT_GIA_M2, "median"), dien_tich=("land_area_m2", "median"),
)
display(bang_vn(bang_nhom.rename_axis("Độ rộng hẻm").rename(columns={
    **TEN_COT_GIA, "so_tin_co_gia_m2": "Có giá/m²",
})))

gia_m2_tung_nhom = [theo_nhom.get_group(ten)[COT_GIA_M2].dropna() for ten in TEN_NHOM]
log_gia_m2 = [np.log10(gia) for gia in gia_m2_tung_nhom]
f, p = stats.f_oneway(*log_gia_m2)
gop_log = pd.concat(log_gia_m2)
trung_binh_log = gop_log.mean()
tong_binh_phuong_giua = sum(len(nhom) * (nhom.mean() - trung_binh_log) ** 2 for nhom in log_gia_m2)
eta2 = tong_binh_phuong_giua / ((gop_log - trung_binh_log) ** 2).sum()
anova = {"so_tin": len(gop_log), "F": f, "p_value": p, "eta2": eta2}
display(Markdown(
    f"**ANOVA log₁₀ giá/m²** · {so_vn(len(gop_log), 0)} tin · F = {so_vn(f, 4)} · "
    f"p-value = {chung.so_kieu_viet(f'{p:.4g}')} · η² = {so_vn(eta2, 4)}."
))

fig, ax = plt.subplots()
fig.subplots_adjust(left=0.11, right=0.95, top=0.85, bottom=0.18)
fig.suptitle("Giá rao bán trên m² theo nhóm độ rộng hẻm", fontsize=25, weight="bold", y=0.95)
ax.boxplot(
    gia_m2_tung_nhom, whis=1.5, widths=0.48, patch_artist=True,
    boxprops={"facecolor": "#D6E8F1", "edgecolor": MAU, "linewidth": 1.5},
    medianprops={"color": MAU_CHU, "linewidth": 2.5},
    flierprops={"marker": "o", "markersize": 5, "markeredgecolor": MAU, "alpha": 0.6},
)
nhan_nhom = [f"{ten}\n{so_vn(len(gia), 0)} tin" for ten, gia in zip(TEN_NHOM, gia_m2_tung_nhom)]
ax.set_xticks(range(1, len(TEN_NHOM) + 1), nhan_nhom)
ax.set(xlabel="Độ rộng hẻm", ylabel="Giá rao bán (triệu đồng/m²)")
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: so_vn(x, 0)))
ax.xaxis.grid(False)
chung.luu_hinh(fig, MA_HINH[2])

# %% [markdown]
# ## 5. Giá rao so với giá mô hình 5 biến dự đoán
#
# Chia ngẫu nhiên tập xây dựng thành 5 phần với hạt giống cố định. Mỗi tin
# nhận giá dự đoán từ mô hình học trên bốn phần còn lại. Chia giá rao cho giá
# dự đoán của cùng tin. Mốc 1 trên hình ứng với hai giá bằng nhau.
#
# Với mỗi nhóm, chấm là trung vị của các tỉ số. Khoảng tin cậy 95% lấy từ phân vị
# 2,5 và 97,5 của 2.000 trung vị bootstrap. Mỗi lần lấy mẫu có hoàn lại trong
# cùng nhóm, giữ nguyên số tin. Nhóm “Không ghi” gồm các tin nhà hẻm còn hiển thị
# có ô độ rộng trống. Tương quan Pearson dùng log₁₀ độ rộng và log₁₀ tỉ số trên các
# tin nhà hẻm có số đo hẻm.

# %%
bien_moc = mh.bien_da_chon()
chia_5_phan = KFold(n_splits=5, shuffle=True, random_state=HAT_GIONG)
with threadpool_limits(limits=1):
    gia_du_doan = cross_val_predict(mh.tao_pipeline(bien_moc), xay_dung, mh.gia_ty(xay_dung), cv=chia_5_phan)
ti_so_gia = pd.Series(mh.gia_ty(xay_dung).to_numpy() / gia_du_doan, index=xay_dung.index)
tung_nhom_ti_so = {ten: ti_so_gia.loc[theo_nhom.get_group(ten).index] for ten in TEN_NHOM}
tung_nhom_ti_so[KHONG_GHI] = ti_so_gia.loc[hem_khong_ghi.index]
ngau_nhien = np.random.default_rng(HAT_GIONG)
cac_dong = []
for ten, ti_so in tung_nhom_ti_so.items():
    mau = ngau_nhien.choice(ti_so.to_numpy(), size=(SO_LAN_BOOTSTRAP, len(ti_so)), replace=True)
    can_duoi, can_tren = np.quantile(np.median(mau, axis=1), [0.025, 0.975])
    cac_dong.append({"nhom": ten, "so_tin": len(ti_so), "trung_vi": ti_so.median(),
                     "ci95_duoi": can_duoi, "ci95_tren": can_tren})
bang_ti_so = pd.DataFrame(cac_dong).set_index("nhom")
display(bang_vn(bang_ti_so.rename_axis("Nhóm").rename(columns={
    "so_tin": "Số tin", "trung_vi": "Trung vị tỉ số", "ci95_duoi": "Cận dưới 95%", "ci95_tren": "Cận trên 95%",
}), 3))

r, p = stats.pearsonr(np.log10(hem_co_so_do[COT_RONG]), np.log10(ti_so_gia.loc[hem_co_so_do.index]))
tuong_quan = {"so_tin": len(hem_co_so_do), "r": r, "p_value": p}
display(Markdown(
    f"**Pearson** · {so_vn(len(hem_co_so_do), 0)} tin · r = {so_vn(r, 4)} · "
    f"p-value = {chung.so_kieu_viet(f'{p:.4g}')}."
))

fig, ax = plt.subplots()
fig.subplots_adjust(left=0.115, right=0.95, top=0.80, bottom=0.19)
fig.suptitle("Giá rao so với giá dự đoán theo độ rộng hẻm", fontsize=28, weight="bold", y=0.96)
fig.text(0.5, 0.87, "Trung vị và khoảng tin cậy 95% · Mô hình 5 biến", ha="center", fontsize=18)
ax.axhline(1, color="#666666", linestyle="--", linewidth=1.6, zorder=2)
ax.axvline(len(TEN_NHOM) - 0.5, color="#D9D9D9", linewidth=1)
for i, (ten, dong) in enumerate(bang_ti_so.iterrows()):
    trung_vi, duoi, tren = dong[["trung_vi", "ci95_duoi", "ci95_tren"]]
    mau = "#4C4C4C" if ten == KHONG_GHI else MAU
    ax.errorbar(i, trung_vi, yerr=[[trung_vi - duoi], [tren - trung_vi]], fmt="o",
                color=mau, markersize=10, linewidth=2.5, capsize=7, capthick=2, zorder=3)
    ax.annotate(so_vn(trung_vi, 3), (i, tren), xytext=(0, 10), textcoords="offset points",
                ha="center", fontsize=17, weight="bold", color=mau)
nhan_ti_so = [f"{ten}\n{so_vn(n, 0)} tin" for ten, n in bang_ti_so["so_tin"].items()]
ax.set_xticks(range(len(bang_ti_so)), nhan_ti_so, fontsize=17)
ax.set(xlim=(-0.5, len(bang_ti_so) - 0.5), ylabel="Giá rao / giá dự đoán (lần)")
ax.yaxis.label.set_size(18)
ax.yaxis.set_major_locator(MaxNLocator(nbins=6))
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: so_vn(x, 2)))
ax.tick_params(axis="y", labelsize=16)
ax.tick_params(axis="x", length=0, pad=12)
ax.margins(y=0.18)
ax.xaxis.grid(False)
fig.text(0.115, 0.048, "Đường đứt nét · Giá rao bằng giá dự đoán", color=MAU_CHU, fontsize=16)
chung.luu_hinh(fig, MA_HINH[3])

# %% [markdown]
# ## 6. Kiểm tra chéo khi thêm độ rộng vào mô hình
#
# Mỗi bảng dùng cùng các tin và cùng cách chia cho hai mô hình. Cả hai phạm vi
# gồm mọi loại hình nhà và dùng số đo hẻm lẫn số đo đường. Mô hình hồi quy trên
# log₁₀ giá và đổi dự đoán về tỷ đồng để đo sai số.
#
# Ở phạm vi còn hiển thị, mô hình bổ sung điền ô trống bằng trung vị độ rộng
# của phần huấn luyện trong từng lượt, rồi lấy log₁₀. Cờ có ghi nhận 1 khi có số đo,
# 0 khi ô trống. Ở phạm vi có số đo, mô hình bổ sung dùng log₁₀ độ rộng.
#
# Kiểm tra chéo 5 phần, lặp 3 lần. RMSE, MAE, R² và sai số phần trăm là
# trung bình qua 15 lượt. Sai số phần trăm của mỗi lượt là trung vị của
# sai số tuyệt đối chia cho giá rao, nhân 100. Chênh RMSE lấy RMSE của mô hình
# đang xét trừ RMSE của mốc 5 biến trên từng cặp phần. Sai số chuẩn của chênh
# lệch có hiệu chỉnh Nadeau–Bengio.

# %%
TEN_MOC = "5 biến"
TEN_THEM_RONG = "5 biến + log độ rộng"
COT_LAY_LOG = (*mh.COT_LAY_LOG, COT_RONG)
tin_co_do_rong = tin_hien_thi.loc[tin_hien_thi[COT_CO_GHI].eq(1)]
cac_pham_vi = [
    ("Tin còn hiển thị", tin_hien_thi, TEN_THEM_RONG + " + cờ có ghi", [COT_RONG, COT_CO_GHI]),
    ("Tin có độ rộng", tin_co_do_rong, TEN_THEM_RONG, [COT_RONG]),
]
ten_thuoc_do = {
    "rmse": "RMSE (tỷ đồng)", "mae": "MAE (tỷ đồng)", "r2": "R²",
    "sai_so_phan_tram": "Sai số (%)", "chenh_rmse": "Chênh RMSE (tỷ đồng)",
    "sai_so_chuan": "Sai số chuẩn (tỷ đồng)",
}
so_mo_hinh = {}
for pham_vi, tin, ten_bo_sung, cot_bo_sung in cac_pham_vi:
    pipe_moc = mh.tao_pipeline(bien_moc)
    pipe_bo_sung = mh.tao_pipeline(bien_moc + cot_bo_sung, cot_lay_log=COT_LAY_LOG)
    with threadpool_limits(limits=1):
        kq_moc = mh.kiem_tra_cheo(pipe_moc, tin)
        kq_bo_sung = mh.kiem_tra_cheo(pipe_bo_sung, tin)
    cac_dong = []
    for ten, kq in [(TEN_MOC, kq_moc), (ten_bo_sung, kq_bo_sung)]:
        chenh, sai_so_chuan = mh.chenh_lech(kq, kq_moc)
        cac_dong.append({"mo_hinh": ten, **kq.mean().to_dict(),
                         "chenh_rmse": chenh, "sai_so_chuan": sai_so_chuan})
    bang = pd.DataFrame(cac_dong).set_index("mo_hinh")[list(ten_thuoc_do)]
    dem_trong_bang = tin["trang_thai_do_rong"].value_counts().reindex([CO_GHI, KHONG_GHI], fill_value=0)
    dem_ngoai_bang = {
        "Còn hiển thị, không ghi": so_sanh_ghi.loc[KHONG_GHI, "so_tin"] - dem_trong_bang[KHONG_GHI],
        KHONG_HIEN: so_khong_hien,
    }
    so_mo_hinh[pham_vi] = {
        "so_tin": len(tin), "trong_bang": dem_trong_bang.to_dict(), "ngoai_bang": dem_ngoai_bang,
        "bang": bang.to_dict(orient="index"),
    }
    display(Markdown(
        f"### {pham_vi}\n\n"
        f"Trong bảng · {so_vn(len(tin), 0)} tin, gồm {so_vn(dem_trong_bang[CO_GHI], 0)} tin có ghi "
        f"và {so_vn(dem_trong_bang[KHONG_GHI], 0)} tin còn hiển thị nhưng không ghi.\n\n"
        f"Ngoài bảng · {so_vn(dem_ngoai_bang['Còn hiển thị, không ghi'], 0)} tin còn hiển thị nhưng không ghi "
        f"và {so_vn(so_khong_hien, 0)} tin không còn hiển thị."
    ))
    display(bang_vn(bang.rename_axis("Mô hình").rename(columns=ten_thuoc_do), 3))

# %% [markdown]
# Hệ số lấy từ mô hình bổ sung fit trên toàn bộ phần xây dựng có số đo.
# Theo cách đổi ở notebook 06, chia hệ số chuẩn hóa `b` cho độ lệch chuẩn `s`
# của log₁₀ độ rộng. Khi độ rộng gấp đôi và 5 biến mốc giữ nguyên,
# tỉ số hai giá dự đoán là `2^(b/s)`. Phần trăm đổi bằng `100 × (2^(b/s) − 1)`.
# Mô hình dùng chung hệ số độ rộng cho số đo hẻm và số đo đường.

# %%
pipe_co_do_rong = mh.tao_pipeline(bien_moc + [COT_RONG], cot_lay_log=COT_LAY_LOG)
with threadpool_limits(limits=1):
    pipe_co_do_rong.fit(tin_co_do_rong, mh.gia_ty(tin_co_do_rong))
bien_doi = pipe_co_do_rong["bien_doi"]
bien_so = bien_doi.named_transformers_["so"]
cot_log_da_fit = bien_so["dien_trong"].transformers_[0][2]
vi_tri_rong = cot_log_da_fit.index(COT_RONG)
he_so = mh.lay_hoi_quy(pipe_co_do_rong).coef_[bien_doi.output_indices_["so"].start + vi_tri_rong]
do_lech_chuan = bien_so["chuan_hoa"].scale_[vi_tri_rong]
he_so_goc = he_so / do_lech_chuan
gia_gap = 2 ** he_so_goc
doi_pct = 100 * (gia_gap - 1)
he_so_do_rong = {"b": he_so, "s": do_lech_chuan, "b_chia_s": he_so_goc,
                 "gia_gap": gia_gap, "doi_pct": doi_pct}
display(bang_vn(pd.DataFrame({
    "Hệ số b": [he_so], "Độ lệch chuẩn s": [do_lech_chuan], "b / s": [he_so_goc],
    "Giá dự đoán gấp (lần)": [gia_gap], "Giá dự đoán đổi (%)": [doi_pct],
}, index=["Độ rộng gấp đôi"]), 4))

# %% [markdown]
# ## 7. Ghi số liệu
#
# Ghi ngày thu, các bảng đếm và so sánh, ANOVA, tỉ số và khoảng tin cậy,
# tương quan, kết quả kiểm tra chéo, hệ số và mã hình vào `so-lieu.json`.

# %%
chung.ghi_so_lieu(
    NOTEBOOK,
    ngay_thu={"bo_sach": ngay_thu_bo_sach, "do_rong": ngay_thu_do_rong},
    do_phu=do_phu.to_dict(orient="index"),
    tong_do_phu=do_phu.sum().to_dict(),
    soat_tay={"so_doan": 40, "so_doc_dung": 40},
    so_tin_tap_xay_dung=len(xay_dung),
    so_khong_con_hien_thi_tap_xay_dung=so_khong_hien,
    so_sanh_co_ghi_va_khong_ghi=so_sanh_ghi.to_dict(orient="index"),
    dem_nha_hem=dem_nha_hem.to_dict(),
    nhom_do_rong=bang_nhom.to_dict(orient="index"),
    anova=anova,
    ti_so_gia=bang_ti_so.to_dict(orient="index"),
    tuong_quan=tuong_quan,
    so_sanh_mo_hinh=so_mo_hinh,
    he_so_do_rong=he_so_do_rong,
    ma_hinh=MA_HINH,
)
