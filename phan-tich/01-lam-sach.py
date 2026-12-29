# %% [markdown]
# # 01 · Làm sạch dữ liệu nhà ở bán tại TP.HCM
#
# Đọc `nha-o-ban-thu-du.csv` và ghi `nha-o-ban-sach.csv` theo lược đồ thu thập.
# Các bước đi theo thứ tự chọn phạm vi, sửa giá trị, rồi mới bỏ tin, để bước bỏ
# trùng và bước áp ngưỡng làm việc trên giá trị đã sửa. Mỗi bước ghi số tin trước,
# sau, bị bỏ và bị sửa.

# %%
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from IPython.display import display

import chung

sys.path.append(str(chung.DO_AN / "thu-thap"))
from dung_bang import feature_columns, header


NOTEBOOK = "01-lam-sach"
DAU_VAO = chung.DU_LIEU / "nha-o-ban-thu-du.csv"
DAU_RA = chung.DU_LIEU / "nha-o-ban-sach.csv"
FILE_DEM = chung.DU_LIEU / "dem-buoc-lam-sach.json"

PHAM_VI = "HCM"                        # mã thành phố được giữ lại
TI_SO_KICH_THUOC = (0.5, 2.0)          # khoảng chấp nhận của ngang × dài / diện tích đất
DUNG_SAI_CHIEU_DAI = 0.5               # diện tích lệch chiều dài không quá mức này thì coi là ghi nhầm
CANH_NHO_NHAT = 1.5                    # mét, cạnh nhà ngắn hơn mức này thì để trống
SO_TANG_MIN, SO_TANG_MAX = 1, 12       # ngoài khoảng này thì để trống số tầng
DIEN_TICH_SU_DUNG_MIN = 10             # m², nhỏ hơn thì để trống
GIA_MIN, GIA_MAX = 500_000_000, 100_000_000_000
DIEN_TICH_MIN, DIEN_TICH_MAX = 10, 1_000
KHUNG_TOA_DO = (8.50, 11.70, 106.10, 108.00)  # vĩ độ nam, vĩ độ bắc, kinh độ tây, kinh độ đông
SO_VI_DU = 5

KHOA_TRUNG = ["ward", "street", "price_vnd", "land_area_m2", "bedrooms"]
COT_VI_DU = ["list_id", "district", "house_type", "price_vnd",
             "land_area_m2", "living_area_m2", "width_m", "length_m", "floors"]
COT_PHAN_LOAI = ["city", "district", "ward", "ward_new", "street", "house_type",
                 "legal_status", "furnishing", "direction", "is_main_street", "features",
                 "project_name", "is_broker", "has_video", "ad_type"]

# %% [markdown]
# ## Đọc dữ liệu và kiểm tra lược đồ
#
# Đọc UTF-8 có BOM. Giữ giá trị CSV dưới dạng văn bản khi không cần tính toán.
# Thứ tự cột lấy từ `COLUMNS` và phần cột `feat_*` của script dựng bảng.

# %%
bang_tra = json.loads((chung.DU_LIEU / "bang-tra-nhan.json").read_text(encoding="utf-8"))
ten_cot = header(feature_columns(bang_tra))
tin = pd.read_csv(DAU_VAO, encoding="utf-8-sig", dtype="string",
                  keep_default_na=False, na_values=[""])
if tin.columns.tolist() != ten_cot:
    raise ValueError("Tên hoặc thứ tự cột đầu vào khác lược đồ dựng bảng.")
SO_TIN_DAU_VAO = len(tin)
cac_buoc = []


def doc_so(cot):
    return pd.to_numeric(cot.str.strip().replace("", pd.NA))


def ghi_buoc(ten, truoc, sau, dong_sua=(), **chi_tiet):
    dem = {"so_tin_truoc": len(truoc), "so_tin_sau": len(sau),
           "so_tin_bi_bo": len(truoc) - len(sau), "so_tin_bi_sua": len(dong_sua)}
    cac_buoc.append({"ma": f"{len(cac_buoc) + 1:02d}", "ten_buoc": ten, **dem, **chi_tiet})
    display(pd.DataFrame([dem], index=[ten]).rename(columns={
        "so_tin_truoc": "Trước", "so_tin_sau": "Sau", "so_tin_bi_bo": "Bị bỏ", "so_tin_bi_sua": "Bị sửa",
    }))


print(f"Đầu vào gồm {SO_TIN_DAU_VAO} tin, {len(ten_cot)} cột.")

