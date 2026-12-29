# %% [markdown]
# # 07 · Đánh giá mô hình dự đoán giá rao bán
#
# Notebook đánh giá dự đoán giá rao bán nhà ở TP.HCM theo các bước sau.
#
# 1. Tách tập xây dựng và tập kiểm tra, chuẩn bị hai cách đánh giá.
# 2. Đo sai số qua 20 lượt chia theo hạt giống.
# 3. Đo sai số từng phần trong kiểm tra chéo.
# 4. Đo sai số khi tăng bậc đa thức.
# 5. So sánh các mô hình hồi quy thường.
# 6. Đo hồi quy Ridge theo `alpha` ở bậc 1.
# 7. Dùng Grid Search để tìm `alpha` theo từng bậc.
# 8. Chọn mô hình cuối theo quy tắc dựa trên kiểm tra chéo.
# 9. Mở tập kiểm tra, đo sai số và ước lượng khoảng tin cậy.
# 10. Đọc sai số trên tập kiểm tra bằng hình và bảng.
# 11. Fit lại và lưu mô hình.
# 12. Đối chiếu với các thuật toán khác.

# %%
import json
import platform

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import sklearn
from IPython.display import display
from matplotlib.ticker import MaxNLocator, NullFormatter
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, KFold, RepeatedKFold, cross_val_predict, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.tree import DecisionTreeRegressor
from threadpoolctl import threadpool_limits

import chung
import mo_hinh as mh


NOTEBOOK = "07-danh-gia"
GIA, LOG_GIA = mh.COT_GIA, mh.COT_LOG_GIA
DANG = {"Giá · diện tích": (GIA, ()), "Log giá · log diện tích": (LOG_GIA, mh.COT_LAY_LOG)}
DANG_GIA, DANG_LOG = DANG
TEN_BAC = {1: "Đa biến, bậc 1", 2: "Đa thức bậc 2", 3: "Đa thức bậc 3"}
MAU, MAU_PHU, MAU_CHU, MAU_HAI = "#0072B2", "#9FB8C8", "#222222", "#D55E00"
CO_CHU_LON = 20
ma_hinh = []


def so_vn(so, le=2):
    """Viết số với dấu phẩy thập phân và dấu chấm hàng nghìn."""
    if abs(so) >= 1_000_000:
        he_so, mu = f"{so:.1e}".split("e")
        return f"{so_vn(float(he_so), 1)} × 10^{int(mu)}"
    return f"{so:,.{le}f}".translate(str.maketrans(",.", ".,")).replace("-", "−")


def bang_vn(bang, le=2):
    """Viết số thực theo so_vn, hiện ô trống bằng dấu gạch."""
    return bang.map(lambda o: "—" if pd.isna(o) else so_vn(o, le) if isinstance(o, float) else o)

# %% [markdown]
# ## 1. Dữ liệu và hai cách đánh giá
#
# `chia_tap` chia dữ liệu sạch với `test_size=0.30` và `random_state=42`. Các phép đo bên dưới
# dùng tập xây dựng. Sau khi chia, tập kiểm tra được xóa khỏi bộ nhớ.
#
# - **Chia một lượt.** Dùng 70% tập xây dựng làm **phần học** và 30% làm **phần giữ ra**,
#   với `test_size=0.30` và `random_state` lần lượt từ 0 đến 19.
# - **Kiểm tra chéo.** Chia tập xây dựng thành 5 phần. Mỗi lượt dùng 4 phần để học và 1 phần
#   để đo trên các tin mô hình chưa thấy. Lặp lại cách làm này 3 lần, được 15 lượt đo.
#   `RepeatedKFold` dùng `random_state=0` và kích thước phần giữ ra do `n_splits=5` quyết định,
#   tương đương khoảng 20% mỗi lượt.
#
# Mô hình chính học log giá, lấy log diện tích đất và dùng đa thức bậc 1.
# Mỗi lượt học lại các bước xử lý dữ liệu và hồi quy trên phần học. Giá dự đoán được đổi về
# tỷ đồng trước khi tính sai số ở cả hai phía.

# %%
xay_dung, kiem_tra = mh.chia_tap(mh.doc_du_lieu())
del kiem_tra
bien = mh.bien_da_chon()
gia = mh.gia_ty(xay_dung)
X = xay_dung[bien]
mo_hinh_chinh = mh.tao_pipeline(bien)
assert len(xay_dung) == 3_097 and len(bien) == 5
print(f"Tập xây dựng có {so_vn(len(xay_dung), 0)} tin.")
display(pd.DataFrame({"Biến đầu vào": [mh.TEN_BIEN[cot] for cot in bien]},
                     index=pd.RangeIndex(1, len(bien) + 1)))

TI_LE_GIU_RA = 0.30
CAC_HAT_GIONG = list(range(20))
chia_cheo = RepeatedKFold(n_splits=mh.SO_PHAN, n_repeats=mh.SO_LAN_LAP, random_state=0)
cac_luot_chia = list(chia_cheo.split(X))

# %% [markdown]
# **RMSE** là căn bậc hai của trung bình bình phương sai số, tính bằng tỷ đồng.
# **R²** so mức sai lệch của dự đoán với mức sai lệch khi dùng giá trung bình của phần đang đo.
# R² bằng 1 khi dự đoán khớp hoàn toàn và có thể âm.

# %% [markdown]
# ## 2. Một lượt chia phụ thuộc hạt giống
#
# Với mỗi hạt giống, fit mô hình chính trên phần học rồi đo RMSE và R² ở cả hai phía.
# Bảng cho biết giá trị nhỏ nhất, trung vị và lớn nhất qua 20 lượt.

# %%
ket_qua_hat_giong = []
with threadpool_limits(limits=1, user_api="blas"):
    for hat_giong in CAC_HAT_GIONG:
        hoc, giu_ra = train_test_split(np.arange(len(X)), test_size=TI_LE_GIU_RA, random_state=hat_giong)
        pipe = clone(mo_hinh_chinh).fit(X.iloc[hoc], gia.iloc[hoc])
        sai_so_hoc = mh.tinh_sai_so(gia.iloc[hoc], pipe.predict(X.iloc[hoc]))
        sai_so_giu_ra = mh.tinh_sai_so(gia.iloc[giu_ra], pipe.predict(X.iloc[giu_ra]))
        ket_qua_hat_giong.append({
            "random_state": hat_giong,
            "rmse_hoc": sai_so_hoc["rmse"],
            "rmse_giu_ra": sai_so_giu_ra["rmse"],
            "r2_hoc": sai_so_hoc["r2"],
            "r2_giu_ra": sai_so_giu_ra["r2"],
        })

bang_hat_giong = pd.DataFrame(ket_qua_hat_giong).set_index("random_state")
tom_tat_hat_giong = bang_hat_giong.agg(["min", "median", "max"])
display(bang_vn(tom_tat_hat_giong.rename(
    index={"min": "Nhỏ nhất", "median": "Trung vị", "max": "Lớn nhất"},
    columns={"rmse_hoc": "RMSE phần học (tỷ đồng)", "rmse_giu_ra": "RMSE phần giữ ra (tỷ đồng)",
             "r2_hoc": "R² phần học", "r2_giu_ra": "R² phần giữ ra"},
), 3))

# %%
fig, ax = plt.subplots(layout="constrained")
ax.plot(bang_hat_giong.index, bang_hat_giong["r2_hoc"], "o-", color=MAU_PHU, label="Phần học")
ax.plot(bang_hat_giong.index, bang_hat_giong["r2_giu_ra"], "o-", color=MAU, label="Phần giữ ra")
r2_hat_giong = bang_hat_giong["r2_giu_ra"]
for hat_giong, lech in ((r2_hat_giong.idxmin(), -16), (r2_hat_giong.idxmax(), 16)):
    r2 = r2_hat_giong.loc[hat_giong]
    ax.annotate(so_vn(r2, 3), (hat_giong, r2), xytext=(0, lech), textcoords="offset points",
                ha="center", va="bottom" if lech > 0 else "top", color=MAU_CHU)
ax.set_xticks(CAC_HAT_GIONG)
ax.margins(y=0.22)
ax.set(title="R² qua 20 lượt chia theo hạt giống", xlabel="Hạt giống (random_state)",
       ylabel="R² của từng lượt chia")
ax.yaxis.set_major_formatter(lambda so, _: so_vn(so, 2))
ax.legend()
chung.luu_hinh(fig, "07-hat-giong")
ma_hinh.append("07-hat-giong")

# %% [markdown]
# ## 3. Kiểm tra chéo từng phần
#
# Mỗi lượt lấy một bản sao của Pipeline, fit trên phần học và đo ở cả hai phía.
# Bảng R² phần giữ ra có 5 hàng ứng với 5 phần, mỗi cột ứng với một lần lặp.
# RMSE được tóm tắt bằng trung bình và độ lệch chuẩn mẫu của 15 lượt đo.

# %%
def do_hai_phia(pipe, dau_vao, gia, cac_luot_chia):
    """Trả về sai số phần học, sai số phần giữ ra và thông tin từng lượt fit."""
    cac_sai_so_hoc, cac_sai_so_giu_ra, cac_lan_fit = [], [], []
    # Giới hạn luồng tính ma trận vì mỗi lượt chỉ có vài nghìn dòng.
    with threadpool_limits(limits=1, user_api="blas"):
        for hoc, giu_ra in cac_luot_chia:
            da_fit = clone(pipe).fit(dau_vao.iloc[hoc], gia.iloc[hoc])
            du_doan_hoc = da_fit.predict(dau_vao.iloc[hoc])
            du_doan_giu_ra = da_fit.predict(dau_vao.iloc[giu_ra])
            cac_sai_so_hoc.append(mh.tinh_sai_so(gia.iloc[hoc], du_doan_hoc))
            cac_sai_so_giu_ra.append(mh.tinh_sai_so(gia.iloc[giu_ra], du_doan_giu_ra))

            hoi_quy = mh.lay_hoi_quy(da_fit)
            do_lon_sai_so = np.abs(gia.iloc[giu_ra].to_numpy() - du_doan_giu_ra)
            vi_tri = do_lon_sai_so.argmax()
            cac_lan_fit.append({
                "so_cot": hoi_quy.n_features_in_,
                "hang": getattr(hoi_quy, "rank_", None),
                "vi_tri_tin": giu_ra[vi_tri],
                "gia_du_doan": du_doan_giu_ra[vi_tri],
                "do_lon_sai_so": do_lon_sai_so[vi_tri],
            })

    return pd.DataFrame(cac_sai_so_hoc), pd.DataFrame(cac_sai_so_giu_ra), pd.DataFrame(cac_lan_fit)


