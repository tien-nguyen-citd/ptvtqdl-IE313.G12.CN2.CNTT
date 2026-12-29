"""Chia tập, chọn biến, tạo Pipeline và tính sai số cho các mô hình dự đoán giá.

Cách dùng trong một notebook:
    xay_dung, kiem_tra = mo_hinh.chia_tap(mo_hinh.doc_du_lieu())
    bien = mo_hinh.bien_da_chon()
    pipe = mo_hinh.tao_pipeline(bien).fit(xay_dung, mo_hinh.gia_ty(xay_dung))
    gia = pipe.predict(nha_moi)    # luôn là giá tỷ đồng, kể cả khi mô hình học log giá
"""

import json
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import clone
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import RepeatedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, PolynomialFeatures, StandardScaler

import chung

# Nhóm chưa từng thấy được xử lý có chủ ý trong tao_pipeline, không cần scikit-learn nhắc lại.
warnings.filterwarnings("ignore", message="Found unknown categories")


# ---- Cấu hình ----
TI_LE_KIEM_TRA = 0.3        # phần dữ liệu để dành, chỉ dùng ở bước đánh giá cuối
HAT_GIONG = 42              # cố định cách chia để chạy lại ra cùng kết quả
SO_PHAN, SO_LAN_LAP = 5, 3  # kiểm tra chéo 5 phần, lặp lại 3 lần
NGUONG_R, NGUONG_P = 0.3, 0.05  # tiêu chí chọn ứng viên, như notebook 04
NGUONG_KHUYET = 0.5         # cột trống quá tỉ lệ này thì không làm ứng viên
COT_LAY_LOG = ("land_area_m2",)  # biến số lệch phải, lấy log10 trước khi chuẩn hóa
CACH_DIEN_SO = "median"     # "median", "mean" hoặc "knn"
O_TRONG = "(trống)"         # ô trống của biến phân loại thành một nhóm riêng
NGUONG_NHOM_NHO = 10        # quận, phường dưới số tin này gom vào một nhóm ít tin

# ---- Tên cột và vai trò ----
DAU_VAO = chung.DU_LIEU / "nha-o-ban-sach.csv"
COT_GIA = "price_vnd"
COT_LOG_GIA = "log_gia"
MUC_TIEU = {COT_GIA: "Giá", COT_LOG_GIA: "Log giá"}
HE_SO_TY = 1_000_000_000

# Các cột này tính ra từ giá hoặc chứa giá, đưa vào mô hình là để lộ đáp án.
COT_RO_RI = {COT_GIA, COT_LOG_GIA, "price_per_m2_million", "original_price_vnd"}

BIEN_SO = {
    "land_area_m2", "living_area_m2", "width_m", "length_m", "n_images", "days_listed",
    "dist_center_km", "lat", "lon", "floors", "bedrooms", "toilets", "n_features",
}
BIEN_CO = {
    "is_broker", "has_video", "price_reduced", "feat_hem_xe_hoi", "feat_nha_no_hau",
    "feat_nha_top_hau", "feat_nha_dinh_quy_hoach_lo_gioi", "feat_nha_chua_hoan_cong",
    "feat_nha_nat", "feat_dat_chua_chuyen_tho", "feat_hien_trang_khac",
}
BIEN_PHAN_LOAI = {"house_type", "legal_status", "furnishing", "direction", "is_main_street"}
BIEN_KHU_VUC = {"district", "ward"}
BIEN_DEM = {"floors", "bedrooms", "toilets", "n_features"}  # vào mô hình như biến số, xét ANOVA như biến phân loại
KHONG_XET = {"lat", "lon", "ward"}  # tọa độ và phường không nằm trong vòng xét ứng viên
TEN_VAI_TRO = {"so": "Số", "co": "Cờ 0/1", "phan_loai": "One-hot", "khu_vuc": "One-hot, gom nhóm ít tin"}
TEN_BIEN = {
    "land_area_m2": "Diện tích đất", "living_area_m2": "Diện tích sử dụng", "width_m": "Chiều ngang",
    "length_m": "Chiều dài", "floors": "Số tầng", "bedrooms": "Số phòng ngủ", "toilets": "Số phòng vệ sinh",
    "n_features": "Số đặc điểm được ghi", "n_images": "Số ảnh", "days_listed": "Thời gian đăng tin",
    "dist_center_km": "Khoảng cách tới trung tâm", "lat": "Vĩ độ", "lon": "Kinh độ",
    "district": "Quận, huyện", "ward": "Phường, xã", "house_type": "Loại hình nhà",
    "legal_status": "Giấy tờ pháp lý", "furnishing": "Nội thất", "direction": "Hướng cửa chính",
    "is_main_street": "Cờ is_main_street", "is_broker": "Môi giới đăng", "has_video": "Có video",
    "price_reduced": "Đã giảm giá", "feat_hem_xe_hoi": "Hẻm xe hơi", "feat_nha_no_hau": "Nhà nở hậu",
    "feat_nha_top_hau": "Nhà tóp hậu", "feat_nha_dinh_quy_hoach_lo_gioi": "Dính quy hoạch",
    "feat_nha_chua_hoan_cong": "Chưa hoàn công", "feat_nha_nat": "Nhà nát",
    "feat_dat_chua_chuyen_tho": "Đất chưa chuyển thổ", "feat_hien_trang_khac": "Hiện trạng khác",
}


