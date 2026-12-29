# %% [markdown]
# # 06 · Xây dựng mô hình dự đoán giá rao bán
#
# Notebook 05 đã chọn cấu hình bằng kiểm tra chéo: mô hình học log giá, diện tích đất lấy log,
# 5 biến đầu vào, bậc 1. Notebook này dùng cấu hình đó để xây công thức dự đoán giá:
#
# 1. Lấy dữ liệu và 5 biến đầu vào.
# 2. Hồi quy đơn biến theo diện tích đất.
# 3. Hồi quy đa biến, làm thủ công từng bước rồi ráp bằng Pipeline.
# 4. Đổi hệ số thành phần trăm và số lần.
# 5. Hồi quy đa thức bậc 2 và bậc 3.
# 6. Lập bảng các mô hình đã xây.
# 7. Dự đoán giá một căn nhà ví dụ.
# 8. Vẽ regression plot, residual plot và distribution plot.
# 9. Ghi số liệu.
#
# Mọi sai số và mọi hình trong notebook tính trên **chính các tin đã dùng để fit**. Sai số trên tin
# mà mô hình chưa thấy nằm ở notebook 05 (kiểm tra chéo) và notebook đánh giá (tập kiểm tra).

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from IPython.display import Markdown, display
from matplotlib.ticker import MultipleLocator
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import chung
import mo_hinh as mh


NOTEBOOK = "06-mo-hinh"
GIA, LOG_GIA = mh.COT_GIA, mh.COT_LOG_GIA
BIEN_DON = "land_area_m2"  # biến của mô hình đơn biến
CAC_BAC = (1, 2, 3)        # bậc của các mô hình nhiều biến
TANG_DIEN_TICH = 1.1       # diện tích tăng 10% khi đọc hệ số
MAU, MAU_PHU, MAU_CHU, MAU_HAI = "#0072B2", "#9FB8C8", "#222222", "#D55E00"
CO_CHU_LON = 20            # cỡ chữ của các hình ít nhãn
ma_hinh = []


def so_vn(so, le=2):
    """Viết số với dấu phẩy thập phân và dấu chấm hàng nghìn."""
    return f"{so:,.{le}f}".translate(str.maketrans(",.", ".,")).replace("-", "−")


def phan_tram_doi(ti_so, le=1):
    """Đổi tỉ số hai giá thành phần trăm thay đổi có dấu, ví dụ 1,05 thành +5,0%."""
    phan_tram = (ti_so - 1) * 100
    return ("+" if phan_tram >= 0 else "") + so_vn(phan_tram, le) + "%"


def bang_vn(bang, le=2):
    """Viết mọi số thực trong bảng theo so_vn, giữ nguyên số nguyên và chữ."""
    return bang.map(lambda o: so_vn(o, le) if isinstance(o, float) else o)


def luu_hinh(fig, ma):
    chung.luu_hinh(fig, ma)
    ma_hinh.append(ma)

# %% [markdown]
# ## 1. Dữ liệu và biến đầu vào
#
# Chia bộ dữ liệu sạch bằng `chia_tap`, cùng cách chia với notebook 05. Notebook chỉ giữ tập xây dựng.
# Tập kiểm tra được bỏ khỏi bộ nhớ ngay, để không có con số nào ở đây chịu ảnh hưởng của nó.

# %%
xay_dung, kiem_tra = mh.chia_tap(mh.doc_du_lieu())
del kiem_tra  # không dùng tới trong notebook này
gia = mh.gia_ty(xay_dung)
SO_TIN = len(xay_dung)
print("Tập xây dựng:", xay_dung.shape[0], "dòng,", xay_dung.shape[1], "cột")

bien = mh.bien_da_chon()
mh.kiem_ro_ri(bien)  # báo lỗi nếu có cột tính từ giá
X = xay_dung[bien]
print("Bảng đầu vào X:", X.shape, "· Biến mục tiêu:", gia.shape)

# %% [markdown]
# Bảng dưới ghi vai trò, tỉ lệ ô trống và cách xử lý của từng biến. Hồi quy tuyến tính chỉ nhận số và không
# nhận ô trống, nên mọi biến phải qua bước xử lý trước khi fit.
#
# Giá trị 11 của `bedrooms` nghĩa là “nhiều hơn 10 phòng”. Giá trị này được dùng trực tiếp như số 11.

# %%
CACH_XU_LY = {
    "land_area_m2": "Điền trung vị, lấy log10, chuẩn hóa",
    "floors": "Điền trung vị, chuẩn hóa",
    "bedrooms": "Điền trung vị, chuẩn hóa",
    "house_type": "One-hot, bỏ một nhóm",
    "district": f"One-hot, bỏ một nhóm, gom nhóm dưới {mh.NGUONG_NHOM_NHO} tin",
}
with pd.option_context("display.max_colwidth", None):
    display(pd.DataFrame({
        "Tên": [mh.TEN_BIEN[cot] for cot in bien],
        "Vai trò": [mh.TEN_VAI_TRO[mh.vai_tro(cot)] for cot in bien],
        "Ô trống": X.isna().sum().to_numpy(),
        "Tỉ lệ trống": [so_vn(ti_le * 100, 1) + "%" for ti_le in X.isna().mean()],
        "Cách xử lý": [CACH_XU_LY[cot] for cot in bien],
    }, index=pd.Index(bien, name="Biến")))
print("Số tin có bedrooms = 11:", (X["bedrooms"] == 11).sum())

# %% [markdown]
# Quận, huyện có dưới `NGUONG_NHOM_NHO` tin được gom vào một nhóm chung, vì vài tin không đủ để ước lượng một
# hệ số riêng. Ô dưới đếm số tin từng quận, huyện trong tập xây dựng và liệt kê các quận, huyện bị gom.

# %%
so_tin_quan = X["district"].value_counts()
so_tin_loai = X["house_type"].value_counts()
quan_bi_gom = so_tin_quan[so_tin_quan < mh.NGUONG_NHOM_NHO]
print("Số tin:", ", ".join(f"{ten} {n}" for ten, n in so_tin_quan.items()))
print(f"Quận, huyện có dưới {mh.NGUONG_NHOM_NHO} tin bị gom:", ", ".join(quan_bi_gom.index) or "không có")
print(f"Ít tin nhất: {so_tin_quan.index[-1]}, {so_tin_quan.iloc[-1]} tin")

# %% [markdown]
# Các phần sau dùng chung một căn nhà ví dụ để thử công thức. Căn nhà này do code lấy từ tập xây dựng:
# trung vị của biến số và nhóm nhiều tin nhất của biến phân loại.

# %%
nha = pd.DataFrame([{
    "land_area_m2": X["land_area_m2"].median(),
    "district": so_tin_quan.index[0],
    "house_type": so_tin_loai.index[0],
    "floors": X["floors"].median(),
    "bedrooms": X["bedrooms"].median(),
}])[bien]
display(nha.rename(columns=mh.TEN_BIEN))

