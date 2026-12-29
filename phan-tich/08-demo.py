# %% [markdown]
# # Demo: căn nhà này rao bao nhiêu?

# %%
# Chuẩn bị: thư viện, dữ liệu, cách kiểm thông tin nhập vào và cách vẽ thẻ kết quả.
import json
import unicodedata
from html import escape
from numbers import Real

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import HTML, display
from sklearn.base import clone
from sklearn.model_selection import KFold, cross_val_predict

import chung
import mo_hinh as mh

NOTEBOOK = "08-demo"
MAU_RAO, MAU_DU_DOAN, MAU_CHU, MAU_NHAT = "#0072B2", "#D55E00", "#222222", "#555555"
TEN_COT = {"dien_tich_dat": "land_area_m2", "quan": "district", "loai_nha": "house_type",
           "so_tang": "floors", "so_phong_ngu": "bedrooms"}
PHAN_VI = (0.1, 0.9)  # khoảng ở giữa chứa 80% số tin

bien = mh.bien_da_chon()
xay_dung, kiem_tra = mh.chia_tap(mh.doc_du_lieu())
kiem_tra = kiem_tra[bien].assign(gia_rao=mh.gia_ty(kiem_tra))
so_lieu_06 = json.loads(chung.SO_LIEU.read_text(encoding="utf-8"))["06-mo-hinh"]
nha_dau_bai = so_lieu_06["can_nha_vi_du"]["nha"]
thong_tin = json.loads((chung.PHAN_TICH / "mo-hinh/thong-tin.json").read_text(encoding="utf-8"))
NHOM_HOP_LE = thong_tin["cac_file"]["da-danh-gia.joblib"]["nhom_hop_le"]


def so_vn(so, le=2):
    """Viết số với dấu phẩy thập phân và dấu chấm hàng nghìn."""
    return f"{so:,.{le}f}".translate(str.maketrans(",.", ".,")).replace("-", "−")


def so_gon(so):
    """Như so_vn nhưng bỏ phần lẻ bằng 0, ví dụ 56 và 62,5."""
    return so_vn(so).rstrip("0").rstrip(",")


# ---- Dự đoán ----
def tinh_gia(nha):
    """Giá dự đoán của một căn nhà, theo tỷ đồng."""
    return float(mo_hinh.predict(pd.DataFrame([nha])[bien])[0])


def tinh_khoang_ti_so(mo_hinh):
    """Phân vị 10% và 90% của giá rao / giá dự đoán, mỗi tin được dự đoán khi mô hình chưa học tin đó."""
    gia = mh.gia_ty(xay_dung)
    chia = KFold(5, shuffle=True, random_state=0)
    return np.quantile(gia / cross_val_predict(clone(mo_hinh), xay_dung[bien], gia, cv=chia), PHAN_VI)


def doi(nha, **thay_doi):
    """Căn nhà mới, chỉ khác căn cũ ở thông tin được nêu."""
    return nha | {TEN_COT[ten]: gia_tri for ten, gia_tri in thay_doi.items()}


def doc_thong_tin(dien_tich_dat, quan, loai_nha, so_tang, so_phong_ngu):
    """Trả về căn nhà và danh sách câu báo lỗi, rỗng khi mọi thông tin hợp lệ."""
    nha, loi = {}, []

    def doc_so(cot, gia_tri, thap, cao, cau_bao, so_nguyen=True):
        la_so = isinstance(gia_tri, Real) and not isinstance(gia_tri, bool) and thap <= gia_tri <= cao
        if la_so and (not so_nguyen or gia_tri == int(gia_tri)):
            nha[cot] = gia_tri
        else:
            loi.append(cau_bao)

    def doc_nhom(cot, gia_tri, ten_goi):
        def chuan(chu):
            return " ".join(unicodedata.normalize("NFC", str(chu)).casefold().split())
        ten_dung = {chuan(ten): ten for ten in NHOM_HOP_LE[cot]}.get(chuan(gia_tri))
        if ten_dung:
            nha[cot] = ten_dung
        else:
            cac_ten = " · ".join(ten.replace(" ", "\u00a0") for ten in NHOM_HOP_LE[cot])  # không ngắt giữa tên
            loi.append(f"“{gia_tri}” không có trong danh sách {ten_goi}. Chọn một trong: {cac_ten}.")

    doc_so("land_area_m2", dien_tich_dat, 10, 1_000,
           "Diện tích đất phải là số từ 10 tới 1.000 m². Phần lẻ viết bằng dấu chấm, ví dụ 56.5.", so_nguyen=False)
    doc_nhom("district", quan, "quận, huyện")
    doc_nhom("house_type", loai_nha, "loại hình nhà")
    doc_so("floors", so_tang, 1, 12, "Số tầng phải là số nguyên từ 1 tới 12.")
    doc_so("bedrooms", so_phong_ngu, 1, 11, "Số phòng ngủ phải là số nguyên từ 1 tới 11. Số 11 nghĩa là hơn 10 phòng.")
    return nha, loi