# ---- Dữ liệu ----
def doc_du_lieu():
    """Đọc bộ dữ liệu sạch. Mọi cột phân loại để dạng chữ, ô trống giữ nguyên."""
    tin = pd.read_csv(DAU_VAO, encoding="utf-8-sig", keep_default_na=False, na_values=[""])
    tin["is_main_street"] = tin["is_main_street"].map({0: "0", 1: "1"})
    for cot in BIEN_PHAN_LOAI | BIEN_KHU_VUC:
        tin[cot] = tin[cot].astype(object)
    return tin


def chia_tap(tin):
    """Chia ngẫu nhiên thành tập xây dựng và tập kiểm tra, luôn ra cùng một cách chia."""
    return train_test_split(tin, test_size=TI_LE_KIEM_TRA, random_state=HAT_GIONG)


def gia_ty(tin):
    """Giá rao bán theo tỷ đồng."""
    return tin[COT_GIA] / HE_SO_TY


def sang_log(gia):
    """Đổi giá tỷ đồng thành log10 của giá theo đồng."""
    return np.log10(gia * HE_SO_TY)


def tu_log(log_gia):
    """Đổi log10 của giá theo đồng ngược về giá tỷ đồng."""
    return 10 ** log_gia / HE_SO_TY


# ---- Chọn biến ----
def kiem_ro_ri(cac_bien):
    """Báo lỗi nếu có cột làm lộ giá trong danh sách biến đầu vào."""
    ro_ri = sorted(COT_RO_RI.intersection(cac_bien))
    if ro_ri:
        raise ValueError(f"Cột làm rò rỉ biến mục tiêu, không được đưa vào mô hình: {ro_ri}")


def vai_tro(cot):
    for vai, nhom in (("so", BIEN_SO), ("co", BIEN_CO), ("phan_loai", BIEN_PHAN_LOAI), ("khu_vuc", BIEN_KHU_VUC)):
        if cot in nhom:
            return vai
    raise ValueError(f"Chưa khai báo vai trò của cột {cot}")


def bien_dat_tieu_chi(tin):
    """Biến có |r| > 0,3 hoặc p của ANOVA < 0,05 với log giá, tính trên đúng các tin được đưa vào.

    Cách tính như notebook 04: biến liên tục dùng Pearson, biến phân loại, cờ và biến đếm dùng
    ANOVA, ô trống ở cột đang xét thì bỏ qua.
    """
    log_gia = np.log10(tin[COT_GIA])
    dat = []
    for cot in TEN_BIEN:  # duyệt theo TEN_BIEN để thứ tự luôn cố định
        if cot in KHONG_XET:
            continue
        co_gia_tri = tin[cot].notna()
        x, y = tin.loc[co_gia_tri, cot], log_gia[co_gia_tri]
        if cot in BIEN_SO - BIEN_DEM:
            la_dat = abs(stats.pearsonr(x, y).statistic) > NGUONG_R
        else:
            la_dat = stats.f_oneway(*(nhom for _, nhom in y.groupby(x))).pvalue < NGUONG_P
        if la_dat:
            dat.append(cot)
    return dat


def bang_ung_vien(tin):
    """Các biến đạt tiêu chí trên các tin đưa vào, kèm tỉ lệ trống và việc có làm ứng viên không."""
    cac_bien = bien_dat_tieu_chi(tin)
    kiem_ro_ri(cac_bien)
    bang = pd.DataFrame({
        "ten": [TEN_BIEN[cot] for cot in cac_bien],
        "vai_tro": [TEN_VAI_TRO[vai_tro(cot)] for cot in cac_bien],
        "ti_le_trong": tin[cac_bien].isna().mean().to_numpy(),
    }, index=pd.Index(cac_bien, name="bien"))
    bang["ung_vien"] = bang["ti_le_trong"] <= NGUONG_KHUYET
    return bang


def bien_da_chon():
    """Danh sách biến do notebook 05 chọn."""
    so_lieu = json.loads(chung.SO_LIEU.read_text(encoding="utf-8"))
    return so_lieu["05-chon-bien"]["bien_duoc_chon"]