kq_chinh = do_hai_phia(mo_hinh_chinh, X, gia, cac_luot_chia)
kq_chinh_hoc, kq_chinh_giu_ra, _ = kq_chinh
with threadpool_limits(limits=1, user_api="blas"):
    kq_doi_chieu = mh.kiem_tra_cheo(mo_hinh_chinh, xay_dung)
pd.testing.assert_frame_equal(kq_chinh_giu_ra, kq_doi_chieu)

so_lan_do = len(cac_luot_chia)
lan_lap = np.repeat(np.arange(1, mh.SO_LAN_LAP + 1), mh.SO_PHAN)
phan = np.tile(np.arange(1, mh.SO_PHAN + 1), mh.SO_LAN_LAP)
r2_giu_ra = kq_chinh_giu_ra["r2"]
bang_r2 = pd.DataFrame({"Phần": phan, "Lần lặp": lan_lap, "R²": r2_giu_ra}).pivot(
    index="Phần", columns="Lần lặp", values="R²",
)
display(bang_vn(bang_r2, 3))

rmse_giu_ra = kq_chinh_giu_ra["rmse"]
rmse_cheo = {"trung_binh": rmse_giu_ra.mean(), "do_lech_chuan": rmse_giu_ra.std(ddof=1)}
display(bang_vn(pd.DataFrame({
    "RMSE trung bình (tỷ đồng)": [rmse_cheo["trung_binh"]],
    "Độ lệch chuẩn (tỷ đồng)": [rmse_cheo["do_lech_chuan"]],
}, index=["Phần giữ ra · 15 lượt"]), 3))

# %% [markdown]
# `cross_val_score` tính lại R² phần giữ ra bằng cùng bộ chia để đối chiếu từng lượt.

# %%
with threadpool_limits(limits=1, user_api="blas"):
    r2_sklearn = cross_val_score(mo_hinh_chinh, X, gia, cv=chia_cheo, scoring="r2", error_score="raise")
np.testing.assert_allclose(r2_sklearn, r2_giu_ra, rtol=1e-12, atol=1e-12)

# %%
fig, ax = plt.subplots(layout="constrained")
vi_tri = np.arange(so_lan_do) + lan_lap - 1
for lap in range(1, mh.SO_LAN_LAP + 1):
    thuoc_lan_lap = lan_lap == lap
    x_lap = vi_tri[thuoc_lan_lap]
    ax.plot(x_lap, r2_giu_ra[thuoc_lan_lap], "o-", color=MAU, linewidth=2, markersize=8)
    ax.text(x_lap.mean(), 0.96, f"Lần lặp {lap}", transform=ax.get_xaxis_transform(),
            ha="center", va="top", color=MAU_CHU)
    if lap > 1:
        ax.axvline(x_lap[0] - 1, color="#dddddd", linewidth=1.3)

r2_trung_binh = r2_giu_ra.mean()
ax.axhline(r2_trung_binh, color=MAU_CHU, linestyle="--",
           label=f"Trung bình 15 lượt · {so_vn(r2_trung_binh, 3)}")
ax.set_xticks(vi_tri, phan)
ax.margins(y=0.24)
ax.set(title="R² phần giữ ra trong 5 phần và 3 lần lặp",
       xlabel="Phần giữ ra trong mỗi lần lặp", ylabel="R² của từng lượt đo")
ax.xaxis.grid(False)
ax.yaxis.set_major_formatter(lambda so, _: so_vn(so, 3))
ax.legend(loc="lower right")
chung.luu_hinh(fig, "07-tung-phan")
ma_hinh.append("07-tung-phan")

# %% [markdown]
# ## 4. Tăng bậc đa thức trên cùng 5 biến
#
# Dùng dạng log giá · log diện tích ở bậc 1 đến 6. Phần đa thức áp dụng cho các biến số.
# Số cột là số cột đầu vào của bộ hồi quy sau biến đổi, lấy giá trị lớn nhất qua 15 lượt.
# Hạng là số chiều độc lập của ma trận đầu vào đã trừ trung bình, đọc từ `rank_` của bộ hồi quy.
# Cột cuối đếm số lượt có RMSE phần giữ ra lớn hơn 10 tỷ đồng.
#
# Với các bậc cao, tin có đầu vào xa vùng dữ liệu phần học có thể nhận giá trị đa thức rất lớn.
# Phép đổi ngược từ log giá sang tỷ đồng là phép lấy lũy thừa, có thể phóng đại giá dự đoán.
# Vài sai số như vậy có thể chi phối RMSE trung bình. Bảng ghi cả trung bình và trung vị.
# Hình dùng trung vị, tức giá trị đứng giữa khi sắp xếp 15 lượt đo.

# %%
NGUONG_VO = 10  # tỷ đồng
CAC_BAC = range(1, 7)
kq_theo_bac = {1: kq_chinh}
for bac in range(2, 7):
    kq_theo_bac[bac] = do_hai_phia(mh.tao_pipeline(bien, bac=bac), X, gia, cac_luot_chia)

ket_qua_bac, tin_sai_nhieu_nhat = [], []
for bac in CAC_BAC:
    kq_hoc, kq_giu_ra, cac_lan_fit = kq_theo_bac[bac]
    ket_qua_bac.append({
        "bac": bac,
        "so_cot": cac_lan_fit["so_cot"].max(),
        "hang_nho_nhat": cac_lan_fit["hang"].min(),
        "rmse_hoc_trung_vi": kq_hoc["rmse"].median(),
        "rmse_hoc_trung_binh": kq_hoc["rmse"].mean(),
        "rmse_giu_ra_trung_vi": kq_giu_ra["rmse"].median(),
        "rmse_giu_ra_trung_binh": kq_giu_ra["rmse"].mean(),
        "r2_hoc_trung_vi": kq_hoc["r2"].median(),
        "r2_giu_ra_trung_vi": kq_giu_ra["r2"].median(),
        "so_lan_vuot_nguong": (kq_giu_ra["rmse"] > NGUONG_VO).sum(),
    })
    lan_sai_nhieu = cac_lan_fit["do_lon_sai_so"].idxmax()
    vi_tri_tin = int(cac_lan_fit.loc[lan_sai_nhieu, "vi_tri_tin"])
    thong_tin_tin = X.iloc[vi_tri_tin]
    tin_sai_nhieu_nhat.append({
        "bac": bac,
        **{cot: thong_tin_tin[cot] if pd.notna(thong_tin_tin[cot]) else None for cot in bien},
        "gia_rao": gia.iloc[vi_tri_tin],
        "gia_du_doan": cac_lan_fit.loc[lan_sai_nhieu, "gia_du_doan"],
    })

bang_bac = pd.DataFrame(ket_qua_bac).set_index("bac").rename_axis("Bậc")
display(bang_vn(bang_bac.drop(columns="rmse_hoc_trung_binh").rename(columns={
    "so_cot": "Số cột", "hang_nho_nhat": "Hạng nhỏ nhất",
    "rmse_hoc_trung_vi": "RMSE phần học · trung vị",
    "rmse_giu_ra_trung_vi": "RMSE phần giữ ra · trung vị",
    "rmse_giu_ra_trung_binh": "RMSE phần giữ ra · trung bình",
    "r2_hoc_trung_vi": "R² phần học · trung vị", "r2_giu_ra_trung_vi": "R² phần giữ ra · trung vị",
    "so_lan_vuot_nguong": f"Số lượt RMSE phần giữ ra > {NGUONG_VO} tỷ",
}), 3))

# %% [markdown]
# Mỗi hàng dưới đây lấy tin có độ lớn sai số dự đoán cao nhất trong các phần giữ ra
# của 15 lượt đo ở bậc tương ứng. Diện tích đất tính bằng m², hai cột giá tính bằng tỷ đồng.
# Dấu gạch biểu thị ô trống trong dữ liệu gốc.

# %%
display(bang_vn(pd.DataFrame(tin_sai_nhieu_nhat).set_index("bac").rename_axis("Bậc").rename(columns={
    **mh.TEN_BIEN, "land_area_m2": "Diện tích đất (m²)",
    "gia_rao": "Giá rao (tỷ đồng)", "gia_du_doan": "Giá dự đoán (tỷ đồng)",
})))

# %%
def ve_theo_bac(ten, tieu_de, nhan_doc, co_chu, le):
    """Vẽ hai đường trung vị với nhãn số trên hai phía của các điểm."""
    fig, ax = plt.subplots(layout="constrained")
    fig.get_layout_engine().set(w_pad=0.12, h_pad=0.12)
    for phia, nhan, mau, ky_hieu, lech in (
        ("hoc", "Phần học", MAU_HAI, "s", -17 if ten == "rmse" else 14),
        ("giu_ra", "Phần giữ ra", MAU, "o", 16 if ten == "rmse" else -15),
    ):
        cac_gia_tri = bang_bac[f"{ten}_{phia}_trung_vi"]
        ax.plot(CAC_BAC, cac_gia_tri, marker=ky_hieu, markersize=9, linewidth=2.8, color=mau, label=nhan)
        for bac, so in cac_gia_tri.items():
            # Lùi nhãn bậc 5 sang trái để chừa khoảng trống cho đoạn dốc đến bậc 6.
            lech_ngang = -10 if phia == "giu_ra" and bac == 5 else 0
            ax.annotate(so_vn(so, le), (bac, so), xytext=(lech_ngang, lech), textcoords="offset points",
                        ha="right" if lech_ngang else "center", va="bottom" if lech > 0 else "top",
                        color=MAU_CHU, fontsize=co_chu)

    ax.set_title(tieu_de, fontsize=co_chu + 4, pad=14)
    ax.set_xlabel("Bậc đa thức", fontsize=co_chu)
    ax.set_ylabel(nhan_doc, fontsize=co_chu)
    ax.set_xticks(list(CAC_BAC))
    ax.tick_params(labelsize=co_chu)
    ax.yaxis.set_major_formatter(lambda so, _: so_vn(so, 0 if ten == "rmse" else 1))
    ax.margins(x=0.08, y=0.15)
    ax.legend(loc="upper left", fontsize=co_chu)
    return fig, ax