# %% [markdown]
# ## Bước 1 · Giữ các tin tại TP.HCM
#
# Dữ liệu thu về gồm TP.HCM và Hà Nội. Phân tích chỉ xét TP.HCM. Bảng dưới đặt cạnh nhau
# số tin và tỉ lệ ô trống của các cột mô tả căn nhà ở hai nơi.

# %%
thanh_pho = tin["city"].str.strip().str.upper()
COT_SO_SANH = ["land_area_m2", "bedrooms", "toilets", "floors", "width_m", "length_m",
               "living_area_m2", "legal_status"]
so_sanh = tin[COT_SO_SANH].isna().groupby(thanh_pho).mean().T.mul(100).round(1)
display(so_sanh.rename(columns={ma: f"{ma} (% trống)" for ma in so_sanh}).rename_axis("Cột"))
display(thanh_pho.value_counts().rename("Số tin").to_frame())

truoc = tin
tin = truoc.loc[thanh_pho.eq(PHAM_VI)]
ghi_buoc("Giữ các tin tại TP.HCM", truoc, tin)

# %% [markdown]
# ## Bước 2 · Bỏ tin mang cờ giá không hợp lệ
#
# Bỏ các tin có `is_price_not_valid` bằng 1.

# %%
truoc = tin
tin = truoc.loc[~doc_so(truoc["is_price_not_valid"]).eq(1).fillna(False)]
ghi_buoc("Bỏ tin mang cờ giá không hợp lệ", truoc, tin)

# %% [markdown]
# ## Bước 3 · Thống nhất cách ghi giá trị phân loại
#
# So nhãn theo Unicode NFC, khoảng trắng và hoa thường, giữ dấu tiếng Việt.
# Khi so khớp, coi `Hướng` ở cột `direction` và `Đường` ở cột `street` là
# tiền tố tùy chọn. Tên đường bị lặp chữ như “Đường Đường số 2” được rút về một
# chữ “Đường”. Trong `features`, so danh sách đặc điểm theo các mục ngăn bằng dấu
# chấm phẩy, bỏ qua thứ tự ghi mục.
#
# Chọn cách ghi sạch phổ biến nhất trong mỗi nhóm. Nếu đồng hạng, chọn theo
# thứ tự chuỗi Unicode. Ô chỉ chứa khoảng trắng được để trống. In từng giá trị
# cũ, giá trị thay thế và số tin tương ứng.

# %%
def nhan_sach(nhan):
    return " ".join(unicodedata.normalize("NFC", nhan).split())


def chuan_khoang_trang(cot, nhan):
    if cot == "features":
        return "; ".join(nhan_sach(muc) for muc in nhan.split(";"))
    nhan = nhan_sach(nhan)
    if cot == "street":
        return re.sub(r"^(đường )(?:đường )+", r"\1", nhan, flags=re.IGNORECASE)
    return nhan


def khoa_nhan(cot, nhan):
    nhan = nhan.casefold()
    if cot == "direction":
        return nhan.removeprefix("hướng ")
    if cot == "street":
        return nhan.removeprefix("đường ")
    if cot == "features":
        return tuple(sorted(muc.strip() for muc in nhan.split(";")))
    return nhan


def lap_bang_thay_the(cot, du_lieu):
    nhom = defaultdict(dict)
    for goc, dem in du_lieu.value_counts().items():
        sach = chuan_khoang_trang(cot, goc)
        nhom[khoa_nhan(cot, sach)][goc] = (sach, int(dem))

    thay_the, chi_tiet = {}, []
    for nhan_cung_nhom in nhom.values():
        tan_so = Counter()
        for sach, dem in nhan_cung_nhom.values():
            tan_so[sach] += dem
        nhan_chuan = min(tan_so, key=lambda nhan: (-tan_so[nhan], nhan))
        for goc, (_, dem) in nhan_cung_nhom.items():
            if goc != nhan_chuan:
                thay_the[goc] = nhan_chuan or pd.NA
                chi_tiet.append({"tu": goc, "thanh": nhan_chuan or None, "so_tin": dem})
    chi_tiet.sort(key=lambda doi: (doi["thanh"] or "", doi["tu"]))
    return thay_the, chi_tiet