# ---- Hiển thị ----
def khung(noi_dung):
    display(HTML(
        f'<div style="background:#ffffff;color:{MAU_CHU};border:2px solid #dddddd;border-radius:12px;'
        "padding:24px 36px;margin:8px 0;max-width:1080px;box-sizing:border-box;"
        f'font-family:\'Segoe UI\',Arial,sans-serif;font-size:24px;line-height:1.4">{noi_dung}</div>'))


def dong_chu(chu, co=24, mau=MAU_CHU, dam=False):
    return f'<div style="font-size:{co}px;color:{mau};font-weight:{700 if dam else 400}">{chu}</div>'


def o_so(nhan, so, mau, co=64, chu_thich=""):
    """Một con số lớn, có nhãn ở trên và chú thích ở dưới."""
    return (f'<div style="display:inline-block;vertical-align:top;margin:16px 64px 0 0">{dong_chu(nhan)}'
            f'<div style="font-size:{co}px;line-height:1.25;font-weight:700;color:{mau};white-space:nowrap">{so}</div>'
            f"{dong_chu(chu_thich, 22, MAU_NHAT)}</div>")


def tin_rao(nha):
    """Năm thông tin của căn nhà, viết như một tin rao gọn."""
    phong_ngu = "Hơn 10" if nha["bedrooms"] == 11 else so_gon(nha["bedrooms"])
    return (dong_chu(escape(f"{nha['house_type']} · {nha['district']}"), 36, dam=True)
            + dong_chu(f"{so_gon(nha['land_area_m2'])} m² đất · {so_gon(nha['floors'])} tầng · {phong_ngu} phòng ngủ", 30))


def khoang_gia(gia):
    return [gia * ti_so for ti_so in khoang_ti_so]


def du_doan_gia(*nam_thong_tin):
    nha, loi = doc_thong_tin(*nam_thong_tin)
    if loi:
        khung(dong_chu("Chưa dự đoán được", 36, dam=True) + "".join(dong_chu(escape(cau)) for cau in loi))
        return
    gia = tinh_gia(nha)
    thap, cao = khoang_gia(gia)
    khung(tin_rao(nha)
          + o_so("Giá dự đoán", f"{so_vn(gia)} tỷ đồng", MAU_DU_DOAN, 72)
          + o_so("Khoảng giá thường gặp", f"{so_vn(thap)} – {so_vn(cao)} tỷ đồng", MAU_CHU, 40,
                 "8 trên 10 tin có giá rao nằm trong khoảng này"))


def hien_thong_tin(tin):
    khung(tin_rao(tin) + dong_chu("Giá rao bao nhiêu?", 48, dam=True))


def lech_phan_tram(tin):
    """Giá dự đoán lệch bao nhiêu phần trăm so với giá rao, số âm là thấp hơn."""
    return (tinh_gia(tin) / tin["gia_rao"] - 1) * 100