# %% [markdown]
# ## 2. Hồi quy tuyến tính đơn biến
#
# Mô hình đơn biến dùng một biến là diện tích đất. Bước này cho thấy `fit` tìm ra hệ số nào và `predict` dùng
# hệ số đó ra sao, trước khi thêm biến. Đầu vào là 1 cột, ô trống điền bằng trung vị của cột. Biến giữ đơn
# vị m², không chuẩn hóa, để đọc thẳng được hệ số.
#
# ### 2.1. Giá theo diện tích
#
# Công thức: `ŷ = b0 + b1·x`, với `x` là diện tích đất (m²) và `ŷ` là giá dự đoán (tỷ đồng).
# `b1` là số tỷ đồng giá dự đoán đổi khi diện tích tăng 1 m².

# %%
trung_vi_dt = X[BIEN_DON].median()
x_don = X[[BIEN_DON]].fillna(trung_vi_dt)  # hai cặp ngoặc vuông để x_don là bảng, vì fit cần dữ liệu hai chiều
print(f"Điền {X[BIEN_DON].isna().sum()} ô trống bằng trung vị {so_vn(trung_vi_dt, 0)} m²")
print("x:", x_don.shape, "· y:", gia.shape)

m_gia = LinearRegression().fit(x_don, gia)
b0, b1 = float(m_gia.intercept_), float(m_gia.coef_[0])
display(Markdown(f"**Giá (tỷ đồng) = {so_vn(b0, 4)} + {so_vn(b1, 4)} × diện tích (m²)**".replace("+ −", "− ")))

# %%
nha_dt = nha[[BIEN_DON]]
dien_tich = nha[BIEN_DON].iloc[0]
gia_predict = m_gia.predict(nha_dt)[0]
gia_viet_tay = b0 + b1 * dien_tich
print(f"Căn nhà {so_vn(dien_tich, 0)} m²")
print(f"predict:            {so_vn(gia_predict, 4)} tỷ đồng")
print(f"Công thức viết tay: {so_vn(gia_viet_tay, 4)} tỷ đồng")
assert np.isclose(gia_predict, gia_viet_tay)

# %% [markdown]
# ### 2.2. Log giá theo log diện tích
#
# Fit đường thẳng trên thang log, với giá tính bằng đồng:
#
# ```
# log10(giá) = c0 + b · log10(diện tích)
# ```
#
# Lấy lũy thừa cơ số 10 của hai vế thì được công thức trên thang giá:
#
# ```
# giá = a · diện tích^b,   a = 10^c0
# ```
#
# `a` được chia cho 1 tỷ để kết quả ra tỷ đồng. `b` là số mũ: diện tích gấp `k` lần thì giá dự đoán gấp `k^b` lần.

# %%
m_log = LinearRegression().fit(np.log10(x_don), mh.sang_log(gia))
c0, so_mu_don = float(m_log.intercept_), float(m_log.coef_[0])
a = 10 ** c0 / mh.HE_SO_TY
print(f"c0 = {so_vn(c0, 4)} · b = {so_vn(so_mu_don, 4)}")
display(Markdown(f"**Giá (tỷ đồng) = {so_vn(a, 4)} × diện tích (m²)^{so_vn(so_mu_don, 4)}**"))

gia_predict = mh.tu_log(m_log.predict(np.log10(nha_dt)))[0]  # predict ra log giá, đổi ngược về tỷ đồng
gia_viet_tay = a * dien_tich ** so_mu_don
print(f"Căn nhà {so_vn(dien_tich, 0)} m²")
print(f"predict:            {so_vn(gia_predict, 4)} tỷ đồng")
print(f"Công thức viết tay: {so_vn(gia_viet_tay, 4)} tỷ đồng")
assert np.isclose(gia_predict, gia_viet_tay)

# %% [markdown]
# ## 3. Hồi quy tuyến tính đa biến, làm thủ công
#
# Hồi quy đa biến có dạng `ŷ = b0 + b1·x1 + b2·x2 + …`, mỗi cột đầu vào có một hệ số riêng.
# Phần này làm từng bước cho cấu hình đã chọn, với `ŷ` là log10 của giá. Mỗi bước in kích thước
# trước và sau. Số dòng không đổi ở mọi bước, vì ô trống được điền chứ không bỏ tin.
#
# ### 3.1. Điền ô trống
#
# `LinearRegression` báo lỗi khi gặp ô trống. Ô trống của ba biến số được điền bằng trung vị của cột. Hai biến phân
# loại không có ô trống nên bước này không đổi gì ở chúng.

# %%
BIEN_SO = ["land_area_m2", "floors", "bedrooms"]
dien_so = SimpleImputer(strategy="median")
X_so = dien_so.fit_transform(X[BIEN_SO])
print("Biến số:", X[BIEN_SO].shape, "->", X_so.shape)
print("Ô trống:", X[BIEN_SO].isna().sum().sum(), "->", np.isnan(X_so).sum())
print("Trung vị đã học:", dict(zip(BIEN_SO, dien_so.statistics_.tolist())))
assert X[["house_type", "district"]].notna().all(axis=None)

# %% [markdown]
# ### 3.2. Lấy log diện tích
#
# Thay cột diện tích đất bằng log10 của nó. Số tầng và số phòng ngủ giữ nguyên.

# %%
X_log = X_so.copy()
X_log[:, 0] = np.log10(X_so[:, 0])  # cột 0 là land_area_m2
print("Biến số:", X_so.shape, "->", X_log.shape)
print(f"Diện tích của tin đầu tiên: {so_vn(X_so[0, 0], 1)} m² -> {so_vn(X_log[0, 0], 4)}")

# %% [markdown]
# ### 3.3. Chuẩn hóa biến số
#
# Z-score đưa mỗi cột về trung bình 0 và độ lệch chuẩn 1: `z = (x − trung bình) / độ lệch chuẩn`.
# Các cột khi đó có cùng độ lớn, giúp phép tính ổn định khi nâng lên bậc 2 và bậc 3 ở phần 5.

# %%
chuan_hoa = StandardScaler()
X_chuan = chuan_hoa.fit_transform(X_log)
print("Biến số:", X_log.shape, "->", X_chuan.shape)
display(bang_vn(pd.DataFrame({
    "Trung bình trước": X_log.mean(axis=0), "Độ lệch chuẩn trước": X_log.std(axis=0),
    "Trung bình sau": np.abs(X_chuan.mean(axis=0)).round(6), "Độ lệch chuẩn sau": X_chuan.std(axis=0),
}, index=["log10(land_area_m2)", "floors", "bedrooms"]), 4))