fig, ax = ve_theo_bac("rmse", "RMSE phần học và phần giữ ra theo bậc đa thức",
                     "RMSE trung vị của 15 lượt đo (tỷ đồng)", CO_CHU_LON, 2)
ax.set_ylim(bottom=0)
ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=7))
chung.luu_hinh(fig, "07-bac-rmse")
ma_hinh.append("07-bac-rmse")

# %%
fig, ax = ve_theo_bac("r2", "R² phần học và phần giữ ra theo bậc đa thức",
                     "R² trung vị của 15 lượt đo", 14, 3)
ax.axhline(0, color=MAU_CHU, linewidth=1.2, linestyle="--")
ax.legend(loc="lower left")
chung.luu_hinh(fig, "07-bac-r2")
ma_hinh.append("07-bac-r2")

# %% [markdown]
# ## 5. So sánh các mô hình
#
# Bảng chính giữ cùng 5 biến đầu vào. Mỗi cấu hình dùng cùng 15 lượt chia và mỗi thước đo là
# trung bình của 15 giá trị tương ứng. Số cột lấy giá trị lớn nhất qua các lượt fit.
#
# - MAE là trung bình độ lớn sai số, tính bằng tỷ đồng.
# - Sai số phần trăm của mỗi lượt là trung vị của độ lớn sai số chia cho giá rao, tính theo phần trăm.
# - Số dự đoán âm là số giá dự đoán dưới 0, tính trung bình theo lượt.
# - Chênh RMSE lấy RMSE phần giữ ra của cấu hình trừ RMSE của mô hình chính theo từng lượt.
#   `chenh_lech` tính trung bình và sai số chuẩn của các chênh lệch theo cặp, có hiệu chỉnh
#   vì các lượt chia dùng chung nhiều tin.

# %%
TEN_COT_SO_SANH = {
    "dang": "Dạng", "ten_bac": "Mô hình", "so_cot": "Số cột",
    "rmse_hoc": "RMSE phần học (tỷ đồng)", "rmse": "RMSE phần giữ ra (tỷ đồng)",
    "mae": "MAE phần giữ ra (tỷ đồng)", "r2": "R² phần giữ ra",
    "sai_so_phan_tram": "Sai số phần giữ ra (%)", "so_du_doan_am": "Số dự đoán âm phần giữ ra",
    "chenh_rmse": "Chênh RMSE (tỷ đồng)", "sai_so_chuan": "Sai số chuẩn của chênh lệch (tỷ đồng)",
}


def tom_tat_mo_hinh(dang, bac, ket_qua):
    kq_hoc, kq_giu_ra, cac_lan_fit = ket_qua
    cot_giu_ra = ["rmse", "mae", "r2", "sai_so_phan_tram", "so_du_doan_am"]
    return {
        "dang": dang,
        "bac": bac,
        "so_cot": cac_lan_fit["so_cot"].max(),
        "rmse_hoc": kq_hoc["rmse"].mean(),
        **kq_giu_ra[cot_giu_ra].mean().to_dict(),
    }


so_sanh_nam_bien = []
kq_hoi_quy_thuong = {}
for dang, (muc_tieu, cot_log) in DANG.items():
    for bac, ten_bac in TEN_BAC.items():
        if dang == DANG_LOG:
            ket_qua = kq_theo_bac[bac]
        else:
            pipe = mh.tao_pipeline(bien, muc_tieu, bac=bac, cot_lay_log=cot_log)
            ket_qua = do_hai_phia(pipe, X, gia, cac_luot_chia)
        kq_hoi_quy_thuong[dang, bac] = ket_qua
        chenh_rmse, sai_so_chuan = mh.chenh_lech(ket_qua[1], kq_chinh_giu_ra)
        so_sanh_nam_bien.append({
            **tom_tat_mo_hinh(dang, bac, ket_qua),
            "ten_bac": ten_bac,
            "chenh_rmse": chenh_rmse,
            "sai_so_chuan": sai_so_chuan,
        })

bang_so_sanh = pd.DataFrame(so_sanh_nam_bien)
display(bang_vn(bang_so_sanh.drop(columns="bac").set_index(["dang", "ten_bac"]).rename(
    columns=TEN_COT_SO_SANH,
).rename_axis(["Dạng", "Mô hình"]), 3))

# %%
fig, ax = plt.subplots(layout="constrained")
fig.get_layout_engine().set(w_pad=0.12, h_pad=0.12)
nhan = [f"{dong['dang']} · Bậc {dong['bac']}" for dong in so_sanh_nam_bien]
mau = [MAU if dong["dang"] == DANG_LOG and dong["bac"] == 1 else MAU_PHU for dong in so_sanh_nam_bien]
thanh = ax.barh(nhan, bang_so_sanh["rmse"], height=0.58, color=mau)
ax.bar_label(thanh, [so_vn(so) for so in bang_so_sanh["rmse"]], padding=8, fontsize=CO_CHU_LON, color=MAU_CHU)
ax.invert_yaxis()
ax.yaxis.grid(False)
ax.margins(x=0.14)
ax.set_xlim(left=0)
ax.tick_params(labelsize=CO_CHU_LON)
ax.xaxis.set_major_formatter(lambda so, _: so_vn(so, 0))
ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=7))
ax.set_title("RMSE phần giữ ra của sáu mô hình cùng 5 biến", fontsize=CO_CHU_LON + 4, pad=14)
ax.set_xlabel("RMSE trung bình của 15 lượt đo (tỷ đồng)", fontsize=CO_CHU_LON)
chung.luu_hinh(fig, "07-so-sanh")
ma_hinh.append("07-so-sanh")

# %% [markdown]
# ### Mô hình một biến diện tích đất
#
# Bảng riêng dùng diện tích đất làm đầu vào ở bậc 1. Đối chiếu mỗi hàng với hàng cùng dạng
# và cùng bậc trong bảng 5 biến cho biết sai số thay đổi thế nào khi thêm biến.
# Phép đối chiếu này chỉ dùng để đọc ảnh hưởng của tập biến đầu vào.

# %%
bien_don = ["land_area_m2"]
so_sanh_mot_bien = []
for dang, (muc_tieu, cot_log) in DANG.items():
    pipe = mh.tao_pipeline(bien_don, muc_tieu, bac=1, cot_lay_log=cot_log)
    ket_qua = do_hai_phia(pipe, X[bien_don], gia, cac_luot_chia)
    so_sanh_mot_bien.append(tom_tat_mo_hinh(dang, 1, ket_qua))

display(bang_vn(pd.DataFrame(so_sanh_mot_bien).set_index("dang").rename_axis("Dạng").rename(columns={
    **TEN_COT_SO_SANH, "bac": "Bậc",
}), 3))

# %% [markdown]
# ## 6. Hồi quy Ridge
#
# Ridge thêm vào tổng bình phương sai số một khoản phạt bằng `alpha` nhân tổng bình phương
# các hệ số hồi quy, trừ hệ số chặn. `alpha` càng lớn thì mức phạt càng mạnh.
# Với `alpha = 0`, bài toán là hồi quy tuyến tính thường.
#
# Giữ 5 biến, dạng log giá · log diện tích và bậc 1. Thử 13 giá trị `alpha` từ 10⁻³ đến 10³,
# cách đều trên thang log. Mỗi điểm là RMSE trung bình của 15 lượt đo trên cùng cách chia.
# Hai vạch đứt biểu thị RMSE của hồi quy thường ở phần học và phần giữ ra.

# %%
CAC_ALPHA = np.logspace(-3, 3, 13)
ma_hinh_phan_2 = []


def luu_hinh_phan_2(fig, ma):
    chung.luu_hinh(fig, ma)
    ma_hinh_phan_2.append(ma)


kq_theo_alpha = {}
for alpha in CAC_ALPHA:
    pipe = mh.tao_pipeline(bien, hoi_quy=Ridge(alpha=alpha))
    kq_theo_alpha[alpha] = do_hai_phia(pipe, X, gia, cac_luot_chia)

bang_alpha = pd.DataFrame([
    {"alpha": alpha, "rmse_hoc": kq_hoc["rmse"].mean(), "rmse_giu_ra": kq_giu_ra["rmse"].mean()}
    for alpha, (kq_hoc, kq_giu_ra, _) in kq_theo_alpha.items()
])
TEN_RMSE_HAI_PHIA = {
    "rmse_hoc": "RMSE phần học (tỷ đồng)", "rmse_giu_ra": "RMSE phần giữ ra (tỷ đồng)",
}
display(bang_vn(bang_alpha.rename(columns=TEN_RMSE_HAI_PHIA), 3))

# %%
fig, ax = plt.subplots(layout="constrained")
for cot, ten, mau, ky_hieu, kq_thuong in (
    ("rmse_hoc", "Phần học", MAU_HAI, "s", kq_chinh_hoc),
    ("rmse_giu_ra", "Phần giữ ra", MAU, "o", kq_chinh_giu_ra),
):
    ax.plot(bang_alpha["alpha"], bang_alpha[cot], marker=ky_hieu, color=mau, linewidth=2.5,
            label=f"Ridge · {ten.lower()}")
    ax.axhline(kq_thuong["rmse"].mean(), color=mau, linestyle="--", linewidth=1.8,
               label=f"Hồi quy thường · {ten.lower()}")
ax.set(xscale="log", title="RMSE theo alpha của mô hình Ridge bậc 1",
       xlabel="Alpha (thang log)", ylabel="RMSE trung bình của 15 lượt đo (tỷ đồng)")