def hien_ket_qua(tin):
    lech = lech_phan_tram(tin)
    khung(tin_rao(tin)
          + o_so("Giá dự đoán", f"{so_vn(tinh_gia(tin))} tỷ", MAU_DU_DOAN)
          + o_so("Giá rao", f"{so_vn(tin['gia_rao'])} tỷ", MAU_RAO)
          + dong_chu(f"Dự đoán {'thấp' if lech < 0 else 'cao'} hơn giá rao {so_vn(abs(lech), 1)}%", 32, dam=True))


def ve_ba_gia(cac_nha):
    """Cột ngang giá dự đoán, ghi số lần gấp so với cột ngay trên."""
    gia = [tinh_gia(nha) for nha in cac_nha.values()]
    nhan = [f"{ten}\n{nha['district']}, {so_gon(nha['floors'])} tầng" for ten, nha in cac_nha.items()]
    fig, ax = plt.subplots(layout="constrained")
    fig.get_layout_engine().set(w_pad=0.4, h_pad=0.4)
    ax.barh(nhan, gia, height=0.6, color=MAU_DU_DOAN)
    for i, so in enumerate(gia):
        ax.text(so + 0.15, i - (0.12 if i else 0), f"{so_vn(so)} tỷ", va="center", fontsize=34, fontweight="bold")
        if i:
            ax.text(so + 0.15, i + 0.16, f"gấp {so_vn(so / gia[i - 1])} lần cột trên", va="center", fontsize=24)
    ax.set_title("Giá dự đoán khi mỗi lần chỉ đổi một thông tin", fontsize=30, pad=20)
    ax.set_xlim(0, max(gia) * 1.45)
    ax.invert_yaxis()
    ax.grid(False)
    ax.xaxis.set_visible(False)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.tick_params(axis="y", labelsize=26, length=0, pad=12)
    chung.luu_hinh(fig, "08-doi-mot-thong-tin")

# %% [markdown]
# ## 1. Nạp mô hình

# %%
mo_hinh = joblib.load("mo-hinh/da-danh-gia.joblib")
khoang_ti_so = tinh_khoang_ti_so(mo_hinh)
khung(f"Mô hình đã học {so_vn(len(xay_dung), 0)} tin, đã đo trên {so_vn(len(kiem_tra), 0)} tin nó chưa thấy.")

# %% [markdown]
# ## 2. Căn nhà đầu bài

# %%
dien_tich_dat = 56
quan = "Quận Bình Tân"
loai_nha = "Nhà ngõ, hẻm"
so_tang = 3
so_phong_ngu = 3

du_doan_gia(dien_tich_dat, quan, loai_nha, so_tang, so_phong_ngu)

# %% [markdown]
# Kiểm khoảng giá trên tập kiểm tra, tính khoảng cho từng tin theo cùng một cách.

# %%
thap, cao = khoang_gia(mo_hinh.predict(kiem_tra[bien]))
trong_khoang = kiem_tra["gia_rao"].between(thap, cao)
khung(f"{so_vn(trong_khoang.sum(), 0)} trên {so_vn(len(kiem_tra), 0)} tin có giá rao nằm trong khoảng, "
      f"tức {so_vn(trong_khoang.mean() * 100, 1)}%.")

# %% [markdown]
# ## 3. Đổi một thông tin

# %%
sang_quan_10 = doi(nha_dau_bai, quan="Quận 10")
them_mot_tang = doi(sang_quan_10, so_tang=4)

ve_ba_gia({"Căn nhà đầu bài": nha_dau_bai, "Đổi quận": sang_quan_10, "Thêm một tầng": them_mot_tang})

# %% [markdown]
# ## 4. Thử với tin thật
#
# Rút ngẫu nhiên 3 tin nhà ngõ, hẻm ghi đủ 5 thông tin trong tập kiểm tra.

# %%
tin_du = kiem_tra.dropna(subset=bien)
nha_hem = tin_du[tin_du["house_type"] == "Nhà ngõ, hẻm"]
tin_1, tin_2, tin_3 = nha_hem.sample(3, random_state=0).to_dict("records")

# %% [markdown]
# ### Tin thứ nhất

# %%
hien_thong_tin(tin_1)

# %%
hien_ket_qua(tin_1)