# %% [markdown]
# ### 3.4. Mã hóa one-hot
#
# Mỗi nhóm thành một cột 0/1. Một nhóm bị bỏ, vì cột đó suy ra được từ các cột còn lại, nên `k` nhóm cho
# `k − 1` cột. `drop="first"` bỏ nhóm đứng đầu theo thứ tự chữ. `min_frequency` gom các quận, huyện dưới ngưỡng số tin.

# %%
ma_hoa_loai = OneHotEncoder(drop="first", sparse_output=False)
X_loai = ma_hoa_loai.fit_transform(X[["house_type"]])
print("house_type:", X[["house_type"]].shape, "->", X_loai.shape, "· nhóm bị bỏ:", ma_hoa_loai.categories_[0][0])

ma_hoa_quan = OneHotEncoder(drop="first", min_frequency=mh.NGUONG_NHOM_NHO,
                            handle_unknown="infrequent_if_exist", sparse_output=False)
X_quan = ma_hoa_quan.fit_transform(X[["district"]])
print("district:  ", X[["district"]].shape, "->", X_quan.shape, "· nhóm bị bỏ:", ma_hoa_quan.categories_[0][0])
nhom_gom = ma_hoa_quan.infrequent_categories_[0]
print("Quận, huyện bị gom:", "không có" if nhom_gom is None else list(nhom_gom))

# %% [markdown]
# ### 3.5. Ghép và fit
#
# Ghép ba phần theo chiều ngang rồi fit trên log giá. Mô hình có một hệ số cho mỗi cột và một hệ số chặn.

# %%
X_ghep = np.hstack([X_chuan, X_loai, X_quan])
print(f"Ghép {X_chuan.shape} + {X_loai.shape} + {X_quan.shape} -> {X_ghep.shape}")

m_da_bien = LinearRegression().fit(X_ghep, mh.sang_log(gia))
gia_thu_cong = mh.tu_log(m_da_bien.predict(X_ghep))
print("Số hệ số:", len(m_da_bien.coef_), "· hệ số chặn:", so_vn(m_da_bien.intercept_, 4))

# %% [markdown]
# ### 3.6. Dự đoán cho căn nhà ví dụ
#
# Căn nhà cần dự đoán phải qua đúng các bước trên bằng `transform`, để dùng lại trung vị, trung bình, độ lệch chuẩn
# và danh sách nhóm đã học từ tập xây dựng. `fit_transform` sẽ học lại các giá trị đó từ một căn nhà duy nhất:
# trung bình bằng chính căn nhà, nên mọi biến số thành 0.

# %%
nha_so = dien_so.transform(nha[BIEN_SO])
nha_so[:, 0] = np.log10(nha_so[:, 0])
nha_ghep = np.hstack([
    chuan_hoa.transform(nha_so),
    ma_hoa_loai.transform(nha[["house_type"]]),
    ma_hoa_quan.transform(nha[["district"]]),
])
nha_thu_cong = mh.tu_log(m_da_bien.predict(nha_ghep))
print("Căn nhà ví dụ:", nha.shape, "->", nha_ghep.shape)
print(f"Giá dự đoán: {so_vn(nha_thu_cong[0], 4)} tỷ đồng")

# %% [markdown]
# ### 3.7. Làm lại bằng Pipeline
#
# `tao_pipeline` ráp mọi bước trên thành một đối tượng. `fit` và `predict` nhận thẳng bảng gốc 5 cột, và
# `predict` trả về giá theo tỷ đồng. Ô dưới so hai cách bằng `np.allclose`, vì số thực có thể lệch nhau ở các chữ số cuối.

# %%
pipe = mh.tao_pipeline(bien).fit(X, gia)
display(pipe)

hoi_quy = mh.lay_hoi_quy(pipe)
khop = {
    "Giá dự đoán của mọi tin": np.allclose(gia_thu_cong, pipe.predict(X)),
    "Giá dự đoán của căn nhà ví dụ": np.allclose(nha_thu_cong, pipe.predict(nha)),
    "Hệ số": np.allclose(m_da_bien.coef_, hoi_quy.coef_),
    "Hệ số chặn": np.allclose(m_da_bien.intercept_, hoi_quy.intercept_),
}
display(pd.Series(khop).map({True: "Khớp", False: "Lệch"}).rename("Thủ công so với Pipeline").to_frame())
assert all(khop.values())

# %% [markdown]
# ## 4. Đọc hệ số thành phần trăm
#
# Hệ số của mô hình đang ở thang log và theo độ lệch chuẩn, chưa đọc được bằng đơn vị quen thuộc. Phần này đổi
# từng hệ số thành phần trăm hoặc số lần. Đầu vào là các hệ số vừa fit, đầu ra là một con số cho mỗi biến số và mỗi nhóm.
#
# ### 4.1. Phép đổi
#
# Mô hình là phép **cộng** trên thang log:
#
# ```
# log10(giá) = b0 + b_dt · z_dt + b_tầng · z_tầng + b_pn · z_pn + b_loại + b_quận
# ```
#
# `10^(u + v) = 10^u · 10^v`, nên trên thang giá đó là phép **nhân**:
#
# ```
# giá = 10^b0 · 10^(b_dt · z_dt) · 10^(b_tầng · z_tầng) · 10^(b_pn · z_pn) · 10^b_loại · 10^b_quận
# ```
#
# Đổi một biến và giữ nguyên các biến khác thì mọi thừa số khác triệt tiêu, còn lại tỉ số giữa hai giá.
#
# **Biến số đã chuẩn hóa.** `z = (x − trung bình) / s`, với `s` là độ lệch chuẩn. Khi `x` tăng 1 thì `z` chỉ tăng
# `1/s`, nên hệ số theo đơn vị gốc là `b / s`.
#
# | Thay đổi | Giá dự đoán gấp |
# |---|---|
# | Thêm một tầng, thêm một phòng ngủ | `10^(b / s)` lần |
# | Diện tích gấp `k` lần | `k^(b / s)` lần, vì `x` là log10 của diện tích |
# | Đổi từ quận mốc sang quận Q | `10^(b_Q − b_mốc)` lần |
#
# Tỉ số 1,05 nghĩa là giá gấp 1,05 lần, tức tăng 5%. Tỉ số 0,9 nghĩa là giảm 10%.
#
# Mọi con số ở phần này là khi **các biến khác trong mô hình giữ nguyên**, và tính trên **giá rao bán**.

# %% [markdown]
# ### 4.2. Diện tích đất, số tầng, số phòng ngủ
#
# Chia hệ số cho độ lệch chuẩn, rồi áp dụng bảng trên.

# %%
he_so_so = pd.Series(m_da_bien.coef_[:3], index=BIEN_SO)
do_lech_chuan = pd.Series(chuan_hoa.scale_, index=BIEN_SO)
he_so_goc = he_so_so / do_lech_chuan
display(bang_vn(pd.DataFrame({
    "Hệ số b": he_so_so, "Độ lệch chuẩn s": do_lech_chuan, "b / s": he_so_goc,
}).rename(index={"land_area_m2": "log10(land_area_m2)"}), 4))