ax.set_xticks(CAC_ALPHA[::2], ["10⁻³", "10⁻²", "10⁻¹", "1", "10", "10²", "10³"])
ax.yaxis.set_major_formatter(lambda so, _: so_vn(so, 1))
ax.legend(loc="upper left", ncols=2)
luu_hinh_phan_2(fig, "07-alpha")

# %% [markdown]
# ## 7. Grid Search
#
# `GridSearchCV` thử bậc 1, 2, 3 với 13 giá trị `alpha` trên cùng 15 lượt chia.
# Pipeline trả giá theo tỷ đồng, nên đổi dấu điểm `neg_root_mean_squared_error` cho ra RMSE
# phần giữ ra theo tỷ đồng. Mỗi ô là trung bình của 15 lượt. Bảng dưới lưới lấy RMSE nhỏ nhất
# ở mỗi bậc. Nếu RMSE bằng nhau trong cùng một bậc, lấy `alpha` nhỏ hơn.

# %%
COT_BAC = "bien_doi__so__da_thuc__degree"
COT_ALPHA = "hoi_quy__regressor__alpha"
tim_luoi = GridSearchCV(
    mh.tao_pipeline(bien, hoi_quy=Ridge()),
    {COT_BAC: list(TEN_BAC), COT_ALPHA: CAC_ALPHA.tolist()},
    cv=cac_luot_chia, scoring="neg_root_mean_squared_error", refit=False, n_jobs=4, error_score="raise",
)
with joblib.parallel_backend("threading"), threadpool_limits(limits=1, user_api="blas"):
    tim_luoi.fit(X, gia)

luoi = tim_luoi.cv_results_
bang_luoi = pd.DataFrame({
    "bac": [tham_so[COT_BAC] for tham_so in luoi["params"]],
    "alpha": [tham_so[COT_ALPHA] for tham_so in luoi["params"]],
    "rmse": -luoi["mean_test_score"],
})
bang_luoi_theo_bac = bang_luoi.pivot(index="alpha", columns="bac", values="rmse")
np.testing.assert_allclose(bang_luoi_theo_bac[1], bang_alpha["rmse_giu_ra"], rtol=1e-12, atol=1e-12)
chi_so_ridge_tot_nhat = bang_luoi.groupby("bac")["rmse"].idxmin()
ridge_tot_nhat = bang_luoi.loc[chi_so_ridge_tot_nhat]

luoi_hien_thi = bang_luoi_theo_bac.rename(columns=lambda bac: f"Bậc {bac} (tỷ đồng)")
luoi_hien_thi.index = pd.Index([so_vn(a, 6).rstrip("0").rstrip(",") for a in luoi_hien_thi.index], name="Alpha")
display(bang_vn(luoi_hien_thi, 3))
display(bang_vn(ridge_tot_nhat.set_index("bac").rename_axis("Bậc").rename(columns={
    "alpha": "Alpha", "rmse": "RMSE phần giữ ra (tỷ đồng)",
}), 3))

# %% [markdown]
# ## 8. Chọn mô hình cuối
#
# Xét chín mô hình cùng 5 biến gồm hồi quy thường của hai dạng ở bậc 1, 2, 3 và Ridge tốt nhất
# của từng bậc. Lấy mô hình có RMSE kiểm tra chéo trung bình nhỏ nhất làm mốc.
# `chenh_lech` lấy hiệu RMSE so với mốc theo từng lượt chia rồi tính trung bình và sai số chuẩn
# của hiệu, có hiệu chỉnh vì các lượt dùng chung nhiều tin. Mô hình có mức chênh không quá
# một sai số chuẩn của chính mức chênh đó được xếp vào nhóm ngang nhau.
#
# Trong nhóm ngang nhau, chọn mô hình có ít cột nhất sau biến đổi, lấy số cột lớn nhất qua 15
# lượt fit. Nếu cùng số cột thì ưu tiên hồi quy thường trước Ridge. Nếu vẫn bằng nhau, ưu tiên
# RMSE kiểm tra chéo nhỏ hơn, rồi theo thứ tự trong bảng. Cuối ô có phép đối chiếu mô hình được
# chọn với mô hình chính của notebook 06, để mọi notebook nói về cùng một mô hình.

# %%
THUONG, RIDGE = "Hồi quy thường", "Ridge"
cac_pipeline = {}
cac_ket_qua = {}
cac_cau_hinh = {}
for dang, (muc_tieu, cot_log) in DANG.items():
    for bac in TEN_BAC:
        ten = f"{THUONG} · {dang} · Bậc {bac}"
        cac_pipeline[ten] = mh.tao_pipeline(bien, muc_tieu, bac=bac, cot_lay_log=cot_log)
        cac_ket_qua[ten] = kq_hoi_quy_thuong[dang, bac]
        cac_cau_hinh[ten] = {"hoi_quy": THUONG, "dang": dang, "bac": bac, "alpha": 0.0}

for dong in ridge_tot_nhat.itertuples(index=False):
    ten = f"{RIDGE} · {DANG_LOG} · Bậc {dong.bac}"
    pipe = mh.tao_pipeline(bien, bac=dong.bac, hoi_quy=Ridge(alpha=dong.alpha))
    ket_qua = kq_theo_alpha[dong.alpha] if dong.bac == 1 else do_hai_phia(pipe, X, gia, cac_luot_chia)
    np.testing.assert_allclose(ket_qua[1]["rmse"].mean(), dong.rmse, rtol=1e-12, atol=1e-12)
    cac_pipeline[ten] = pipe
    cac_ket_qua[ten] = ket_qua
    cac_cau_hinh[ten] = {"hoi_quy": RIDGE, "dang": DANG_LOG, "bac": dong.bac, "alpha": dong.alpha}

rmse_tung_mo_hinh = {ten: kq[1]["rmse"].mean() for ten, kq in cac_ket_qua.items()}
ten_moc = min(rmse_tung_mo_hinh, key=rmse_tung_mo_hinh.get)
bang_chon = []
for ten, ket_qua in cac_ket_qua.items():
    chenh_rmse, sai_so_chuan = mh.chenh_lech(ket_qua[1], cac_ket_qua[ten_moc][1])
    bang_chon.append({
        "mo_hinh": ten, **cac_cau_hinh[ten], "rmse": rmse_tung_mo_hinh[ten],
        "so_cot": int(ket_qua[2]["so_cot"].max()), "chenh_rmse": chenh_rmse, "sai_so_chuan": sai_so_chuan,
        "la_moc": ten == ten_moc, "ngang_nhau": chenh_rmse <= sai_so_chuan,
    })
dong_duoc_chon = min(
    (dong for dong in bang_chon if dong["ngang_nhau"]),
    key=lambda dong: (dong["so_cot"], dong["hoi_quy"] != THUONG, dong["rmse"]),
)
ten_duoc_chon = dong_duoc_chon["mo_hinh"]
for dong in bang_chon:
    dong["duoc_chon"] = dong["mo_hinh"] == ten_duoc_chon

bang_chon_hien_thi = pd.DataFrame(bang_chon).set_index("mo_hinh")
for cot in ["la_moc", "ngang_nhau", "duoc_chon"]:
    bang_chon_hien_thi[cot] = bang_chon_hien_thi[cot].map({True: "Có", False: "—"})
display(bang_vn(bang_chon_hien_thi.drop(columns=["hoi_quy", "dang", "bac"]).rename_axis("Mô hình").rename(columns={
    **TEN_COT_SO_SANH, "alpha": "Alpha", "la_moc": "Mốc", "ngang_nhau": "Ngang nhau", "duoc_chon": "Được chọn",
}), 3))
print(f"Mô hình được chọn là {ten_duoc_chon}.")
assert cac_cau_hinh[ten_duoc_chon] == {"hoi_quy": THUONG, "dang": DANG_LOG, "bac": 1, "alpha": 0.0}, (
    f"{ten_duoc_chon} khác mô hình chính của notebook 06, cần cập nhật notebook 06 trước."
)

# %% [markdown]
# ## 9. Mở tập kiểm tra
#
# Dùng lại cách chia ở mục 1 và kiểm tra tập xây dựng có đúng các hàng và giá trị đã dùng.
# Mỗi mô hình được fit trên cả 3.097 tin xây dựng rồi dự đoán cho 1.328 tin kiểm tra.
#
# ### Bảng 1. Thước đo của mô hình đã chọn
#
# MSE là trung bình bình phương sai số. Sai số phần trăm là trung vị của `100 × |y − ŷ| / y`.
# RSE chia tổng bình phương sai số cho tổng bình phương độ lệch của giá rao so với trung bình
# giá rao của tập kiểm tra. RAE dùng tổng độ lớn sai số và tổng độ lệch tuyệt đối tương ứng.
# Tỉ lệ trong mỗi ngưỡng đếm các tin có sai số phần trăm nhỏ hơn hoặc bằng ngưỡng đó.
#
# Khoảng tin cậy 95% lấy hai phân vị 2,5% và 97,5% của 2.000 mẫu bootstrap. Mỗi mẫu rút có
# hoàn lại 1.328 cặp giá rao và giá dự đoán từ tập kiểm tra, với hạt giống cố định. Các mẫu
# dùng giá dự đoán của mô hình đã fit trên tập xây dựng.

# %%
tin = mh.doc_du_lieu()
xay_dung_doi_chieu, kiem_tra = mh.chia_tap(tin)
assert xay_dung_doi_chieu.equals(xay_dung), "Tập xây dựng khác với tập đã dùng để chọn mô hình."
assert len(kiem_tra) == 1_328 and len(tin) == 4_425
X_kiem_tra = kiem_tra[bien]
gia_kiem_tra = mh.gia_ty(kiem_tra).to_numpy()
TEN_DON_BIEN = "Diện tích đất · Log giá · Bậc 1"
pipe_don_bien = mh.tao_pipeline(bien_don)
da_fit_xay_dung = {}
du_doan_xay_dung = {}
du_doan_kiem_tra = {}
with threadpool_limits(limits=1, user_api="blas"):
    for ten, pipe in {**cac_pipeline, TEN_DON_BIEN: pipe_don_bien}.items():
        da_fit = clone(pipe).fit(X, gia)
        da_fit_xay_dung[ten] = da_fit
        du_doan_xay_dung[ten] = da_fit.predict(X)
        du_doan_kiem_tra[ten] = da_fit.predict(X_kiem_tra)