truoc = tin
tin = truoc.copy()
da_sua = pd.Series(False, index=tin.index)
gop_nhan = {}
for cot in COT_PHAN_LOAI:
    thay_the, chi_tiet = lap_bang_thay_the(cot, tin[cot])
    if thay_the:
        da_sua |= tin[cot].isin(thay_the)
        tin[cot] = tin[cot].replace(thay_the)
        gop_nhan[cot] = chi_tiet
        print(f"{cot} có {len(chi_tiet)} cách ghi được thay thế:")
        for doi in chi_tiet:
            goc = json.dumps(doi["tu"], ensure_ascii=False)
            dich = json.dumps(doi["thanh"], ensure_ascii=False) if doi["thanh"] else "ô trống"
            print(f"  {goc} → {dich} ({doi['so_tin']} tin)")
    else:
        print(f"{cot} không có giá trị cần gộp.")
ghi_buoc("Thống nhất cách ghi giá trị phân loại", truoc, tin, tin.index[da_sua], gia_tri_da_gop=gop_nhan)

# %% [markdown]
# ## Bước 4 · Kiểm tra kích thước bằng các cột của chính tin đó
#
# Diện tích đất, chiều ngang và chiều dài của một tin phải khớp nhau. Bảng đầu cho thấy
# phân phối của tỉ số ngang × dài / diện tích đất. Giá không tham gia vào các quy tắc sau:
#
# 1. **Điền diện tích đất bằng ngang × dài** khi ô diện tích trống, hoặc khi diện tích trùng
#    chiều dài mà tin không ghi diện tích sử dụng. Trường hợp thứ hai là chiều dài bị ghi vào
#    ô diện tích, ví dụ ngang 5 m, dài 16 m, diện tích 16 m².
# 2. **Để trống ngang và dài** khi tỉ số vẫn nằm ngoài `TI_SO_KICH_THUOC`. Nhóm này gồm các
#    giá trị thiếu dấu thập phân, ví dụ ngang 463 m với đất 111,7 m².
# 3. **Để trống cạnh ngắn hơn `CANH_NHO_NHAT`**, kể cả khi cạnh còn lại suy ra từ diện tích đất
#    ngắn hơn mức này.
# 4. **Để trống số tầng** ngoài khoảng từ `SO_TANG_MIN` đến `SO_TANG_MAX`.
# 5. **Để trống diện tích sử dụng** nhỏ hơn `DIEN_TICH_SU_DUNG_MIN`, hoặc lớn hơn diện tích đất
#    nhân `SO_TANG_MAX`.
#
# Bước này chỉ sửa hoặc để trống ô sai, không bỏ tin.

# %%
truoc = tin
tin = truoc.copy()
so = pd.DataFrame({cot: doc_so(tin[cot]).astype("Float64").astype(float) for cot in
                   ("land_area_m2", "living_area_m2", "width_m", "length_m", "floors")})
ti_so = so["width_m"] * so["length_m"] / so["land_area_m2"]
display(ti_so.describe(percentiles=[0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]).round(3)
        .rename("Ngang × dài / diện tích đất").to_frame())

dem_quy_tac = {}
da_sua = pd.Series(False, index=tin.index)


def sua_o(ten, dong, cot, gia_tri=np.nan):
    """Ghi giá trị mới vào các ô được chọn, đếm số tin và in vài ví dụ trước khi sửa."""
    global da_sua
    dem_quy_tac[ten] = int(dong.sum())
    print(f"{ten}: {dong.sum()} tin.")
    if dong.any():
        display(tin.loc[dong, COT_VI_DU].head(SO_VI_DU))
    so.loc[dong, cot] = gia_tri
    da_sua |= dong


ngang_x_dai = (so["width_m"] * so["length_m"]).round(2)
hop_le = so["width_m"].ge(CANH_NHO_NHAT) & so["length_m"].ge(CANH_NHO_NHAT)
sua_o("Điền diện tích đất còn trống bằng ngang × dài",
      so["land_area_m2"].isna() & hop_le, "land_area_m2", ngang_x_dai)
ghi_nham = (
    (so["land_area_m2"] - so["length_m"]).abs().le(DUNG_SAI_CHIEU_DAI)
    & (ngang_x_dai / so["land_area_m2"]).gt(TI_SO_KICH_THUOC[1]) & so["living_area_m2"].isna()
)
sua_o("Thay diện tích đất ghi nhầm bằng chiều dài", ghi_nham, "land_area_m2", ngang_x_dai)

ti_so = so["width_m"] * so["length_m"] / so["land_area_m2"]
sua_o("Để trống ngang và dài mâu thuẫn với diện tích đất",
      ti_so.notna() & ~ti_so.between(*TI_SO_KICH_THUOC), ["width_m", "length_m"])
for cot, ten in (("width_m", "ngang"), ("length_m", "dài")):
    canh_kia = so["land_area_m2"] / so[cot]
    sua_o(f"Để trống chiều {ten} không hợp lý", so[cot].lt(CANH_NHO_NHAT) | canh_kia.lt(CANH_NHO_NHAT), cot)