so_mu = float(he_so_goc["land_area_m2"])
ti_so_bien_so = {
    "Diện tích đất tăng 10%": float(TANG_DIEN_TICH ** so_mu),
    "Diện tích đất gấp đôi": float(2 ** so_mu),
    "Thêm một tầng": float(10 ** he_so_goc["floors"]),
    "Thêm một phòng ngủ": float(10 ** he_so_goc["bedrooms"]),
}
print("Số mũ của diện tích đất:", so_vn(so_mu, 4))
display(pd.DataFrame({
    "Giá dự đoán gấp (lần)": [so_vn(t, 4) for t in ti_so_bien_so.values()],
    "Giá dự đoán đổi": [phan_tram_doi(t) for t in ti_so_bien_so.values()],
}, index=pd.Index(ti_so_bien_so, name="Thay đổi")))

# %% [markdown]
# Hình vẽ phần trăm giá dự đoán đổi trong ba trường hợp. Mỗi thanh đổi một biến, các biến khác giữ nguyên.

# %%
ba_thay_doi = ["Diện tích đất tăng 10%", "Thêm một tầng", "Thêm một phòng ngủ"]
phan_tram = [(ti_so_bien_so[ten] - 1) * 100 for ten in ba_thay_doi]
fig, ax = plt.subplots(layout="constrained")
thanh = ax.barh(ba_thay_doi, phan_tram, height=0.55, color=MAU)
ax.bar_label(thanh, [phan_tram_doi(ti_so_bien_so[ten]) for ten in ba_thay_doi], padding=8, fontsize=CO_CHU_LON + 4)
ax.axvline(0, color=MAU_CHU, linewidth=1.2)
ax.invert_yaxis()
ax.yaxis.grid(False)
ax.margins(x=0.14)
ax.tick_params(labelsize=CO_CHU_LON)
ax.xaxis.set_major_formatter(lambda gia_tri, _: so_vn(gia_tri, 0) + "%")
ax.set_title("Giá dự đoán đổi bao nhiêu phần trăm khi đổi một biến", fontsize=CO_CHU_LON + 4, pad=14)
ax.set_xlabel("Phần trăm giá đổi · các biến khác giữ nguyên", fontsize=CO_CHU_LON)
luu_hinh(fig, "06-he-so-bien-so")

# %% [markdown]
# ### 4.3. Quận, huyện
#
# `OneHotEncoder` bỏ quận đứng đầu theo thứ tự chữ. Để dễ đọc, bảng dưới tính lại theo quận mốc là quận có nhiều tin
# nhất trong tập xây dựng. Hiệu `b_Q − b_mốc` không phụ thuộc vào việc bỏ nhóm nào khi mã hóa.
#
# Tỉ số 1,5 nghĩa là cùng căn nhà (cùng diện tích, loại hình, số tầng, số phòng ngủ) thì giá dự đoán ở quận đó
# gấp 1,5 lần ở quận mốc. Số tin ghi cạnh tên cho biết hệ số được ước lượng từ bao nhiêu tin.

# %%
def ti_so_voi_nhom_moc(ma_hoa, he_so, so_tin_nhom):
    """Giá dự đoán của từng nhóm gấp mấy lần nhóm nhiều tin nhất, xếp từ cao xuống thấp."""
    cac_nhom = pd.DataFrame({ma_hoa.feature_names_in_[0]: ma_hoa.categories_[0]})
    # Mỗi nhóm thành một dòng 0/1, nhân với hệ số ra b của nhóm. Nhóm bị bỏ là dòng toàn số 0 nên b = 0.
    b_nhom = pd.Series(ma_hoa.transform(cac_nhom) @ he_so, index=ma_hoa.categories_[0])
    moc = so_tin_nhom.index[0]
    bang = pd.DataFrame({"so_tin": so_tin_nhom, "ti_so": 10 ** (b_nhom - b_nhom[moc])})
    return moc, bang.sort_values("ti_so", ascending=False)


def hien_bang_ti_so(bang, ten_nhom):
    display(pd.DataFrame({
        "Số tin": bang["so_tin"],
        "Gấp nhóm mốc (lần)": bang["ti_so"].map(so_vn),
        "Chênh so với nhóm mốc": bang["ti_so"].map(phan_tram_doi),
    }).rename_axis(ten_nhom))


so_cot_loai = X_loai.shape[1]
he_so_loai, he_so_quan = m_da_bien.coef_[3:3 + so_cot_loai], m_da_bien.coef_[3 + so_cot_loai:]

quan_moc, bang_quan = ti_so_voi_nhom_moc(ma_hoa_quan, he_so_quan, so_tin_quan)
print(f"Quận mốc: {quan_moc}, {so_tin_quan[quan_moc]} tin")
hien_bang_ti_so(bang_quan, "Quận, huyện")

# %%
def ve_ti_so(bang, moc, tieu_de, ten_moc, co_chu):
    """Cột ngang đã sắp xếp. Nhóm mốc màu nhạt, nét đứt là mức 1 lần."""
    fig, ax = plt.subplots(layout="constrained")
    nhan = [f"{ten} ({so_vn(n, 0)} tin)" for ten, n in bang["so_tin"].items()]
    thanh = ax.barh(nhan, bang["ti_so"], height=0.72, color=[MAU_PHU if ten == moc else MAU for ten in bang.index])
    ax.bar_label(thanh, [so_vn(t) + (" (mốc)" if ten == moc else "") for ten, t in bang["ti_so"].items()],
                 padding=6, fontsize=co_chu)
    ax.axvline(1, color=MAU_CHU, linewidth=1.5, linestyle="--")
    ax.invert_yaxis()
    ax.yaxis.grid(False)
    ax.margins(x=0.1, y=0.015)
    ax.tick_params(labelsize=co_chu)
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    ax.xaxis.set_major_formatter(lambda gia_tri, _: so_vn(gia_tri, 1))
    ax.set_title(tieu_de, fontsize=co_chu + 5, pad=12)
    ax.set_xlabel(f"Số lần so với {ten_moc} · các biến khác giữ nguyên", fontsize=co_chu)
    return fig


luu_hinh(ve_ti_so(bang_quan, quan_moc, f"Cùng căn nhà, giá dự đoán gấp mấy lần {quan_moc}", quan_moc, 16),
         "06-he-so-quan")

# %% [markdown]
# ### 4.4. Loại hình nhà
#
# Cách tính như quận, huyện, với nhóm mốc là loại hình có nhiều tin nhất trong tập xây dựng.