# ---- Pipeline ----
def tao_pipeline(cac_bien, muc_tieu=COT_LOG_GIA, bac=1, hoi_quy=None, cot_lay_log=COT_LAY_LOG,
                 cach_dien_so=CACH_DIEN_SO):
    """Ráp biến đổi dữ liệu và hồi quy thành một Pipeline chưa fit.

    Trung vị, trung bình, độ lệch chuẩn và danh sách nhóm đều được học trong `fit`,
    nên fit trên tập nào thì chỉ dùng thông tin của tập đó. Bậc đa thức chỉ áp dụng
    cho biến số. `hoi_quy` để trống là LinearRegression.
    """
    kiem_ro_ri(cac_bien)
    theo_vai = {vai: [cot for cot in cac_bien if vai_tro(cot) == vai] for vai in TEN_VAI_TRO}
    lay_log = [cot for cot in theo_vai["so"] if cot in cot_lay_log]
    giu_nguyen = [cot for cot in theo_vai["so"] if cot not in cot_lay_log]

    def dien_so():
        return KNNImputer(n_neighbors=10) if cach_dien_so == "knn" else SimpleImputer(strategy=cach_dien_so)

    bien_so = Pipeline([
        ("dien_trong", ColumnTransformer([
            ("log", Pipeline([("dien", dien_so()), ("log10", FunctionTransformer(np.log10))]), lay_log),
            ("goc", dien_so(), giu_nguyen),
        ])),
        ("chuan_hoa", StandardScaler()),
        ("da_thuc", PolynomialFeatures(degree=bac, include_bias=False)),  # bậc 1 giữ nguyên cột
    ])
    # Nhóm chưa từng thấy khi dự đoán: quận, phường thì vào nhóm ít tin, biến khác thì tính như nhóm mốc.
    phan_loai = Pipeline([
        ("dien_trong", SimpleImputer(strategy="constant", fill_value=O_TRONG)),
        ("one_hot", OneHotEncoder(drop="first", handle_unknown="ignore", sparse_output=False)),
    ])
    khu_vuc = Pipeline([
        ("dien_trong", SimpleImputer(strategy="constant", fill_value=O_TRONG)),
        ("one_hot", OneHotEncoder(drop="first", handle_unknown="infrequent_if_exist",
                                  min_frequency=NGUONG_NHOM_NHO, sparse_output=False)),
    ])
    bien_doi = ColumnTransformer([
        ten_buoc for ten_buoc in (
            ("so", bien_so, lay_log + giu_nguyen),
            ("co", "passthrough", theo_vai["co"]),
            ("phan_loai", phan_loai, theo_vai["phan_loai"]),
            ("khu_vuc", khu_vuc, theo_vai["khu_vuc"]),
        ) if ten_buoc[2]
    ])

    if hoi_quy is None:
        hoi_quy = LinearRegression()
    if muc_tieu == COT_LOG_GIA:
        # Bọc thêm một lớp: fit trên log giá, predict tự đổi ngược về giá tỷ đồng.
        hoi_quy = TransformedTargetRegressor(hoi_quy, func=sang_log, inverse_func=tu_log)
    return Pipeline([("bien_doi", bien_doi), ("hoi_quy", hoi_quy)])


def lay_hoi_quy(pipe):
    """Lấy bộ hồi quy đã fit, nơi có intercept_, coef_ và rank_."""
    hoi_quy = pipe["hoi_quy"]
    return hoi_quy.regressor_ if isinstance(hoi_quy, TransformedTargetRegressor) else hoi_quy


# ---- Đánh giá ----
def tinh_sai_so(gia, gia_du_doan):
    """Các thước đo theo tỷ đồng, kèm sai số phần trăm điển hình và số giá dự đoán âm."""
    gia, gia_du_doan = np.asarray(gia), np.asarray(gia_du_doan)
    mse = mean_squared_error(gia, gia_du_doan)
    return {
        "mse": float(mse),
        "rmse": float(np.sqrt(mse)),
        "mae": float(mean_absolute_error(gia, gia_du_doan)),
        "r2": float(r2_score(gia, gia_du_doan)),
        "sai_so_phan_tram": float(np.median(np.abs(gia - gia_du_doan) / gia) * 100),
        "so_du_doan_am": int((gia_du_doan < 0).sum()),
    }


def kiem_tra_cheo(pipe, tin):
    """Sai số trên từng phần được giữ ra. Mọi mô hình dùng cùng một cách chia nên so được theo cặp."""
    chia = RepeatedKFold(n_splits=SO_PHAN, n_repeats=SO_LAN_LAP, random_state=0)
    gia = gia_ty(tin)
    cac_dong = []
    for hoc, thu in chia.split(tin):
        mo_hinh = clone(pipe).fit(tin.iloc[hoc], gia.iloc[hoc])
        cac_dong.append(tinh_sai_so(gia.iloc[thu], mo_hinh.predict(tin.iloc[thu])))
    return pd.DataFrame(cac_dong)


def chenh_lech(ket_qua, moc, cot="rmse"):
    """Chênh lệch trung bình so với mô hình mốc và sai số chuẩn của chênh lệch đó.

    Các lần chia dùng chung nhiều dữ liệu nên không độc lập. Hệ số 1/(số phần − 1)
    cộng thêm vào phương sai là hiệu chỉnh của Nadeau và Bengio cho trường hợp này.
    """
    hieu = ket_qua[cot] - moc[cot]
    return float(hieu.mean()), float(hieu.std(ddof=1) * np.sqrt(1 / len(hieu) + 1 / (SO_PHAN - 1)))