sua_o("Để trống số tầng ngoài khoảng",
      so["floors"].notna() & ~so["floors"].between(SO_TANG_MIN, SO_TANG_MAX), "floors")
sua_o("Để trống diện tích sử dụng không hợp lý",
      so["living_area_m2"].lt(DIEN_TICH_SU_DUNG_MIN)
      | so["living_area_m2"].gt(so["land_area_m2"] * SO_TANG_MAX), "living_area_m2")

# Chỉ ghi lại các ô đã đổi, ô khác giữ nguyên cách ghi gốc.
for cot in so:
    cu = doc_so(tin[cot]).astype("Float64").astype(float)
    doi = ~((cu == so[cot]) | (cu.isna() & so[cot].isna()))
    tin.loc[doi, cot] = [pd.NA if np.isnan(v) else f"{v:g}" for v in so.loc[doi, cot]]

# Giá trên mỗi mét vuông tính lại cho các tin có diện tích đất mới.
doi_dien_tich = ghi_nham | (doc_so(truoc["land_area_m2"]).isna() & so["land_area_m2"].notna())
gia_m2 = doc_so(tin["price_vnd"]).astype(float) / 1e6 / so["land_area_m2"]
tin.loc[doi_dien_tich, "price_per_m2_million"] = [f"{v:.2f}" for v in gia_m2[doi_dien_tich]]
ghi_buoc("Kiểm tra kích thước", truoc, tin, tin.index[da_sua], theo_quy_tac=dem_quy_tac)

# %% [markdown]
# ## Bước 5 · Bỏ tin gần trùng
#
# So khớp năm cột `ward`, `street`, `price_vnd`, `land_area_m2`, `bedrooms`.
# Giữ tin nếu thiếu ít nhất một cột khóa. So khớp hai trường văn bản theo cách
# ghi đã thống nhất và ba trường số theo giá trị số.
#
# Trong mỗi nhóm khớp, giữ `refreshed_at` mới nhất. Mốc thời gian thiếu hoặc
# không đọc được xếp sau mốc hợp lệ. Khi cùng mốc, giữ tin đứng trước trong CSV.

# %%
truoc = tin
khoa = truoc[KHOA_TRUNG].copy()
for cot in ("price_vnd", "land_area_m2", "bedrooms"):
    khoa[cot] = doc_so(khoa[cot])
khoa_day_du = khoa.loc[khoa.notna().all(axis=1)]
thoi_diem = pd.to_datetime(truoc.loc[khoa_day_du.index, "refreshed_at"],
                           format="%Y-%m-%d %H:%M:%S", errors="coerce")
theo_moi_nhat = khoa_day_du.loc[thoi_diem.sort_values(ascending=False, kind="stable").index]
dong_trung = theo_moi_nhat.index[theo_moi_nhat.duplicated()]
tin = truoc.drop(index=dong_trung)
print(f"Tin thiếu ít nhất một trường khóa, được giữ: {len(truoc) - len(khoa_day_du)}.")
ghi_buoc("Bỏ tin gần trùng", truoc, tin, thieu_khoa=len(truoc) - len(khoa_day_du))

# %% [markdown]
# ## Bước 6 · Bỏ tin ngoài phạm vi giá và diện tích đất
#
# Phạm vi phân tích là nhà ở có giá từ 0,5 đến 100 tỷ đồng và diện tích đất từ 10 đến
# 1.000 m². Bốn ngưỡng áp dụng lần lượt, mỗi ngưỡng chỉ xét các tin còn lại sau ngưỡng
# trước, nên mỗi tin bị bỏ chỉ được đếm một lần. Giữ tin đúng biên hoặc có ô trống ở
# cột đang xét. In tối đa năm ví dụ theo thứ tự trong CSV tại mỗi ngưỡng.