# %%
loai_moc, bang_loai = ti_so_voi_nhom_moc(ma_hoa_loai, he_so_loai, so_tin_loai)
print(f"Nhóm mốc: {loai_moc}, {so_tin_loai[loai_moc]} tin")
hien_bang_ti_so(bang_loai, "Loại hình nhà")
luu_hinh(ve_ti_so(bang_loai, loai_moc, f"Giá dự đoán gấp mấy lần “{loai_moc}”", f"“{loai_moc}”", CO_CHU_LON),
         "06-he-so-loai-nha")

# %% [markdown]
# ### 4.5. Kiểm phép đổi bằng `predict`
#
# Lấy căn nhà ví dụ, đổi đúng một thông tin rồi gọi `predict` cho căn trước và căn sau. Tỉ số hai giá phải bằng
# tỉ số đọc từ hệ số. Ô dưới thử với bốn thay đổi của biến số, mọi quận, huyện và mọi loại hình nhà, rồi in một số dòng.

# %%
tang_dt, gap_doi = dien_tich * TANG_DIEN_TICH, dien_tich * 2
can_kiem = [  # thay đổi, cột bị đổi, giá trị mới, tỉ số đọc từ hệ số
    ("Diện tích đất tăng 10%", "land_area_m2", tang_dt, ti_so_bien_so["Diện tích đất tăng 10%"]),
    ("Diện tích đất gấp đôi", "land_area_m2", gap_doi, ti_so_bien_so["Diện tích đất gấp đôi"]),
    ("Thêm một tầng", "floors", nha["floors"].iloc[0] + 1, ti_so_bien_so["Thêm một tầng"]),
    ("Thêm một phòng ngủ", "bedrooms", nha["bedrooms"].iloc[0] + 1, ti_so_bien_so["Thêm một phòng ngủ"]),
    *((f"Đổi sang {ten}", "district", ten, t) for ten, t in bang_quan["ti_so"].items() if ten != quan_moc),
    *((f"Đổi sang {ten}", "house_type", ten, t) for ten, t in bang_loai["ti_so"].items() if ten != loai_moc),
]
gia_truoc = float(pipe.predict(nha)[0])
cac_dong = []
for thay_doi, cot, gia_tri, ti_so in can_kiem:
    gia_sau = float(pipe.predict(nha.assign(**{cot: gia_tri}))[0])
    cac_dong.append({
        "Thay đổi": thay_doi, "Giá trước (tỷ đồng)": gia_truoc, "Giá sau (tỷ đồng)": gia_sau,
        "Tỉ số từ predict": gia_sau / gia_truoc, "Tỉ số từ hệ số": ti_so,
        "Khớp": bool(np.isclose(gia_sau / gia_truoc, ti_so)),
    })
bang_kiem = pd.DataFrame(cac_dong).set_index("Thay đổi")
display(bang_vn(bang_kiem.iloc[[0, 1, 2, 3, 4, len(bang_quan) + 2, len(bang_quan) + 3]], 4))
print(f"Số phép kiểm khớp: {bang_kiem['Khớp'].sum()} / {len(bang_kiem)}")
assert bang_kiem["Khớp"].all()

# %% [markdown]
# ## 5. Hồi quy đa thức
#
# Hồi quy đa thức thêm lũy thừa và tích của các biến số làm cột mới, rồi vẫn fit bằng `LinearRegression`. Ví dụ bậc 2
# của `x1`, `x2` gồm `x1, x2, x1², x1·x2, x2²`. Phép biến đổi chỉ áp dụng cho ba biến số, đặt sau bước chuẩn hóa.
# Cột one-hot giữ nguyên. Bậc là tham số `bac` của `tao_pipeline`, 5 biến đầu vào không đổi.
#
# Mỗi bậc được fit ở hai dạng: “giá · diện tích” dùng giá và diện tích gốc, “log giá · log diện tích” lấy log cả hai.
#
# `rank_` là hạng của ma trận đầu vào, tức số cột độc lập với nhau. Hạng thấp hơn số cột nghĩa là có cột suy ra được
# từ cột khác, khi đó hệ số không xác định duy nhất.

# %%
DANG = {"Giá · diện tích": (GIA, ()), "Log giá · log diện tích": (LOG_GIA, mh.COT_LAY_LOG)}
DANG_GIA, DANG_LOG = DANG
TEN_BAC = {1: "Đa biến, bậc 1", 2: "Đa thức bậc 2", 3: "Đa thức bậc 3"}

mo_hinh = {
    (bac, dang): mh.tao_pipeline(bien, muc_tieu, bac=bac, cot_lay_log=cot_log).fit(X, gia)
    for bac in CAC_BAC for dang, (muc_tieu, cot_log) in DANG.items()
}
cac_dong = []
for (bac, dang), pipe_bac in mo_hinh.items():
    hoi_quy = mh.lay_hoi_quy(pipe_bac)
    so_cot_so = pipe_bac["bien_doi"].named_transformers_["so"]["da_thuc"].n_output_features_
    cac_dong.append({
        "Mô hình": TEN_BAC[bac], "Dạng": dang, "Biến đầu vào": X.shape[1],
        "Cột số trước": len(BIEN_SO), "Cột số sau": so_cot_so, "Cột one-hot": len(hoi_quy.coef_) - so_cot_so,
        "Tổng số cột": len(hoi_quy.coef_), "Hạng": int(hoi_quy.rank_),
    })
bang_cot = pd.DataFrame(cac_dong).set_index(["Mô hình", "Dạng"])
display(bang_cot)
print("Số mô hình có hạng thấp hơn số cột:", (bang_cot["Hạng"] < bang_cot["Tổng số cột"]).sum(), "/", len(bang_cot))
bac_2 = mo_hinh[2, DANG_LOG]["bien_doi"].named_transformers_["so"]["da_thuc"]
print("Các cột số ở bậc 2:", ", ".join(bac_2.get_feature_names_out(["log_dt", "tang", "pn"])))

# %% [markdown]
# ## 6. Bảng các mô hình đã xây, sai số trên chính tập xây dựng
#
# Các thước đo so giá rao bán `y` với giá dự đoán `ŷ`, đều sau khi đổi về tỷ đồng:
#
# - **MSE**: trung bình của `(y − ŷ)²`, đơn vị (tỷ đồng)².
# - **RMSE**: căn bậc hai của MSE, tỷ đồng.
# - **MAE**: trung bình của `|y − ŷ|`, tỷ đồng.
# - **R²**: `1 − MSE của mô hình / MSE của đường trung bình`.
# - **Sai số %**: trung vị của `|y − ŷ| / y`.
# - **Dự đoán âm**: số tin có giá dự đoán dưới 0.
#
# Các số này tính trên các tin **đã dùng để fit**, nên không cho biết sai số với một tin mới. Sai số trên tin chưa thấy
# nằm ở notebook 05 và notebook đánh giá.
#
# Mô hình đơn biến nằm ở bảng riêng vì dùng tập biến khác.