# %% [markdown]
# ### Tin thứ hai

# %%
hien_thong_tin(tin_2)

# %%
hien_ket_qua(tin_2)

# %% [markdown]
# ### Tin thứ ba

# %%
hien_thong_tin(tin_3)

# %%
hien_ket_qua(tin_3)

# %% [markdown]
# ## 5. Một ca sai nhiều
#
# Tin có giá rao và giá dự đoán cách nhau nhiều tỷ đồng nhất, trong các tin ghi đủ 5 thông tin của tập kiểm tra.

# %%
do_lech = (tin_du["gia_rao"] - mo_hinh.predict(tin_du[bien])).abs()
tin_sai_nhieu = tin_du.loc[do_lech.idxmax()].to_dict()

hien_ket_qua(tin_sai_nhieu)

# %% [markdown]
# ## Ghi số liệu

# %%
gia_dau_bai, gia_quan_10, gia_them_tang = map(tinh_gia, (nha_dau_bai, sang_quan_10, them_mot_tang))
ti_so_quan_06 = {dong["ten"]: dong["gap_nhom_moc"] for dong in so_lieu_06["doc_he_so"]["quan"]}
assert np.isclose(gia_dau_bai, so_lieu_06["can_nha_vi_du"]["gia_du_doan_ty"]["mo_hinh_log_gia"])
assert np.isclose(gia_quan_10 / gia_dau_bai, ti_so_quan_06["Quận 10"])


def tin_json(tin):
    gia = tinh_gia(tin)
    return {"nha": {cot: tin[cot] for cot in bien}, "gia_rao_ty": tin["gia_rao"], "gia_du_doan_ty": gia,
            "lech_ty": gia - tin["gia_rao"], "lech_phan_tram_so_voi_gia_rao": lech_phan_tram(tin)}


chung.ghi_so_lieu(
    NOTEBOOK,
    file_mo_hinh="da-danh-gia.joblib",
    so_tin={"xay_dung": len(xay_dung), "kiem_tra": len(kiem_tra), "kiem_tra_du_5_thong_tin": len(tin_du),
            "kiem_tra_nha_hem_du_5_thong_tin": len(nha_hem)},
    can_nha_dau_bai={"nha": nha_dau_bai, "gia_du_doan_ty": gia_dau_bai, "khoang_gia_ty": khoang_gia(gia_dau_bai)},
    khoang_gia={
        "cach_tinh": "Giá dự đoán nhân phân vị của tỉ số giá rao / giá dự đoán, tỉ số lấy từ cross_val_predict "
                     "với KFold(5, shuffle=True, random_state=0) trên tập xây dựng",
        "phan_vi": PHAN_VI, "ti_so": khoang_ti_so,
        "kiem_tra": {"so_tin_trong_khoang": trong_khoang.sum(), "phan_tram": trong_khoang.mean() * 100},
    },
    doi_mot_thong_tin=[
        {"buoc": "Căn nhà đầu bài", "gia_du_doan_ty": gia_dau_bai, "gap_buoc_truoc": None},
        {"buoc": "Đổi sang Quận 10", "gia_du_doan_ty": gia_quan_10, "gap_buoc_truoc": gia_quan_10 / gia_dau_bai},
        {"buoc": "Thêm một tầng", "gia_du_doan_ty": gia_them_tang, "gap_buoc_truoc": gia_them_tang / gia_quan_10},
    ],
    tin_that={
        "quy_tac": "Tin Nhà ngõ, hẻm có đủ 5 thông tin trong tập kiểm tra, lấy sample(3, random_state=0)",
        "cac_tin": [tin_json(tin) for tin in (tin_1, tin_2, tin_3)],
    },
    ca_sai_nhieu={
        "quy_tac": "Tin có |giá rao − giá dự đoán| theo tỷ đồng lớn nhất trong các tin có đủ 5 thông tin của tập kiểm tra",
        "tin": tin_json(tin_sai_nhieu),
    },
    ma_hinh=["08-doi-mot-thong-tin"],
)
print("Đã ghi", NOTEBOOK)