gia_du_doan_kiem_tra = du_doan_kiem_tra[ten_duoc_chon]
phan_du_kiem_tra = gia_kiem_tra - gia_du_doan_kiem_tra
sai_so_tuyet_doi = np.abs(phan_du_kiem_tra)
sai_so_pct = 100 * sai_so_tuyet_doi / gia_kiem_tra
do_lech_gia = gia_kiem_tra - gia_kiem_tra.mean()
CAC_NGUONG_PCT = (10, 20, 30)
thuoc_do_kiem_tra = {
    **mh.tinh_sai_so(gia_kiem_tra, gia_du_doan_kiem_tra),
    "rse": np.sum(phan_du_kiem_tra ** 2) / np.sum(do_lech_gia ** 2),
    "rae": sai_so_tuyet_doi.sum() / np.abs(do_lech_gia).sum(),
    **{f"ti_le_trong_{nguong}_pct": 100 * (sai_so_pct <= nguong).mean() for nguong in CAC_NGUONG_PCT},
}

SO_MAU_BOOTSTRAP, HAT_GIONG_BOOTSTRAP = 2_000, 42
bo_sinh_so = np.random.default_rng(HAT_GIONG_BOOTSTRAP)
chi_so_bootstrap = bo_sinh_so.integers(0, len(kiem_tra), size=(SO_MAU_BOOTSTRAP, len(kiem_tra)))
gia_bootstrap = gia_kiem_tra[chi_so_bootstrap]
do_lon_bootstrap = sai_so_tuyet_doi[chi_so_bootstrap]
mse_bootstrap = (do_lon_bootstrap ** 2).mean(axis=1)
khoang_tin_cay = {}
for ten, cac_gia_tri in {
    "rmse": np.sqrt(mse_bootstrap),
    "mae": do_lon_bootstrap.mean(axis=1),
    "r2": 1 - mse_bootstrap / gia_bootstrap.var(axis=1),
    "sai_so_phan_tram": np.median(sai_so_pct[chi_so_bootstrap], axis=1),
}.items():
    can_duoi, can_tren = np.quantile(cac_gia_tri, [0.025, 0.975])
    khoang_tin_cay[ten] = {"can_duoi": can_duoi, "can_tren": can_tren}

TEN_THUOC_DO = {
    "mse": "MSE (tỷ đồng)²", "rmse": "RMSE (tỷ đồng)", "mae": "MAE (tỷ đồng)", "r2": "R²",
    "rse": "RSE", "rae": "RAE", "sai_so_phan_tram": "Sai số phần trăm trung vị (%)",
    "so_du_doan_am": "Số dự đoán âm",
    **{f"ti_le_trong_{n}_pct": f"Tỉ lệ tin có sai số trong {n}% (%)" for n in CAC_NGUONG_PCT},
}
bang_thuoc_do = pd.DataFrame([
    {"Thước đo": nhan, "Giá trị": so_vn(thuoc_do_kiem_tra[ten], 0 if ten == "so_du_doan_am" else 3),
     "Khoảng tin cậy 95%": " đến ".join(so_vn(can, 3) for can in khoang_tin_cay.get(ten, {}).values()) or "—"}
    for ten, nhan in TEN_THUOC_DO.items()
]).set_index("Thước đo")
display(bang_thuoc_do)

# %% [markdown]
# ### Bảng 2. Các mô hình cùng 5 biến để tham khảo
#
# Hai nhóm cột ngoài cùng đo các mô hình fit trên cả tập xây dựng. Nhóm giữa lấy trung bình
# các thước đo của 15 phần giữ ra. Lựa chọn ở mục 8 được giữ nguyên sau phép đo này.

# %%
COT_DOI_CHIEU = ["rmse", "mae", "r2"]


def do_ba_noi(ten, kq_cheo):
    kq_xay_dung = mh.tinh_sai_so(gia, du_doan_xay_dung[ten])
    kq_kiem_tra = mh.tinh_sai_so(gia_kiem_tra, du_doan_kiem_tra[ten])
    return {
        "xay_dung": {cot: kq_xay_dung[cot] for cot in COT_DOI_CHIEU},
        "kiem_tra_cheo": {cot: kq_cheo[cot] for cot in COT_DOI_CHIEU},
        "kiem_tra": {cot: kq_kiem_tra[cot] for cot in COT_DOI_CHIEU},
    }


def hien_bang_ba_noi(cac_dong):
    ten_tap = {"xay_dung": "Tập xây dựng", "kiem_tra_cheo": "Kiểm tra chéo", "kiem_tra": "Tập kiểm tra"}
    bang = pd.DataFrame.from_dict({
        ten: {(ten_tap[tap], TEN_THUOC_DO[cot]): so for tap, kq in ba_noi.items() for cot, so in kq.items()}
        for ten, ba_noi in cac_dong.items()
    }, orient="index")
    with pd.option_context("display.max_columns", None):
        display(bang_vn(bang.rename_axis("Mô hình"), 3))


doi_chieu_nam_bien = {
    ten: do_ba_noi(ten, ket_qua[1][COT_DOI_CHIEU].mean()) for ten, ket_qua in cac_ket_qua.items()
}
hien_bang_ba_noi(doi_chieu_nam_bien)

# %% [markdown]
# ### Bảng 3. Mô hình một biến diện tích đất
#
# Mô hình bậc 1 học log giá theo log diện tích đất. Ba nhóm cột dùng cùng cách tính với bảng 2.

# %%
kq_cheo_don_bien = next(dong for dong in so_sanh_mot_bien if dong["dang"] == DANG_LOG)
doi_chieu_mot_bien = {TEN_DON_BIEN: do_ba_noi(TEN_DON_BIEN, kq_cheo_don_bien)}
hien_bang_ba_noi(doi_chieu_mot_bien)

# %% [markdown]
# ## 10. Đọc sai số trên tập kiểm tra bằng hình
#
# Các hình và bảng dưới đây dùng mô hình đã chọn. Ở hình đối chiếu, hai trục dùng thang log
# và nhãn theo tỷ đồng. Đường chéo biểu thị giá dự đoán bằng giá rao. Hình phần dư lấy giá rao
# trừ giá dự đoán và dùng lại khung trục của hình phần dư đa biến log giá ở notebook 06.
# Hình mật độ dùng độ rộng làm trơn 0,50 tỷ đồng như notebook 06 và giới hạn trục ngang ở
# phân vị 99% của giá rao kiểm tra. Số tin ngoài khung chỉ mô tả phần hiển thị của hình.

# %%
KIEU_DIEM = {"s": 24, "alpha": 0.3, "color": MAU, "linewidths": 0}
NHAN_DIEM_KIEM_TRA = f"Tin kiểm tra (n = {so_vn(len(kiem_tra), 0)})"

fig, ax = plt.subplots(layout="constrained")
assert (gia_kiem_tra > 0).all() and (gia_du_doan_kiem_tra > 0).all(), "Thang log cần giá dương."
can_duoi = min(gia_kiem_tra.min(), gia_du_doan_kiem_tra.min()) / 1.10
can_tren = max(gia_kiem_tra.max(), gia_du_doan_kiem_tra.max()) * 1.10
ax.scatter(gia_du_doan_kiem_tra, gia_kiem_tra, **KIEU_DIEM)
ax.plot([can_duoi, can_tren], [can_duoi, can_tren], "--", color=MAU_HAI, linewidth=2.5,
        label="Giá dự đoán bằng giá rao")
ax.set(xscale="log", yscale="log", xlim=(can_duoi, can_tren), ylim=(can_duoi, can_tren))
moc_gia = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1_000]
moc_trong_khung = [moc for moc in moc_gia if can_duoi <= moc <= can_tren]
for truc in (ax.xaxis, ax.yaxis):
    truc.set_ticks(moc_trong_khung, [f"{moc:g}".replace(".", ",") for moc in moc_trong_khung])
    truc.set_minor_formatter(NullFormatter())
ax.tick_params(labelsize=CO_CHU_LON)
ax.set_title("Giá dự đoán và giá rao bán trên tập kiểm tra", fontsize=CO_CHU_LON + 4, pad=14)
ax.set_xlabel("Giá dự đoán (tỷ đồng, thang log)", fontsize=CO_CHU_LON)
ax.set_ylabel("Giá rao bán (tỷ đồng, thang log)", fontsize=CO_CHU_LON)
ax.legend(loc="upper left", fontsize=CO_CHU_LON)
luu_hinh_phan_2(fig, "07-du-doan-thuc-te")

# %%
# Dựng lại khung của notebook 06 từ bốn mô hình nhiều biến và mô hình đơn biến học giá.
with threadpool_limits(limits=1, user_api="blas"):
    pipe_don_gia = mh.tao_pipeline(bien_don, GIA, cot_lay_log=()).fit(X, gia)
    phan_du_don_gia = gia.to_numpy() - pipe_don_gia.predict(X)
cac_day_du_doan = [
    du_doan_xay_dung[f"{THUONG} · {dang} · Bậc {bac}"]
    for dang, bac in [(DANG_GIA, 1), (DANG_LOG, 1), (DANG_LOG, 2), (DANG_LOG, 3)]
]
moi_du_doan = np.concatenate(cac_day_du_doan)
moi_phan_du = np.concatenate([phan_du_don_gia, *(gia.to_numpy() - day for day in cac_day_du_doan)])
khung_du_doan = (moi_du_doan.min() - 1, np.quantile(moi_du_doan, 0.99))
khung_phan_du = np.quantile(moi_phan_du, [0.005, 0.995])
trong_khung = (
    (gia_du_doan_kiem_tra >= khung_du_doan[0]) & (gia_du_doan_kiem_tra <= khung_du_doan[1])
    & (phan_du_kiem_tra >= khung_phan_du[0]) & (phan_du_kiem_tra <= khung_phan_du[1])
)
so_tin_ngoai_khung = int((~trong_khung).sum())


