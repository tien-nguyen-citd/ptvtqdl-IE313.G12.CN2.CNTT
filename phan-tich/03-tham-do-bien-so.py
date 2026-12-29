# %% [markdown]
# # 03 · Tương quan giữa biến số và giá rao bán
#
# Notebook trình bày heatmap, đồ thị tán xạ có đường hồi quy và bảng Pearson.
# Các cột, ngưỡng và phân vị dùng trong hình và bảng nằm ở ô tham số.

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from IPython.display import display
from scipy import special, stats

import chung


NOTEBOOK = "03-tham-do-bien-so"
DAU_VAO = chung.DU_LIEU / "nha-o-ban-sach.csv"
MAU, MAU_DUONG = "#0072B2", "#222222"
COT_GIA = "price_vnd"
COT_LOG_GIA = "log_gia"
COT_SO = {  # tên biến, đơn vị trục, nhãn heatmap
    "land_area_m2": ("Diện tích đất", "m²", "Diện tích đất"),
    "living_area_m2": ("Diện tích sử dụng", "m²", "Diện tích sử dụng"),
    "width_m": ("Chiều ngang", "m", "Chiều ngang"),
    "length_m": ("Chiều dài", "m", "Chiều dài"),
    "floors": ("Số tầng", "tầng", "Số tầng"),
    "bedrooms": ("Số phòng ngủ", "phòng", "Phòng ngủ"),
    "toilets": ("Số phòng vệ sinh", "phòng", "Phòng vệ sinh"),
    "n_images": ("Số ảnh", "ảnh", "Số ảnh"),
    "days_listed": ("Thời gian đăng tin", "ngày", "Thời gian đăng"),
    "dist_center_km": ("Khoảng cách tới trung tâm", "km", "Cách trung tâm"),
    "n_features": ("Số đặc điểm được ghi", "đặc điểm", "Số đặc điểm"),
}
NHAN_GIA = {COT_GIA: "Giá", COT_LOG_GIA: "Log giá"}
NHAN_HEATMAP = {cot: nhan for cot, (_, _, nhan) in COT_SO.items()} | NHAN_GIA
COT_CAT_TRUC = ("land_area_m2", "living_area_m2", "width_m", "length_m", "days_listed")
PHAN_VI_TRUC = 0.98
LE_TRUC = 0.03
LE_TRUC_DEM = 0.55
COT_RUNG = ("floors", "bedrooms", "toilets", "n_images", "n_features")
NHAN_MA_CUOI = {"bedrooms": {11: ">10"}, "toilets": {7: ">6"}}
X_JITTER = 0.12
HAT_GIONG = 42
HE_SO_TY = 1_000_000_000
NGUONG_R_GIA = 0.3
MOC_MUC_R = (0.3, 0.5, 0.8)
NHAN_MUC_R = ("Không rõ ràng", "Yếu", "Vừa", "Mạnh")

# %% [markdown]
# ## Đọc dữ liệu
#
# Ô CSV rỗng là giá trị khuyết. Mỗi cặp dùng các tin có đủ cả hai giá trị.
# `price_vnd` là giá rao bán theo đồng. `log10(price_vnd)` tính trong bộ nhớ
# để đặt hệ số của giá và log giá cạnh nhau.
#
# `bedrooms` bị chặn trên ở mã 11 (“nhiều hơn 10 phòng”) và `toilets` bị chặn
# trên ở mã 7 (“nhiều hơn 6 phòng”). Trục ghi `>10` và `>6`. Hệ số Pearson
# dùng trực tiếp hai cột mã số. Giá trị 0 của `n_features` gồm cả tin không ghi đặc điểm.

# %%
tin = pd.read_csv(
    DAU_VAO, encoding="utf-8-sig", keep_default_na=False, na_values=[""],
    usecols=[*COT_SO, COT_GIA],
)
tin[COT_LOG_GIA] = np.log10(tin[COT_GIA])
print(f"Bộ dữ liệu sạch có {len(tin)} tin.")
display(tin[list(COT_SO)].count().rename("Số tin có giá trị").rename_axis("Cột").to_frame())
ma_hinh = []


def luu_hinh(fig, ma):
    if ma in ma_hinh:
        raise ValueError(f"Trùng mã hình {ma}")
    chung.viet_so_kieu_viet(fig)
    chung.luu_hinh(fig, ma)
    ma_hinh.append(ma)

# %% [markdown]
# ## 1. Heatmap tương quan Pearson
#
# Hình hiện nửa dưới của ma trận, gồm đường chéo chính. Màu phân kỳ có tâm 0 và
# giới hạn từ −1 đến 1. Hai dòng cuối lần lượt là giá rao bán và log giá. Số tin
# của mỗi cặp được ghi vào `so-lieu.json`.