# %%
truoc = tin
nguong = [
    ("price_vnd", "lt", GIA_MIN, f"Giá dưới {GIA_MIN:,} VND"),
    ("price_vnd", "gt", GIA_MAX, f"Giá trên {GIA_MAX:,} VND"),
    ("land_area_m2", "lt", DIEN_TICH_MIN, f"Diện tích đất dưới {DIEN_TICH_MIN:,} m²"),
    ("land_area_m2", "gt", DIEN_TICH_MAX, f"Diện tích đất trên {DIEN_TICH_MAX:,} m²"),
]
dem_theo_nguong = []
for cot, phep_so_sanh, moc, ten in nguong:
    gia_tri = doc_so(tin[cot])
    ngoai_nguong = (gia_tri.lt(moc) if phep_so_sanh == "lt" else gia_tri.gt(moc)).fillna(False)
    bi_bo = tin.loc[ngoai_nguong]
    tin = tin.loc[~ngoai_nguong]
    dem_theo_nguong.append({"ten_nguong": ten, "cot": cot, "phep_so_sanh": phep_so_sanh,
                            "nguong": moc, "so_tin_bi_bo": len(bi_bo)})
    print(f"{ten}. Bỏ {len(bi_bo)} tin.")
    if not bi_bo.empty:
        display(bi_bo[COT_VI_DU].head(SO_VI_DU))
ghi_buoc("Bỏ tin ngoài phạm vi giá và diện tích đất", truoc, tin, theo_nguong=dem_theo_nguong)

# %% [markdown]
# ## Bước 7 · Để trống tọa độ ngoài khung TP.HCM
#
# Dùng khung chữ nhật theo độ thập phân, tính cả các điểm trên biên. Khung chừa biên cho cả
# địa bàn TP.HCM, Bình Dương và Bà Rịa–Vũng Tàu trước sắp xếp, gồm Côn Đảo ở phía nam, Dầu Tiếng
# ở phía bắc và Bình Châu ở phía đông.
#
# Nếu một trong hai giá trị `lat` hoặc `lon` nằm ngoài khung, để trống cả hai cột và
# `dist_center_km`, vốn là khoảng cách Haversine tính từ cặp tọa độ tới mốc trung tâm
# trong `dung_bang.py`.

# %%
truoc = tin
tin = truoc.copy()
nam, bac, tay, dong = KHUNG_TOA_DO
lat, lon = doc_so(tin["lat"]), doc_so(tin["lon"])
ngoai_khung = (lat.lt(nam) | lat.gt(bac) | lon.lt(tay) | lon.gt(dong)).fillna(False)
print(f"Khung vĩ độ [{nam:.2f}, {bac:.2f}] và kinh độ [{tay:.2f}, {dong:.2f}].")
tin.loc[ngoai_khung, ["lat", "lon", "dist_center_km"]] = pd.NA
ghi_buoc("Để trống tọa độ ngoài khung TP.HCM", truoc, tin, tin.index[ngoai_khung],
         khung_toa_do=KHUNG_TOA_DO)

# %% [markdown]
# ## Tổng hợp các bước và tỉ lệ khuyết
#
# Bảng đầu gộp số đếm của bảy bước. Bảng sau tính phần trăm số ô trống trên số tin còn lại
# cho từng cột có ô trống.

# %%
display(pd.DataFrame([{
    "Bước": f"{int(buoc['ma'])}. {buoc['ten_buoc']}", "Trước": buoc["so_tin_truoc"],
    "Bị bỏ": buoc["so_tin_bi_bo"], "Bị sửa": buoc["so_tin_bi_sua"], "Sau": buoc["so_tin_sau"],
} for buoc in cac_buoc]).set_index("Bước"))
ti_le_khuyet = tin.isna().mean().mul(100)
ti_le_khuyet = ti_le_khuyet[ti_le_khuyet.gt(0)].sort_values(ascending=False)
with pd.option_context("display.max_rows", None):
    display(ti_le_khuyet.round(2).rename("% trống").rename_axis("Cột").to_frame())

# %% [markdown]
# ## Ghi dữ liệu và số đếm
#
# Ghi CSV UTF-8 có BOM, bảng đếm từng bước và số liệu của notebook.

# %%
tin.to_csv(DAU_RA, columns=ten_cot, index=False, encoding="utf-8-sig", lineterminator="\n")
chung.ghi_json(FILE_DEM, {"dau_vao": SO_TIN_DAU_VAO, "cac_buoc": cac_buoc, "cuoi_cung": len(tin)})
chung.ghi_so_lieu(
    NOTEBOOK,
    dau_vao=SO_TIN_DAU_VAO,
    sau_tung_buoc={buoc["ma"]: {"ten_buoc": buoc["ten_buoc"], "so_tin": buoc["so_tin_sau"],
                                "bi_bo": buoc["so_tin_bi_bo"], "bi_sua": buoc["so_tin_bi_sua"]}
                   for buoc in cac_buoc},
    sua_kich_thuoc=dem_quy_tac,
    cuoi_cung=len(tin),
)
print(f"Đã ghi {len(tin)} tin vào {DAU_RA.name}.")