# %%
mo_hinh_don = {
    dang: mh.tao_pipeline([BIEN_DON], muc_tieu, cot_lay_log=cot_log).fit(X, gia)
    for dang, (muc_tieu, cot_log) in DANG.items()
}
# Chuẩn hóa không làm đổi giá dự đoán của hồi quy tuyến tính, nên phải khớp với phần 2.
assert np.allclose(mo_hinh_don[DANG_GIA].predict(X), m_gia.predict(x_don))
assert np.allclose(mo_hinh_don[DANG_LOG].predict(X), mh.tu_log(m_log.predict(np.log10(x_don))))


def do_tren_tap_xay_dung(pipe_do):
    hoi_quy = mh.lay_hoi_quy(pipe_do)
    return {"so_cot": len(hoi_quy.coef_), "hang": int(hoi_quy.rank_), **mh.tinh_sai_so(gia, pipe_do.predict(X))}


TEN_COT = {
    "so_cot": "Số cột", "hang": "Hạng", "mse": "MSE", "rmse": "RMSE", "mae": "MAE", "r2": "R²",
    "sai_so_phan_tram": "Sai số %", "so_du_doan_am": "Dự đoán âm",
}
thuoc_do_don = {dang: do_tren_tap_xay_dung(p) for dang, p in mo_hinh_don.items()}
thuoc_do = {khoa: do_tren_tap_xay_dung(p) for khoa, p in mo_hinh.items()}

display(Markdown(f"**Đơn biến, chỉ diện tích đất · tính trên chính {so_vn(SO_TIN, 0)} tin của tập xây dựng**"))
bang_don = pd.DataFrame(thuoc_do_don.values(), index=pd.Index(thuoc_do_don, name="Dạng"))
display(bang_vn(bang_don.rename(columns=TEN_COT), 3))

display(Markdown(f"**Cùng {len(bien)} biến đầu vào · tính trên chính {so_vn(SO_TIN, 0)} tin của tập xây dựng**"))
ten_dong = pd.MultiIndex.from_tuples([(TEN_BAC[bac], dang) for bac, dang in thuoc_do], names=["Mô hình", "Dạng"])
display(bang_vn(pd.DataFrame(thuoc_do.values(), index=ten_dong).rename(columns=TEN_COT), 3))

# %% [markdown]
# ## 7. Căn nhà ví dụ
#
# So giá dự đoán cho căn nhà ví dụ ở phần 1 giữa mô hình học giá và mô hình học log giá, cùng bậc 1, cùng 5 biến.

# %%
TEN_HAI_MO_HINH = {DANG_GIA: "Mô hình giá", DANG_LOG: "Mô hình log giá"}
gia_nha = {dang: float(mo_hinh[1, dang].predict(nha)[0]) for dang in DANG}
display(nha.rename(columns=mh.TEN_BIEN))
display(bang_vn(pd.DataFrame({"Giá dự đoán (tỷ đồng)": gia_nha.values()}, index=TEN_HAI_MO_HINH.values())))

# %% [markdown]
# Giữ nguyên căn nhà và cho diện tích đất chạy từ phân vị 1% tới phân vị 99% của tập xây dựng, rồi vẽ giá dự đoán của
# hai mô hình. Chấm tròn là căn nhà ví dụ với diện tích trung vị.

# %%
dt_thap, dt_cao = X["land_area_m2"].quantile([0.01, 0.99])
day_dt = np.linspace(dt_thap, dt_cao, 300)
nhieu_nha = pd.concat([nha] * len(day_dt), ignore_index=True).assign(land_area_m2=day_dt)
gia_theo_dt = {dang: mo_hinh[1, dang].predict(nhieu_nha) for dang in DANG}

fig, ax = plt.subplots(layout="constrained")
for dang, mau, net in ((DANG_LOG, MAU, "-"), (DANG_GIA, MAU_HAI, "--")):
    ax.plot(day_dt, gia_theo_dt[dang], color=mau, linestyle=net, linewidth=4, label=TEN_HAI_MO_HINH[dang])
    ax.scatter(dien_tich, gia_nha[dang], s=170, color=mau, edgecolor="white", linewidth=1.5, zorder=3)
ax.tick_params(labelsize=CO_CHU_LON)
ax.set_xlim(0, None)
ax.set_ylim(min(0, min(day.min() for day in gia_theo_dt.values())), None)
ax.xaxis.set_major_formatter(lambda gia_tri, _: so_vn(gia_tri, 0))
ax.yaxis.set_major_locator(MultipleLocator(5))
ax.yaxis.set_major_formatter(lambda gia_tri, _: so_vn(gia_tri, 0))
ax.set_title("Giá dự đoán của căn nhà ví dụ theo diện tích đất", fontsize=CO_CHU_LON + 4, pad=14)
ax.set_ylabel("Giá dự đoán (tỷ đồng)", fontsize=CO_CHU_LON)
ax.set_xlabel(f"Diện tích đất (m²), từ {so_vn(dt_thap, 0)} tới {so_vn(dt_cao, 0)} m²", fontsize=CO_CHU_LON)
fig.supxlabel(
    f"{nha['house_type'].iloc[0]} · {nha['district'].iloc[0]} · {so_vn(nha['floors'].iloc[0], 0)} tầng · "
    f"{so_vn(nha['bedrooms'].iloc[0], 0)} phòng ngủ · Chấm tròn: {so_vn(dien_tich, 0)} m²", fontsize=16,
)
ax.legend(fontsize=CO_CHU_LON, loc="upper left")
luu_hinh(fig, "06-gia-theo-dien-tich")

# %% [markdown]
# ## 8. Đánh giá bằng hình
#
# Ba loại hình vẽ trên các tin của tập xây dựng, giá dự đoán đã đổi về tỷ đồng.
#
# Giá và diện tích có đuôi dài nên một số trục bị cắt ở phân vị, ví dụ P99 là giá trị mà 99% số tin nằm dưới. Mỗi hình
# bị cắt ghi vị trí cắt và số tin ngoài khung. Tin ngoài khung vẫn nằm trong phép fit và mọi thước đo.

# %%
PHAN_VI_TREN = 0.99               # cận trên của trục diện tích, trục giá và trục giá dự đoán
PHAN_VI_PHAN_DU = (0.005, 0.995)  # hai cận của trục phần dư
BE_RONG_LAM_TRON = 0.5            # tỷ đồng, độ rộng làm trơn của hai đường trong distribution plot
dt_ve = x_don[BIEN_DON].to_numpy()
gia_that = gia.to_numpy()
CAC_MO_HINH_VE = {  # hậu tố mã hình: (tên, bậc, dạng)
    "da-bien-gia": ("đa biến, giá", 1, DANG_GIA),
    "da-bien-log-gia": ("đa biến, log giá", 1, DANG_LOG),
    "bac-2-log-gia": ("bậc 2, log giá", 2, DANG_LOG),
    "bac-3-log-gia": ("bậc 3, log giá", 3, DANG_LOG),
}
du_doan = {ma: mo_hinh[bac, dang].predict(X) for ma, (_, bac, dang) in CAC_MO_HINH_VE.items()}
KIEU_DIEM = {"s": 24, "alpha": 0.3, "color": MAU, "linewidths": 0}