# %%
ma_tran = tin[list(NHAN_HEATMAP)].corr(method="pearson").rename(index=NHAN_HEATMAP, columns=NHAN_HEATMAP)
fig, ax = plt.subplots(layout="constrained")
ax.grid(False)
sns.heatmap(
    ma_tran, mask=np.triu(np.ones(ma_tran.shape, dtype=bool), k=1), annot=True, fmt=".2f",
    cmap="coolwarm", vmin=-1, vmax=1, center=0, linewidths=0.8,
    linecolor="white", cbar_kws={"label": "Hệ số Pearson (r)"}, ax=ax,
    xticklabels=True, yticklabels=True,
)
plt.setp(ax.get_xticklabels(), rotation=38, ha="right", rotation_mode="anchor")
ax.set(title="Tương quan giữa các biến số", xlabel="Mỗi ô dùng các tin có đủ giá trị ở cả hai cột.")
luu_hinh(fig, "03-heatmap")

# %% [markdown]
# ## 2. Đồ thị tán xạ và đường hồi quy
#
# Mỗi hình đặt một biến số trên trục hoành và giá rao bán theo tỷ đồng trên
# trục tung, kèm đường hồi quy tuyến tính. Đường hồi quy dùng toàn bộ `n` tin
# đủ hai giá trị, kể cả tin nằm ngoài khung hình.
#
# Cận trên của trục giá và của các trục trong `COT_CAT_TRUC` là phân vị `PHAN_VI_TRUC`
# của cột tương ứng. Số tin ngoài khung đếm theo giá trị gốc và tính mỗi tin một lần nếu
# tin nằm ngoài ít nhất một trục. Biến đếm được rung ngang để các điểm bớt đè lên nhau.

# %%
np.random.seed(HAT_GIONG)


def gioi_han_truc(s, phan_vi=None, bien_dem=False):
    trai = s.min()
    phai = s.max() if phan_vi is None else s.quantile(phan_vi)
    le = LE_TRUC * (phai - trai or 1)
    can_trai = max(0, trai - le) if trai >= 0 else trai - le
    if bien_dem:
        can_trai = min(can_trai, trai - LE_TRUC_DEM)
        le = max(le, LE_TRUC_DEM)
    return can_trai, phai + le if phan_vi is None else phai


khung_y = gioi_han_truc(tin[COT_GIA] / HE_SO_TY, PHAN_VI_TRUC)


def ve_regplot(cot):
    cap = tin[[cot, COT_GIA]].dropna()
    x, y = cap[cot], cap[COT_GIA] / HE_SO_TY
    rung, cat = cot in COT_RUNG, cot in COT_CAT_TRUC
    khung_x = gioi_han_truc(x, PHAN_VI_TRUC if cat else None, bien_dem=rung)
    so_ngoai = int((~(x.between(*khung_x) & y.between(*khung_y))).sum())

    fig, ax = plt.subplots(layout="constrained")
    sns.regplot(
        x=x, y=y, ax=ax, ci=None, x_jitter=X_JITTER if rung else None,
        scatter_kws={"s": 16, "alpha": 0.28, "linewidths": 0, "color": MAU},
        line_kws={"linewidth": 3, "color": MAU_DUONG, "label": f"Đường hồi quy (n = {len(cap)})"},
    )
    if rung:
        moc = np.sort(x.unique())
        ax.set_xticks(moc, [NHAN_MA_CUOI.get(cot, {}).get(v, f"{v:g}") for v in moc])

    ten, don_vi, _ = COT_SO[cot]
    ghi_chu = (f"Cắt tại P{100 * PHAN_VI_TRUC:g} trên {'cả hai trục' if cat else 'trục giá'}"
               f" · {so_ngoai} tin ngoài khung")
    if rung:
        ghi_chu += f" · điểm rung ngang tối đa ±{X_JITTER:g}"
    ax.set(
        title=f"Giá rao bán theo {ten.lower()}",
        xlabel=f"{ten} ({don_vi})\n{ghi_chu}", ylabel="Giá rao bán (tỷ đồng)",
        xlim=khung_x, ylim=khung_y,
    )
    ax.legend(loc="upper right")
    luu_hinh(fig, f"03-reg-{cot}")

# %%
ve_regplot("land_area_m2")

# %%
ve_regplot("living_area_m2")

# %%
ve_regplot("width_m")

# %%
ve_regplot("length_m")

# %%
ve_regplot("floors")

# %%
ve_regplot("bedrooms")