def dat_chu_thich(ax, tieu_de):
    ax.set_title(tieu_de, pad=44)
    chu_thich = ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncols=2, frameon=False, markerscale=2)
    for ky_hieu in chu_thich.legend_handles:
        ky_hieu.set_alpha(1)


fig, ax = plt.subplots(layout="constrained")
ax.scatter(gia_du_doan_kiem_tra, phan_du_kiem_tra, label=NHAN_DIEM_KIEM_TRA, **KIEU_DIEM)
ax.axhline(0, color=MAU_HAI, linewidth=2.5, linestyle="--", label="Phần dư bằng 0")
ax.set(
    xlim=khung_du_doan, ylim=khung_phan_du, ylabel="Phần dư y − ŷ (tỷ đồng)",
    xlabel=f"Giá dự đoán ŷ (tỷ đồng)\nTrục ngang cắt tại {so_vn(khung_du_doan[1])}, trục dọc cắt tại "
           f"{so_vn(khung_phan_du[0])} và {so_vn(khung_phan_du[1])} · {so_vn(so_tin_ngoai_khung, 0)} tin ngoài khung",
)
for truc in (ax.xaxis, ax.yaxis):
    truc.set_major_formatter(lambda so, _: so_vn(so, 0))
dat_chu_thich(ax, "Phần dư theo giá dự đoán trên tập kiểm tra")
luu_hinh_phan_2(fig, "07-residual-kiem-tra")

# %%
BE_RONG_LAM_TRON = 0.5
khung_gia = (min(gia_kiem_tra.min(), gia_du_doan_kiem_tra.min()) - 1, np.quantile(gia_kiem_tra, 0.99))
fig, ax = plt.subplots(layout="constrained")
for day, mau, net, nhan in (
    (gia_kiem_tra, MAU, "-", "Giá rao bán"),
    (gia_du_doan_kiem_tra, MAU_HAI, "--", "Giá dự đoán"),
):
    sns.kdeplot(x=day, bw_method=BE_RONG_LAM_TRON / day.std(ddof=1), clip=khung_gia, gridsize=600,
                color=mau, linestyle=net, linewidth=3.5, label=nhan, ax=ax)
ax.set(
    xlim=khung_gia, ylim=(0, None), ylabel="Mật độ",
    xlabel=f"Giá (tỷ đồng)\nTrục ngang cắt tại {so_vn(khung_gia[1])} · Ngoài khung: "
           f"{(gia_kiem_tra > khung_gia[1]).sum()} giá rao, {(gia_du_doan_kiem_tra > khung_gia[1]).sum()} giá dự đoán",
)
ax.xaxis.set_major_formatter(lambda so, _: so_vn(so, 0))
ax.yaxis.set_major_formatter(lambda so, _: so_vn(so))
dat_chu_thich(ax, "Phân phối giá rao bán và giá dự đoán trên tập kiểm tra")
luu_hinh_phan_2(fig, "07-phan-phoi-kiem-tra")

# %% [markdown]
# ### Sai số theo nhóm giá dự đoán và theo quận, huyện
#
# Mỗi khoảng giá gồm cận dưới và đến dưới cận trên. Cột tỉ số lấy trung vị các tỉ số giá rao
# chia cho giá dự đoán của từng tin. Bảng theo quận, huyện chỉ hiện nhóm có ít nhất 10 tin.
# Hình cột dùng sai số phần trăm trung vị và ghi số tin dưới tên mỗi nhóm giá dự đoán.

# %%
MOC_NHOM_GIA = (3, 5, 8, 15)  # tỷ đồng
SO_TIN_TOI_THIEU_QUAN = 10
moc_vn = [f"{m:g}".replace(".", ",") for m in MOC_NHOM_GIA]
ten_nhom_gia = [f"Dưới {moc_vn[0]}",
                *(f"{duoi} đến dưới {tren}" for duoi, tren in zip(moc_vn, moc_vn[1:])),
                f"Từ {moc_vn[-1]}"]
bang_sai_so_tin = X_kiem_tra.copy()
bang_sai_so_tin["gia_rao"] = gia_kiem_tra
bang_sai_so_tin["gia_du_doan"] = gia_du_doan_kiem_tra
bang_sai_so_tin["sai_so_tuyet_doi"] = sai_so_tuyet_doi
bang_sai_so_tin["sai_so_phan_tram"] = sai_so_pct
bang_sai_so_tin["ti_so_gia"] = gia_kiem_tra / gia_du_doan_kiem_tra
bang_sai_so_tin["nhom_gia"] = pd.cut(gia_du_doan_kiem_tra, [-np.inf, *MOC_NHOM_GIA, np.inf],
                                     labels=ten_nhom_gia, right=False)


def tom_tat_sai_so_nhom(cot_nhom):
    return bang_sai_so_tin.groupby(cot_nhom, observed=False).agg(
        so_tin=("gia_rao", "size"), sai_so_phan_tram=("sai_so_phan_tram", "median"),
        mae=("sai_so_tuyet_doi", "mean"), ti_so_gia=("ti_so_gia", "median"),
    )


bang_theo_gia = tom_tat_sai_so_nhom("nhom_gia")
bang_theo_quan = tom_tat_sai_so_nhom("district").sort_values("so_tin", ascending=False, kind="stable")
bang_theo_quan = bang_theo_quan.loc[bang_theo_quan["so_tin"] >= SO_TIN_TOI_THIEU_QUAN]
TEN_COT_NHOM = {
    "so_tin": "Số tin", "sai_so_phan_tram": "Sai số phần trăm trung vị (%)", "mae": "MAE (tỷ đồng)",
    "ti_so_gia": "Trung vị của giá rao / giá dự đoán",
}
display(bang_vn(bang_theo_gia.rename_axis("Nhóm giá dự đoán (tỷ đồng)").rename(columns=TEN_COT_NHOM)))
display(bang_vn(bang_theo_quan.rename_axis("Quận, huyện").rename(columns=TEN_COT_NHOM)))

# %%
fig, ax = plt.subplots(layout="constrained")
ten_cot_gia = [f"{ten}\n{so_vn(n, 0)} tin" for ten, n in bang_theo_gia["so_tin"].items()]
thanh = ax.bar(ten_cot_gia, bang_theo_gia["sai_so_phan_tram"], width=0.63, color=MAU)
ax.bar_label(thanh, [f"{so_vn(so, 1)}%" if pd.notna(so) else "" for so in bang_theo_gia["sai_so_phan_tram"]],
             padding=8, fontsize=CO_CHU_LON, color=MAU_CHU)
ax.set_title("Sai số phần trăm theo nhóm giá dự đoán trên tập kiểm tra", fontsize=CO_CHU_LON + 4, pad=14)
ax.set_xlabel("Nhóm giá dự đoán (tỷ đồng)", fontsize=CO_CHU_LON)
ax.set_ylabel("Sai số phần trăm trung vị (%)", fontsize=CO_CHU_LON)
ax.tick_params(labelsize=CO_CHU_LON)
ax.yaxis.set_major_formatter(lambda so, _: so_vn(so, 0))
ax.xaxis.grid(False)
ax.margins(y=0.18)
luu_hinh_phan_2(fig, "07-sai-so-theo-gia")

# %% [markdown]
# ### Mười tin có độ lớn sai số cao nhất
#
# Sắp xếp theo `|giá rao − giá dự đoán|` giảm dần. Bảng hiện năm biến đầu vào và hai giá theo
# tỷ đồng. Dấu gạch biểu thị ô trống trong dữ liệu gốc.

# %%
bang_tin_sai_nhieu = bang_sai_so_tin.nlargest(10, "sai_so_tuyet_doi")[bien + ["gia_rao", "gia_du_doan"]]
bang_tin_sai_nhieu = bang_tin_sai_nhieu.reset_index(drop=True)
bang_tin_sai_nhieu.index = pd.RangeIndex(1, len(bang_tin_sai_nhieu) + 1, name="Thứ tự")
display(bang_vn(bang_tin_sai_nhieu.rename(columns={
    **mh.TEN_BIEN, "land_area_m2": "Diện tích đất (m²)",
    "gia_rao": "Giá rao (tỷ đồng)", "gia_du_doan": "Giá dự đoán (tỷ đồng)",
})))

# %% [markdown]
# ## 11. Fit lại và lưu mô hình
#
# `da-danh-gia.joblib` lưu đúng mô hình đã fit trên 3.097 tin xây dựng và đã đo trên tập kiểm tra.
# Notebook demo dùng file này. `toan-bo.joblib` dùng cùng cấu hình và fit trên cả 4.425 tin.
# `thong-tin.json` lưu cấu hình, nhóm đầu vào đã gặp khi fit, số tin, phiên bản thư viện và
# thước đo kiểm tra của `da-danh-gia.joblib`.
#
# Đọc lại cả hai file, đối chiếu từng giá dự đoán trên dữ liệu đã dùng để fit và trên căn nhà
# ví dụ của notebook 06. Bảng ghi dự đoán của hai file theo tỷ đồng.

# %%
thu_muc_mo_hinh = chung.PHAN_TICH / "mo-hinh"
thu_muc_mo_hinh.mkdir(exist_ok=True)
can_nha_notebook_06 = json.loads(chung.SO_LIEU.read_text(encoding="utf-8"))["06-mo-hinh"]["can_nha_vi_du"]
nha_vi_du = pd.DataFrame([can_nha_notebook_06["nha"]])[bien]
with threadpool_limits(limits=1, user_api="blas"):
    da_fit_toan_bo = clone(cac_pipeline[ten_duoc_chon]).fit(tin[bien], mh.gia_ty(tin))