def phan_vi(p):
    return "P" + f"{100 * p:g}".replace(".", ",")


def dem_ngoai(khung_x, khung_y, x, y):
    trong = (x >= khung_x[0]) & (x <= khung_x[1]) & (y >= khung_y[0]) & (y <= khung_y[1])
    return int((~trong).sum())


def dat_chu_thich(ax, tieu_de):
    """Tiêu đề và chú thích đặt trên khung hình để không che dữ liệu."""
    ax.set_title(tieu_de, pad=44)
    chu_thich = ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncols=2, frameon=False, markerscale=2)
    for ky_hieu in chu_thich.legend_handles:
        ky_hieu.set_alpha(1)


def truc_so(truc, le=0):
    truc.set_major_formatter(lambda gia_tri, _: so_vn(gia_tri, le))

# %% [markdown]
# ### 8.1. Regression plot của hai mô hình đơn biến
#
# Mỗi điểm là một tin, đường là công thức ở phần 2. Hình thứ hai vẽ theo log10 của hai đại lượng, nhãn trục ghi lại bằng
# m² và tỷ đồng, nên khoảng cách giữa hai vạch thể hiện số lần chứ không phải số đơn vị.
# Tin trống diện tích nằm ở giá trị trung vị đã điền.

# %%
khung_dt = (0, np.quantile(dt_ve, PHAN_VI_TREN))
khung_gia_don = (0, np.quantile(gia_that, PHAN_VI_TREN))
NHAN_DIEM = f"Tin rao bán (n = {so_vn(SO_TIN, 0)})"

fig, ax = plt.subplots(layout="constrained")
sns.regplot(x=dt_ve, y=gia_that, ci=None, ax=ax, label=NHAN_DIEM, scatter_kws=KIEU_DIEM,
            line_kws={"color": MAU_HAI, "linewidth": 3.5, "label": "Đường hồi quy đơn biến"})
x_duong, y_duong = ax.lines[0].get_data()
assert np.allclose(y_duong, b0 + b1 * x_duong)  # đường seaborn vẽ trùng công thức ở phần 2
ax.set(
    xlim=khung_dt, ylim=khung_gia_don, ylabel="Giá rao bán (tỷ đồng)",
    xlabel=f"Diện tích đất (m²)\nHai trục cắt tại {phan_vi(PHAN_VI_TREN)}: {so_vn(khung_dt[1], 0)} m² và "
           f"{so_vn(khung_gia_don[1], 1)} tỷ đồng · {dem_ngoai(khung_dt, khung_gia_don, dt_ve, gia_that)} tin ngoài khung",
)
truc_so(ax.xaxis)
truc_so(ax.yaxis)
dat_chu_thich(ax, "Giá rao bán theo diện tích đất")
luu_hinh(fig, "06-reg-don-bien-gia")

# %%
fig, ax = plt.subplots(layout="constrained")
sns.regplot(x=np.log10(dt_ve), y=np.log10(gia_that), ci=None, ax=ax, label=NHAN_DIEM, scatter_kws=KIEU_DIEM,
            line_kws={"color": MAU_HAI, "linewidth": 3.5, "label": "Đường hồi quy đơn biến"})
x_duong, y_duong = ax.lines[0].get_data()
assert np.allclose(y_duong, np.log10(a) + so_mu_don * x_duong)
moc_dt, moc_gia = [10, 20, 50, 100, 200, 500, 1000], [0.5, 1, 2, 5, 10, 20, 50, 100]
ax.set_xticks(np.log10(moc_dt), [so_vn(m, 0) for m in moc_dt])
ax.set_yticks(np.log10(moc_gia), [f"{m:g}".replace(".", ",") for m in moc_gia])
ax.set(xlabel="Diện tích đất (m²), thang log", ylabel="Giá rao bán (tỷ đồng), thang log")
dat_chu_thich(ax, "Log giá rao bán theo log diện tích đất")
luu_hinh(fig, "06-reg-don-bien-log-gia")

# %% [markdown]
# ### 8.2. Residual plot
#
# Phần dư là `y − ŷ`, tức giá rao bán trừ giá dự đoán. Điểm nằm trên đường 0 là tin có giá rao bán cao hơn giá dự đoán.
# Mô hình đơn biến đặt diện tích ở trục ngang. Mô hình nhiều biến không có một `x` duy nhất nên trục ngang là giá dự đoán.
#
# Năm hình theo tỷ đồng dùng chung trục dọc. Bốn hình của mô hình nhiều biến dùng chung cả trục ngang.

# %%
phan_du_don = gia_that - m_gia.predict(x_don)
phan_du = {ma: gia_that - gia_dd for ma, gia_dd in du_doan.items()}
moi_du_doan = np.concatenate(list(du_doan.values()))
khung_du_doan = (moi_du_doan.min() - 1, np.quantile(moi_du_doan, PHAN_VI_TREN))
khung_phan_du = tuple(np.quantile(np.concatenate([phan_du_don, *phan_du.values()]), PHAN_VI_PHAN_DU))


def ve_residual(x, y, khung_x, nhan_x, tieu_de):
    fig, ax = plt.subplots(layout="constrained")
    ax.scatter(x, y, label=NHAN_DIEM, **KIEU_DIEM)
    ax.axhline(0, color=MAU_HAI, linewidth=2.5, linestyle="--", label="Phần dư bằng 0")
    ax.set(
        xlim=khung_x, ylim=khung_phan_du, ylabel="Phần dư y − ŷ (tỷ đồng)",
        xlabel=f"{nhan_x}\nTrục ngang cắt tại {so_vn(khung_x[1], 0)}, trục dọc cắt tại {so_vn(khung_phan_du[0], 1)} và "
               f"{so_vn(khung_phan_du[1], 1)} · {dem_ngoai(khung_x, khung_phan_du, x, y)} tin ngoài khung",
    )
    truc_so(ax.xaxis)
    truc_so(ax.yaxis)
    dat_chu_thich(ax, tieu_de)
    return fig


luu_hinh(ve_residual(dt_ve, phan_du_don, khung_dt, "Diện tích đất (m²)", "Phần dư của mô hình đơn biến, giá"),
         "06-residual-don-bien-gia")
for ma, (ten, _, _) in CAC_MO_HINH_VE.items():
    luu_hinh(ve_residual(du_doan[ma], phan_du[ma], khung_du_doan, "Giá dự đoán ŷ (tỷ đồng)",
                         f"Phần dư của mô hình {ten}"),
             f"06-residual-{ma}")