# %%
ve_regplot("toilets")

# %%
ve_regplot("n_images")

# %%
ve_regplot("days_listed")

# %%
ve_regplot("dist_center_km")

# %%
ve_regplot("n_features")

# %% [markdown]
# ## 3. Hệ số Pearson và p-value
#
# Mỗi hàng ghi số tin `n`, hệ số Pearson `r` và p-value hai phía từ
# `stats.pearsonr`. Các cặp với giá và log giá nằm ở hai hàng liền nhau.
# Bảng xếp biến theo `|r|` với giá giảm dần.
#
# Cột ngưỡng của giá kiểm tra `|r| > 0,3`. Mức của giá và log giá dựa trên
# `|r|`. Các khoảng từ 0 đến dưới 0,3, từ 0,3 đến dưới 0,5, từ 0,5 đến dưới
# 0,8 và từ 0,8 đến 1 lần lượt có nhãn “Không rõ ràng”, “Yếu”, “Vừa” và “Mạnh”.
# P-value hiển thị theo dạng khoa học. Với số dương nhỏ hơn miền biểu diễn
# của `float`, phần đuôi của phân phối được tính trên thang log và lưu bằng
# hệ số nhân với lũy thừa của 10.

# %%
def ghi_p_value(r, n, p):
    if p != 0 or abs(r) == 1:
        return {"p_value": p}

    # p hai phía = I_(1-r²)((n-2)/2, 1/2). Tách lũy thừa ra để tính log.
    a = (n - 2) / 2
    x = 1 - r**2
    log_p = (
        a * np.log1p(-r**2) - np.log(a) - special.betaln(a, 0.5)
        + np.log(special.hyp2f1(a, 0.5, a + 1, x))
    )
    log_10_p = log_p / np.log(10)
    so_mu = int(np.floor(log_10_p))
    he_so = float(10 ** (log_10_p - so_mu))
    p = float(f"{he_so}e{so_mu}")
    if p > 0:
        return {"p_value": p}
    return {"p_value": None, "p_value_khoa_hoc": {"he_so": he_so, "so_mu": so_mu}}


def xet_bien_so(cot, muc_tieu):
    cap = tin[[cot, muc_tieu]].dropna()
    r, p = stats.pearsonr(cap[cot], cap[muc_tieu])
    muc = NHAN_MUC_R[np.searchsorted(MOC_MUC_R, abs(r), side="right")]
    dong = {"n": len(cap), "r": float(r), "muc": muc, **ghi_p_value(r, len(cap), p)}
    if muc_tieu == COT_GIA:
        dong["vuot_nguong"] = bool(abs(r) > NGUONG_R_GIA)
    return dong


tuong_quan = {cot: {muc_tieu: xet_bien_so(cot, muc_tieu) for muc_tieu in NHAN_GIA} for cot in COT_SO}


def hien_p_value(dong):
    if "p_value_khoa_hoc" in dong:
        p = dong["p_value_khoa_hoc"]
        return f"{p['he_so']:.6g}e{p['so_mu']}"
    return f"{dong['p_value']:.6e}"


nhan_nguong = f"|r| > {NGUONG_R_GIA:g}".replace(".", ",")
display(pd.DataFrame({
    (cot, nhan): {
        "n": dong["n"], "r": f"{dong['r']:.4f}", "p-value": hien_p_value(dong), "Mức": dong["muc"],
        nhan_nguong: {True: "Có", False: "Không", None: "—"}[dong.get("vuot_nguong")],
    }
    for cot in sorted(COT_SO, key=lambda cot: -abs(tuong_quan[cot][COT_GIA]["r"]))
    for muc_tieu, nhan in NHAN_GIA.items()
    for dong in [tuong_quan[cot][muc_tieu]]
}).T.rename_axis(["Cột", "Đại lượng"]))

# %% [markdown]
# ## Ghi số liệu
#
# Khóa `03-tham-do-bien-so` trong `so-lieu.json` lưu số tin, ma trận số tin của
# heatmap, kết quả Pearson của từng biến với giá và log giá, cùng danh sách mã hình.
# Khi p-value dương nằm ngoài miền biểu diễn của `float`, `p_value` là `null` và
# `p_value_khoa_hoc` lưu hệ số và số mũ ở dạng số.

# %%
co_gia_tri = tin[list(NHAN_HEATMAP)].notna().astype(int)
chung.ghi_so_lieu(
    NOTEBOOK,
    so_tin=len(tin),
    so_tin_heatmap=(co_gia_tri.T @ co_gia_tri).to_dict(orient="index"),
    tuong_quan=tuong_quan,
    ma_hinh=ma_hinh,
)