cac_file_mo_hinh = {}
gia_nha_vi_du = {}
with threadpool_limits(limits=1, user_api="blas"):
    for ten_file, mo_hinh, dau_vao_fit in (
        ("da-danh-gia.joblib", da_fit_xay_dung[ten_duoc_chon], X),
        ("toan-bo.joblib", da_fit_toan_bo, tin[bien]),
    ):
        duong_dan = thu_muc_mo_hinh / ten_file
        joblib.dump(mo_hinh, duong_dan)
        doc_lai = joblib.load(duong_dan)
        np.testing.assert_array_equal(doc_lai.predict(dau_vao_fit), mo_hinh.predict(dau_vao_fit))
        np.testing.assert_array_equal(doc_lai.predict(nha_vi_du), mo_hinh.predict(nha_vi_du))
        gia_nha_vi_du[ten_file] = float(doc_lai.predict(nha_vi_du)[0])
        bien_doi = doc_lai["bien_doi"].named_transformers_
        cac_file_mo_hinh[ten_file] = {
            "so_tin_fit": len(dau_vao_fit),
            "nhom_hop_le": {
                cot: bien_doi[vai]["one_hot"].categories_[0].tolist()
                for cot, vai in [("district", "khu_vuc"), ("house_type", "phan_loai")]
            },
        }

np.testing.assert_allclose(gia_nha_vi_du["da-danh-gia.joblib"],
                           can_nha_notebook_06["gia_du_doan_ty"]["mo_hinh_log_gia"], rtol=1e-12, atol=1e-12)
assert so_vn(gia_nha_vi_du["da-danh-gia.joblib"], 3) == "4,655"
kiem_tra_mo_hinh_chon = {
    "mo_hinh": ten_duoc_chon, "so_tin": len(kiem_tra), "thuoc_do": thuoc_do_kiem_tra,
    "khoang_tin_cay_95": khoang_tin_cay,
    "bootstrap": {"so_mau": SO_MAU_BOOTSTRAP, "hat_giong": HAT_GIONG_BOOTSTRAP},
}
chung.ghi_json(thu_muc_mo_hinh / "thong-tin.json", {
    "bien_dau_vao": bien,
    "cau_hinh": {
        **cac_cau_hinh[ten_duoc_chon], "muc_tieu": LOG_GIA, "cot_lay_log": list(mh.COT_LAY_LOG),
        "cach_dien_so": mh.CACH_DIEN_SO, "nguong_nhom_nho": mh.NGUONG_NHOM_NHO, "don_vi_du_doan": "tỷ đồng",
    },
    "cac_file": cac_file_mo_hinh,
    "kiem_tra": {"file_mo_hinh": "da-danh-gia.joblib", **kiem_tra_mo_hinh_chon},
    "phien_ban": {"python": platform.python_version(), "scikit-learn": sklearn.__version__,
                  "pandas": pd.__version__, "numpy": np.__version__},
})
display(nha_vi_du.rename(columns=mh.TEN_BIEN))
display(bang_vn(pd.DataFrame.from_dict(gia_nha_vi_du, orient="index", columns=["Giá dự đoán (tỷ đồng)"])
                .rename_axis("File mô hình"), 3))

# %% [markdown]
# ## 12. Đối chiếu với các thuật toán khác
#
# Bốn mô hình dưới đây được thêm sau khi mô hình chính đã được chọn ở mục 8 và chỉ dùng để đối chiếu.
# Mô hình chính tiếp tục được dùng cho phần dự đoán.
#
# - **KNN** dự đoán bằng trung bình của các tin gần nhất theo đặc điểm đầu vào.
# - **Cây quyết định** chia các tin theo điều kiện trên từng biến, rồi dự đoán bằng trung bình trong nhóm cuối.
# - **Random Forest** lấy trung bình dự đoán của nhiều cây, mỗi cây dùng mẫu tin và tập biến xét tại mỗi lần chia được lấy ngẫu nhiên.
# - **Gradient Boosting** thêm từng cây để điều chỉnh sai số dự đoán của các cây đã có.
#
# ### Cùng 5 biến, dạng log giá · log diện tích
#
# `GridSearchCV` thử các cấu hình trên cùng 15 lượt chia, lấy cấu hình có RMSE phần giữ ra
# trung bình thấp nhất của mỗi thuật toán. Pipeline đổi giá dự đoán về tỷ đồng trước khi tính
# sai số. Vì cấu hình được chọn và đo lại trên cùng 15 lượt, số đo của bốn thuật toán này
# có thể hơi lạc quan.
#
# Mỗi cột thước đo là trung bình của 15 lượt. Riêng ở từng lượt, sai số phần trăm là trung vị
# của sai số tuyệt đối chia cho giá rao. Chênh RMSE lấy RMSE của từng cấu hình trừ RMSE mô hình
# chính theo từng lượt. `chenh_lech` tính sai số chuẩn có hiệu chỉnh cho các lượt dùng chung tin.

# %%
TEN_CHINH = "Mô hình chính"
TEN_RF, TEN_GB = "Random Forest", "Gradient Boosting"
LUOI_THUAT_TOAN = {
    "KNN": (KNeighborsRegressor(n_jobs=1), {"n_neighbors": [5, 10, 20, 40]}),
    "Cây quyết định": (DecisionTreeRegressor(), {
        "max_depth": [5, 8, 12], "min_samples_leaf": [5, 20], "random_state": [0],
    }),
    TEN_RF: (RandomForestRegressor(n_jobs=1), {
        "n_estimators": [200], "min_samples_leaf": [1, 3], "max_features": [0.5, 1.0], "random_state": [0],
    }),
    TEN_GB: (GradientBoostingRegressor(), {
        "n_estimators": [100, 300], "learning_rate": [0.05, 0.1], "max_depth": [2, 3],
        "subsample": [0.7], "random_state": [0],
    }),
}

TIEN_TO_HOI_QUY = "hoi_quy__regressor__"
pipeline_doi_chieu = {TEN_CHINH: cac_pipeline[ten_duoc_chon]}
cau_hinh_doi_chieu = {TEN_CHINH: cac_cau_hinh[ten_duoc_chon]}
luoi_thuat_toan = {}
with joblib.parallel_backend("threading"), threadpool_limits(limits=1):
    for ten, (hoi_quy, luoi_tham_so) in LUOI_THUAT_TOAN.items():
        tim_thuat_toan = GridSearchCV(
            mh.tao_pipeline(bien, hoi_quy=hoi_quy),
            {TIEN_TO_HOI_QUY + tham_so: gia_tri for tham_so, gia_tri in luoi_tham_so.items()},
            cv=cac_luot_chia, scoring="neg_root_mean_squared_error", refit=False,
            n_jobs=1 if ten == "KNN" else 4, error_score="raise",
        ).fit(X, gia)
        ket_qua_luoi = tim_thuat_toan.cv_results_
        luoi_thuat_toan[ten] = [
            {"cau_hinh": {k.removeprefix(TIEN_TO_HOI_QUY): v for k, v in tham_so.items()}, "rmse": -diem}
            for tham_so, diem in zip(ket_qua_luoi["params"], ket_qua_luoi["mean_test_score"])
        ]
        cau_hinh_doi_chieu[ten] = luoi_thuat_toan[ten][tim_thuat_toan.best_index_]["cau_hinh"]
        pipeline_doi_chieu[ten] = clone(tim_thuat_toan.estimator).set_params(**tim_thuat_toan.best_params_)

# %%
COT_THUAT_TOAN = [*COT_DOI_CHIEU, "sai_so_phan_tram"]


def tom_tat_thuat_toan(ten, cau_hinh, ket_qua):
    """Ghi cấu hình và trung bình các thước đo qua 15 lượt chia."""
    kq_hoc, kq_giu_ra, _ = ket_qua
    return {
        "mo_hinh": ten, "cau_hinh": cau_hinh, "rmse_hoc": kq_hoc["rmse"].mean(),
        **kq_giu_ra[COT_THUAT_TOAN].mean().to_dict(),
    }


def hien_bang_thuat_toan(cac_hang):
    bang = pd.DataFrame(cac_hang).set_index("mo_hinh").rename_axis("Mô hình")
    if "cau_hinh" in bang:
        bang["cau_hinh"] = bang["cau_hinh"].map(
            lambda cau_hinh: " · ".join(f"{k}={v}" for k, v in cau_hinh.items())
        ).map(chung.so_kieu_viet)
    with pd.option_context("display.max_columns", None, "display.max_colwidth", None):
        display(bang_vn(bang.rename(columns={**TEN_COT_SO_SANH, "cau_hinh": "Cấu hình"}), 3))


bang_thuat_toan = []
with threadpool_limits(limits=1):
    for ten, pipe in pipeline_doi_chieu.items():
        ket_qua = kq_chinh if ten == TEN_CHINH else do_hai_phia(pipe, X, gia, cac_luot_chia)
        dong = tom_tat_thuat_toan(ten, cau_hinh_doi_chieu[ten], ket_qua)
        if ten != TEN_CHINH:
            np.testing.assert_allclose(dong["rmse"], min(hang["rmse"] for hang in luoi_thuat_toan[ten]),
                                       rtol=1e-12, atol=1e-12)
        dong["chenh_rmse"], dong["sai_so_chuan"] = mh.chenh_lech(ket_qua[1], kq_chinh_giu_ra)
        bang_thuat_toan.append(dong)
hien_bang_thuat_toan(bang_thuat_toan)

# %%
bang_ve = pd.DataFrame(bang_thuat_toan).sort_values("rmse", kind="stable")
fig, ax = plt.subplots(layout="constrained")
fig.get_layout_engine().set(w_pad=0.12, h_pad=0.12)
mau = [MAU if ten == TEN_CHINH else MAU_PHU for ten in bang_ve["mo_hinh"]]
nhan = ["Hồi quy tuyến tính\n(mô hình chính)" if ten == TEN_CHINH else ten for ten in bang_ve["mo_hinh"]]
thanh = ax.barh(nhan, bang_ve["rmse"], height=0.58, color=mau)
ax.bar_label(thanh, [so_vn(so) for so in bang_ve["rmse"]], padding=8, fontsize=CO_CHU_LON, color=MAU_CHU)
ax.invert_yaxis()
ax.yaxis.grid(False)
ax.margins(x=0.14)
ax.set_xlim(left=0)
ax.tick_params(labelsize=CO_CHU_LON, colors=MAU_CHU)
ax.xaxis.set_major_formatter(lambda so, _: so_vn(so, 0))
ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=7))
ax.set_title("RMSE phần giữ ra của năm mô hình cùng 5 biến", fontsize=CO_CHU_LON + 4, pad=14)
ax.set_xlabel("RMSE trung bình của 15 lượt đo (tỷ đồng)", fontsize=CO_CHU_LON)
ma_hinh_phan_3 = ["07-thuat-toan"]
chung.luu_hinh(fig, ma_hinh_phan_3[0])