# %% [markdown]
# Hình dưới vẽ phần dư của mô hình đa biến log giá trên thang log, là thang mà mô hình được fit:
# `log10(y) − log10(ŷ)`. Giá trị 0,3 nghĩa là giá rao bán gấp `10^0,3 ≈ 2` lần giá dự đoán, −0,3 nghĩa là bằng một nửa.
# Trục ngang là giá dự đoán trên thang log. Không cắt trục.

# %%
log_du_doan = np.log10(du_doan["da-bien-log-gia"])
phan_du_log = np.log10(gia_that) - log_du_doan
fig, ax = plt.subplots(layout="constrained")
ax.scatter(log_du_doan, phan_du_log, label=NHAN_DIEM, **KIEU_DIEM)
ax.axhline(0, color=MAU_HAI, linewidth=2.5, linestyle="--", label="Phần dư bằng 0")
ax.set_xticks(np.log10(moc_gia), [f"{m:g}".replace(".", ",") for m in moc_gia])
truc_so(ax.yaxis, 1)
ax.set(xlabel="Giá dự đoán ŷ (tỷ đồng), thang log", ylabel="Phần dư log10(y) − log10(ŷ)")
dat_chu_thich(ax, "Phần dư của mô hình đa biến, log giá, trên thang log")
luu_hinh(fig, "06-residual-da-bien-log-gia-thang-log")

# %% [markdown]
# ### 8.3. Distribution plot
#
# Mỗi hình có hai đường mật độ, một của giá rao bán và một của giá dự đoán trên cùng các tin. Đường cao ở mức giá nào thì
# nhiều tin có giá quanh mức đó. Hai đường dùng chung độ rộng làm trơn `BE_RONG_LAM_TRON`. Vì được làm trơn, mỗi đường
# kéo dài quá giá trị nhỏ nhất của dữ liệu tối đa ba lần độ rộng này. Bốn hình dùng chung một khung trục.

# %%
khung_gia = (moi_du_doan.min() - 1, np.quantile(gia_that, PHAN_VI_TREN))


def ve_mat_do(ax, day, mau, net, nhan):
    # seaborn nhận độ rộng làm trơn theo tỉ lệ với độ lệch chuẩn của dãy
    sns.kdeplot(x=day, bw_method=BE_RONG_LAM_TRON / np.std(day, ddof=1), clip=khung_gia, gridsize=600,
                color=mau, linestyle=net, linewidth=3.5, label=nhan, ax=ax)


cac_hinh = {}
for ma, (ten, _, _) in CAC_MO_HINH_VE.items():
    fig, ax = plt.subplots(layout="constrained")
    ve_mat_do(ax, gia_that, MAU, "-", "Giá rao bán (thực tế)")
    ve_mat_do(ax, du_doan[ma], MAU_HAI, "--", "Giá dự đoán")
    ax.set(
        xlim=khung_gia, ylabel="Mật độ",
        xlabel=f"Giá (tỷ đồng)\nTrục ngang cắt tại {so_vn(khung_gia[1], 1)} · Ngoài khung: "
               f"{(gia_that > khung_gia[1]).sum()} giá thực tế, {(du_doan[ma] > khung_gia[1]).sum()} giá dự đoán",
    )
    truc_so(ax.xaxis)
    truc_so(ax.yaxis, 2)
    dat_chu_thich(ax, f"Phân phối giá thực tế và giá dự đoán, mô hình {ten}")
    cac_hinh[ma] = fig
dinh = max(fig.axes[0].get_ylim()[1] for fig in cac_hinh.values())
for ma, fig in cac_hinh.items():
    fig.axes[0].set_ylim(0, dinh)
    luu_hinh(fig, f"06-phan-phoi-{ma}")

# %% [markdown]
# ## 9. Ghi số liệu
#
# Khóa `06-mo-hinh` trong `so-lieu.json` lưu công thức, hệ số, các tỉ số ở phần 4, thước đo trên tập xây dựng, căn nhà ví dụ
# và mã hình. Hệ số của mô hình đa biến tính theo log10 của giá bằng đồng, biến số đã chuẩn hóa.

# %%
def bang_nhom_json(bang):
    return [{"ten": ten, "so_tin": int(n), "gap_nhom_moc": float(t)}
            for ten, n, t in zip(bang.index, bang["so_tin"], bang["ti_so"])]


chung.ghi_so_lieu(
    NOTEBOOK,
    so_tin_xay_dung=SO_TIN,
    bien_dau_vao=bien,
    quan_bi_gom=quan_bi_gom.index.tolist(),
    don_bien={
        "bien": BIEN_DON,
        "gia": {"cong_thuc": "gia_ty = b0 + b1 * dien_tich", "b0": b0, "b1": b1},
        "log_gia": {"cong_thuc": "gia_ty = a * dien_tich ** b", "a": a, "b": so_mu_don, "he_so_chan_log10_dong": c0},
    },
    da_bien_log_gia={
        "he_so_chan": float(m_da_bien.intercept_),
        "he_so_bien_so_chuan_hoa": he_so_so.to_dict(),
        "trung_binh": dict(zip(BIEN_SO, chuan_hoa.mean_.tolist())),
        "do_lech_chuan": do_lech_chuan.to_dict(),
        "nhom_bi_bo_khi_ma_hoa": {
            "house_type": ma_hoa_loai.categories_[0][0], "district": ma_hoa_quan.categories_[0][0],
        },
        "he_so_one_hot": dict(zip(
            [*ma_hoa_loai.get_feature_names_out(), *ma_hoa_quan.get_feature_names_out()],
            [*he_so_loai.tolist(), *he_so_quan.tolist()],
        )),
    },
    doc_he_so={
        "so_mu_dien_tich": so_mu,
        "bien_so": [{"thay_doi": ten, "gia_gap": t, "phan_tram": (t - 1) * 100} for ten, t in ti_so_bien_so.items()],
        "quan_moc": quan_moc,
        "quan": bang_nhom_json(bang_quan),
        "loai_nha_moc": loai_moc,
        "loai_nha": bang_nhom_json(bang_loai),
    },
    thuoc_do_tren_tap_xay_dung={
        "don_bien": [{"dang": dang, **dong} for dang, dong in thuoc_do_don.items()],
        "nam_bien": [{"bac": bac, "dang": dang, **dong} for (bac, dang), dong in thuoc_do.items()],
    },
    can_nha_vi_du={
        "nha": nha.iloc[0].to_dict(),
        "gia_du_doan_ty": {"mo_hinh_gia": gia_nha[DANG_GIA], "mo_hinh_log_gia": gia_nha[DANG_LOG]},
        "khoang_dien_tich_ve": [float(dt_thap), float(dt_cao)],
    },
    ma_hinh=ma_hinh,
)
print("Đã ghi", NOTEBOOK, "·", len(ma_hinh), "hình")