# %% [markdown]
# ### Tập kiểm tra để tham khảo
#
# Fit từng mô hình trên cả 3.097 tin xây dựng với cấu hình trong bảng trên, rồi đo một lần
# trên 1.328 tin kiểm tra. Sai số phần trăm là trung vị trên các tin kiểm tra.

# %%
bang_thuat_toan_kiem_tra = []
with threadpool_limits(limits=1):
    for ten, pipe in pipeline_doi_chieu.items():
        if ten == TEN_CHINH:
            du_doan = gia_du_doan_kiem_tra
        else:
            da_fit = clone(pipe).fit(X, gia)
            du_doan = da_fit.predict(X_kiem_tra)
        ket_qua_kiem_tra = mh.tinh_sai_so(gia_kiem_tra, du_doan)
        bang_thuat_toan_kiem_tra.append({"mo_hinh": ten, **{cot: ket_qua_kiem_tra[cot] for cot in COT_THUAT_TOAN}})
display(bang_vn(pd.DataFrame(bang_thuat_toan_kiem_tra).set_index("mo_hinh")
                .rename_axis("Mô hình").rename(columns=TEN_THUOC_DO), 3))

# %% [markdown]
# ### Sai số theo nhóm diện tích đất
#
# `cross_val_predict` xáo trộn tập xây dựng rồi chia thành 5 phần bằng `KFold` với
# `random_state=0`. Mỗi tin nhận một dự đoán từ mô hình fit trên bốn phần còn lại.
# Dùng diện tích đất trong dữ liệu gốc để xếp nhóm. Mỗi khoảng gồm cận dưới và đến dưới
# cận trên. Tin trống diện tích vào một nhóm riêng. RMSE và sai số phần trăm trung vị
# được tính trên các dự đoán ngoài mẫu của từng nhóm.

# %%
MOC_DIEN_TICH = [50, 100, 200]
NHOM_DIEN_TICH_TRONG = "Trống diện tích"
nhom_dien_tich = pd.cut(
    X["land_area_m2"], [-np.inf, *MOC_DIEN_TICH, np.inf],
    labels=["Dưới 50", "50 đến dưới 100", "100 đến dưới 200", "Từ 200"], right=False,
).cat.add_categories([NHOM_DIEN_TICH_TRONG]).fillna(NHOM_DIEN_TICH_TRONG)
chia_dien_tich = KFold(n_splits=5, shuffle=True, random_state=0)
ket_qua_dien_tich = []
with threadpool_limits(limits=1):
    for ten in (TEN_CHINH, TEN_RF, TEN_GB):
        du_doan = cross_val_predict(pipeline_doi_chieu[ten], X, gia, cv=chia_dien_tich)
        do_lon_sai_so = (gia - du_doan).abs()
        bang_tung_tin = pd.DataFrame({
            "nhom_dien_tich": nhom_dien_tich,
            "sai_so_binh_phuong": do_lon_sai_so ** 2,
            "sai_so_phan_tram": 100 * do_lon_sai_so / gia,
        })
        bang_nhom = bang_tung_tin.groupby("nhom_dien_tich", observed=False).agg(
            so_tin=("sai_so_binh_phuong", "size"),
            mse=("sai_so_binh_phuong", "mean"),
            sai_so_phan_tram=("sai_so_phan_tram", "median"),
        )
        bang_nhom["rmse"] = np.sqrt(bang_nhom.pop("mse"))
        bang_nhom["mo_hinh"] = ten
        ket_qua_dien_tich.append(bang_nhom.reset_index())
bang_dien_tich = pd.concat(ket_qua_dien_tich, ignore_index=True).sort_values("nhom_dien_tich", kind="stable")
display(bang_vn(bang_dien_tich.set_index(["nhom_dien_tich", "mo_hinh"])
                .rename_axis(["Nhóm diện tích đất (m²)", "Mô hình"])[["so_tin", "rmse", "sai_so_phan_tram"]]
                .rename(columns={**TEN_THUOC_DO, "so_tin": "Số tin"}), 3))

# %% [markdown]
# ### Cùng 13 biến ứng viên
#
# Bảng riêng dùng danh sách 13 biến ứng viên từ bước chọn biến. Giữ dạng log giá · log diện tích,
# cùng 15 lượt chia và cùng cách tính các thước đo. Random Forest và Gradient Boosting
# dùng cấu hình đã chọn ở bảng 5 biến.

# %%
bien_ung_vien = json.loads(chung.SO_LIEU.read_text(encoding="utf-8"))["05-chon-bien"]["ung_vien"]
assert len(bien_ung_vien) == 13
X_ung_vien = xay_dung[bien_ung_vien]
bang_thuat_toan_13_bien = []
with threadpool_limits(limits=1):
    for ten in (TEN_CHINH, TEN_RF, TEN_GB):
        hoi_quy = clone(pipeline_doi_chieu[ten]["hoi_quy"].regressor)
        pipe = mh.tao_pipeline(bien_ung_vien, hoi_quy=hoi_quy)
        ket_qua = do_hai_phia(pipe, X_ung_vien, gia, cac_luot_chia)
        ten_hien_thi = THUONG if ten == TEN_CHINH else ten
        bang_thuat_toan_13_bien.append(tom_tat_thuat_toan(ten_hien_thi, cau_hinh_doi_chieu[ten], ket_qua))
hien_bang_thuat_toan(bang_thuat_toan_13_bien)

# %% [markdown]
# ## Ghi số liệu
#
# Lưu thông số chia, số đo, các bảng và mã hình vào khóa `07-danh-gia` trong `so-lieu.json`.

# %%
def cac_dong_json(bang):
    """Đưa ô trống về null trước khi ghi JSON."""
    return bang.astype(object).where(bang.notna(), None).to_dict(orient="records")


chung.ghi_so_lieu(
    NOTEBOOK,
    so_tin={"xay_dung": len(xay_dung)},
    bien=bien,
    chia_tap={"test_size": mh.TI_LE_KIEM_TRA, "random_state": mh.HAT_GIONG},
    chia_mot_luot={
        "test_size": TI_LE_GIU_RA,
        "random_state": CAC_HAT_GIONG,
        "tung_luot": ket_qua_hat_giong,
        "tom_tat": tom_tat_hat_giong.rename(index={"min": "nho_nhat", "median": "trung_vi", "max": "lon_nhat"})
        .to_dict(orient="index"),
    },
    kiem_tra_cheo={
        "n_splits": mh.SO_PHAN,
        "n_repeats": mh.SO_LAN_LAP,
        "random_state": chia_cheo.random_state,
        "ti_le_giu_ra_xap_xi": 1 / mh.SO_PHAN,
        "tung_luot": pd.DataFrame({
            "lan_lap": lan_lap, "phan": phan,
            "rmse_hoc": kq_chinh_hoc["rmse"], "r2_hoc": kq_chinh_hoc["r2"],
            "rmse_giu_ra": rmse_giu_ra, "r2_giu_ra": r2_giu_ra,
        }).to_dict(orient="records"),
        "rmse_giu_ra": rmse_cheo,
    },
    nguong_vo=NGUONG_VO,
    theo_bac=ket_qua_bac,
    tin_sai_nhieu_nhat=tin_sai_nhieu_nhat,
    so_sanh_nam_bien=so_sanh_nam_bien,
    so_sanh_mot_bien=so_sanh_mot_bien,
    ma_hinh=ma_hinh,
    theo_alpha=bang_alpha.to_dict(orient="records"),
    grid_search={"luoi": bang_luoi.to_dict(orient="records"), "tot_nhat_theo_bac": ridge_tot_nhat.to_dict(orient="records")},
    bang_chon_mo_hinh=bang_chon,
    mo_hinh_duoc_chon={"ten": ten_duoc_chon, **cac_cau_hinh[ten_duoc_chon]},
    kiem_tra_mo_hinh_chon=kiem_tra_mo_hinh_chon,
    doi_chieu_kiem_tra_nam_bien=doi_chieu_nam_bien,
    doi_chieu_kiem_tra_mot_bien=doi_chieu_mot_bien,
    sai_so_theo_nhom_gia={"moc_gia_ty": list(MOC_NHOM_GIA), "cac_nhom": cac_dong_json(bang_theo_gia.reset_index())},
    sai_so_theo_quan=cac_dong_json(bang_theo_quan.reset_index()),
    tin_sai_nhieu_nhat_kiem_tra=cac_dong_json(bang_tin_sai_nhieu),
    gia_nha_vi_du={"nha": nha_vi_du.iloc[0].to_dict(), "gia_du_doan_ty": gia_nha_vi_du},
    ma_hinh_phan_2=ma_hinh_phan_2,
    thuat_toan_khac={
        "luoi": luoi_thuat_toan, "bang_chinh": bang_thuat_toan, "tap_kiem_tra": bang_thuat_toan_kiem_tra,
    },
    sai_so_theo_dien_tich={
        "moc_dien_tich_m2": MOC_DIEN_TICH,
        "chia_tap": {
            "n_splits": chia_dien_tich.n_splits, "shuffle": chia_dien_tich.shuffle,
            "random_state": chia_dien_tich.random_state,
        },
        "cac_nhom": cac_dong_json(bang_dien_tich),
    },
    thuat_toan_13_bien={"bien": bien_ung_vien, "bang": bang_thuat_toan_13_bien},
    ma_hinh_phan_3=ma_hinh_phan_3,
)
print("Đã ghi", NOTEBOOK)
