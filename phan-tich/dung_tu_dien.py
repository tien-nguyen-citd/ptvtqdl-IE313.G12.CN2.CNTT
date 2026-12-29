"""Sinh từ điển dữ liệu và bảng thống kê ô khuyết từ dữ liệu sạch."""

import csv
import json
import sys
from collections import Counter
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

# Chỉ đọc mã dựng bảng, không sinh tệp đệm trong thư mục thu thập.
sys.dont_write_bytecode = True

from chung import DO_AN, DU_LIEU

sys.path.append(str(DO_AN / "thu-thap"))
from dung_bang import COLUMNS, feature_columns, header


TIEU_DE = ("STT", "Tên cột", "Kiểu", "Phạm vi", "Giải thích")
KIEU = {
    "Int": "Số nguyên",
    "Float": "Số thực",
    "Object": "Văn bản",
    "Datetime": "Ngày và giờ",
}
NHOM = {
    "goc": "Thông tin gốc từ tin đăng",
    "suy-ra": "Thông tin tính hoặc tách từ các trường gốc",
    "phu": "Thông tin bổ sung để phân nhóm",
    "tham-do": "Thông tin chỉ dùng để thăm dò",
    "meta": "Thông tin định danh và kiểm tra",
}
COT_DEM_GIA_TRI = {"ward", "ward_new", "street", "project_name"}
COT_CO = {"is_main_street", "is_broker", "has_video", "price_reduced", "is_price_not_valid"}

DON_VI = {
    "lat": "độ",
    "lon": "độ",
    "land_area_m2": "m²",
    "living_area_m2": "m²",
    "width_m": "m",
    "length_m": "m",
    "floors": "tầng",
    "n_images": "ảnh",
    "price_vnd": "tỷ đồng",
    "original_price_vnd": "tỷ đồng",
    "price_per_m2_million": "triệu đồng/m²",
    "days_listed": "ngày",
    "dist_center_km": "km",
    "n_features": "đặc điểm",
}
MA_SO_PHONG = {
    "bedrooms": (11, "nhiều hơn 10 phòng"),
    "toilets": (7, "nhiều hơn 6 phòng"),
}

GIAI_THICH = {
    "city": "Thành phố nơi có nhà được rao bán, với HCM là TP.HCM",
    "lat": "Vĩ độ làm tròn đến ba chữ số thập phân",
    "lon": "Kinh độ làm tròn đến ba chữ số thập phân",
    "land_area_m2": (
        "Diện tích đất. Ô trống hoặc ghi nhầm bằng chiều dài thì đã điền bằng chiều ngang nhân chiều dài"
    ),
    "living_area_m2": (
        "Diện tích sử dụng do người đăng ghi, có thể là diện tích đất hoặc tổng diện tích sàn"
    ),
    "bedrooms": "Số phòng ngủ, với mã 11 nghĩa là “Nhiều hơn 10 phòng” theo nhãn trên trang tin",
    "toilets": "Số phòng vệ sinh, với mã 7 nghĩa là “Nhiều hơn 6 phòng” theo nhãn trên trang tin",
    "is_main_street": "Cờ của trang đăng tin, chưa rõ nghĩa vì trang tin không hiển thị ô thông tin tương ứng",
    "is_broker": "Giá trị 1 cho biết tin của môi giới hoặc doanh nghiệp",
    "has_video": "Giá trị 1 cho biết tin có video",
    "price_vnd": "Giá rao bán tính bằng đồng, dùng làm biến mục tiêu",
    "original_price_vnd": (
        "Giá trước lần đổi giá gần nhất, có thể trùng với giá rao hiện tại. "
        "Chỉ dùng để thăm dò và loại khỏi mô hình để tránh rò rỉ biến mục tiêu"
    ),
    "price_per_m2_million": (
        "Giá trên mỗi mét vuông do trang đăng tin tính. "
        "Chỉ dùng để thăm dò và loại khỏi mô hình để tránh rò rỉ biến mục tiêu"
    ),
    "days_listed": "Tính số ngày từ khi đăng lần đầu đến khi thu thập để xét giá theo thời gian tin đã đăng",
    "price_reduced": (
        "So sánh giá rao hiện tại với giá trước lần đổi gần nhất để nhận diện tin đã giảm giá. "
        "Giá trị là 1 khi có cả hai mức giá và giá hiện tại thấp hơn, các trường hợp còn lại là 0"
    ),
    "dist_center_km": (
        "Tính khoảng cách đường chim bay theo công thức Haversine từ tọa độ nhà đến "
        "Chợ Bến Thành để xét giá theo vị trí"
    ),
    "n_features": "Đếm các đặc điểm nhà, đất được ghi trên tin để so sánh mức độ chi tiết của mô tả",
    "is_price_not_valid": "Cờ báo giá không hợp lệ của trang, với 0 là không gắn cờ và 1 là có gắn cờ",
    "ad_type": "Mã loại tin, trong đó s là tin bán",
}

# Hai bảng bổ sung, ghép với bộ dữ liệu sạch theo list_id.
TEN_TIEN_ICH = {
    "school": "trường học, mẫu giáo", "university": "đại học", "hospital": "bệnh viện",
    "market": "chợ, siêu thị", "mall": "trung tâm thương mại", "convenience": "cửa hàng tiện lợi",
    "park": "công viên", "metro": "ga metro đang chạy",
}
COT_BO_SUNG = {
    "tien-ich-theo-tin.csv": {
        cot: mo_ta
        for nhom, ten in TEN_TIEN_ICH.items()
        for cot, mo_ta in (
            (f"dist_{nhom}_km", ("Float", "km", f"Khoảng cách đường chim bay tới {ten} gần nhất")),
            (f"n_{nhom}_1km", ("Int", "điểm", f"Số điểm {ten} trong bán kính 1 km")),
        )
    },
    "do-rong-duong.csv": {
        "road_width_m": ("Float", "m", "Độ rộng hẻm hoặc đường trước nhà, rút từ tiêu đề và mô tả của tin. "
                         "Ô trống là tin không ghi"),
        "road_type": ("Object", None, "Độ rộng nói về hẻm (hem) hay đường (duong)"),
    },
}
TIEU_DE_BO_SUNG = {
    "tien-ich-theo-tin.csv": "Tiện ích quanh nhà, từ OpenStreetMap",
    "do-rong-duong.csv": "Độ rộng hẻm, đường trước nhà",
}


def so_viet(gia_tri, so_le=None):
    """Định dạng số theo cách viết tiếng Việt."""
    if so_le is None:
        chuoi = format(gia_tri, ",f") if isinstance(gia_tri, Decimal) else format(gia_tri, ",d")
        if "." in chuoi:
            chuoi = chuoi.rstrip("0").rstrip(".")
    else:
        chuoi = format(gia_tri, f",.{so_le}f")
    return chuoi.translate(str.maketrans(",.", ".,"))


def gon(gia_tri, so_le=3):
    """Làm tròn số thực có quá nhiều chữ số thập phân, giữ nguyên số nguyên."""
    if isinstance(gia_tri, Decimal) and -gia_tri.as_tuple().exponent > so_le:
        return gia_tri.quantize(Decimal(1).scaleb(-so_le), rounding=ROUND_HALF_UP)
    return gia_tri


def pham_vi(ten, kieu, gia_tri, co_khuyet):
    if not gia_tri:
        return "Toàn bộ ô trống"

    if kieu == "Datetime":
        moc = [datetime.fromisoformat(ngay) for ngay in gia_tri]
        dau, cuoi = (ngay.strftime("%d/%m/%Y") for ngay in (min(moc), max(moc)))
        return dau if len(gia_tri) == 1 else f"{dau} – {cuoi}"

    if kieu == "Object":
        if len(gia_tri) == 1:
            return next(iter(gia_tri))
        if ten in COT_DEM_GIA_TRI:
            return f"{so_viet(len(gia_tri))} giá trị khác nhau"
        if len(gia_tri) <= 6:
            return ", ".join(f"“{nhan}”" for nhan in sorted(gia_tri))
        vi_du = ", ".join(f"“{nhan}”" for nhan, _ in gia_tri.most_common(3))
        return f"{so_viet(len(gia_tri))} nhóm (ví dụ {vi_du})"

    if ten in COT_CO or ten.startswith("feat_"):
        nhan = ", ".join(sorted(gia_tri))
        return f"{nhan} (có ô trống)" if ten == "is_main_street" and co_khuyet else nhan

    doc_so = int if kieu == "Int" else Decimal
    so = [doc_so(o) for o in gia_tri]
    dau, cuoi = min(so), max(so)
    if DON_VI.get(ten) == "tỷ đồng":
        dau, cuoi = (Decimal(moc) / 1_000_000_000 for moc in (dau, cuoi))
        if dau < Decimal("0.01"):
            # Cận quá nhỏ so với đơn vị tỷ thì ghi theo triệu cho dễ đọc.
            return f"{so_viet(gon(dau * 1000))} triệu đồng – {so_viet(gon(cuoi))} tỷ đồng"
    dau, cuoi = gon(dau), gon(cuoi)

    khoang = so_viet(dau) if dau == cuoi else f"{so_viet(dau)} – {so_viet(cuoi)}"
    if ten in MA_SO_PHONG:
        ma, nhan = MA_SO_PHONG[ten]
        if str(ma) in gia_tri:
            return f"{khoang} ({ma}: {nhan})"
        return f"{khoang} phòng"
    don_vi = DON_VI.get(ten)
    return f"{khoang} {don_vi}" if don_vi else khoang


def bang_markdown(tieu_de, cac_dong):
    def dong(cac_o):
        return "| " + " | ".join(str(o).replace("\\", "\\\\").replace("|", "\\|") for o in cac_o) + " |"

    return "\n".join([dong(tieu_de), dong(["---"] * len(tieu_de)), *(dong(hang) for hang in cac_dong)])


def thong_ke_khuyet(khuyet, so_dong):
    cac_dong = [
        [ten, so_viet(so_o), f"{so_viet(Decimal(so_o) * 100 / so_dong, 2)}%"]
        for ten, so_o in khuyet.items() if so_o
    ]
    return bang_markdown(("Tên cột", "Số ô khuyết", "Tỉ lệ"), cac_dong)


def bang_bo_sung(ten_tep):
    """Bảng mô tả các cột của một tệp bổ sung, cùng dạng với Bảng 1."""
    with (DU_LIEU / ten_tep).open(encoding="utf-8-sig", newline="") as tep:
        cac_dong = list(csv.DictReader(tep))
    hang = []
    for stt, (ten, (kieu, don_vi, giai_thich)) in enumerate(COT_BO_SUNG[ten_tep].items(), 1):
        gia_tri = Counter(dong[ten] for dong in cac_dong if dong[ten] != "")
        khoang = pham_vi(ten, kieu, gia_tri, len(gia_tri) < len(cac_dong))
        so_trong = sum(dong[ten] == "" for dong in cac_dong)
        hang.append((stt, ten, kieu, f"{khoang} {don_vi}" if don_vi else khoang, f"{giai_thich}.", so_viet(so_trong)))
    return [
        f"### {TIEU_DE_BO_SUNG[ten_tep]}",
        f"Tệp `{ten_tep}` gồm {so_viet(len(cac_dong))} dòng, mỗi dòng một tin, khóa `list_id`.",
        bang_markdown((*TIEU_DE, "Ô trống"), hang),
    ]


def main():
    bang_tra = json.loads((DU_LIEU / "bang-tra-nhan.json").read_text(encoding="utf-8"))
    dac_diem = feature_columns(bang_tra)
    luoc_do = {ten: (nhom, kieu, giai_thich) for ten, nhom, kieu, giai_thich in COLUMNS}
    for _, ten, nhan in dac_diem:
        luoc_do[ten] = (
            "suy-ra",
            "Int",
            f"Giá trị là 1 nếu tin ghi đặc điểm “{nhan}”, ngược lại là 0, kể cả tin không ghi "
            "đặc điểm nào. Dùng cờ này để phân nhóm tin theo đặc điểm đó",
        )

    so_dong = 0
    with (DU_LIEU / "nha-o-ban-sach.csv").open(encoding="utf-8-sig", newline="") as tep:
        doc = csv.DictReader(tep)
        ten_cot = doc.fieldnames
        if ten_cot != header(dac_diem):
            raise ValueError("Tên hoặc thứ tự cột đầu vào khác lược đồ dựng bảng.")
        gia_tri = {ten: Counter() for ten in ten_cot}
        khuyet = dict.fromkeys(ten_cot, 0)
        for dong in doc:
            so_dong += 1
            for ten, o in dong.items():
                if o == "":
                    khuyet[ten] += 1
                else:
                    gia_tri[ten][o] += 1

    dem_kieu = Counter()
    dem_nhom = Counter()
    tu_dien = []
    for stt, ten in enumerate(ten_cot, 1):
        nhom, kieu, giai_thich = luoc_do[ten]
        dem_nhom[nhom] += 1
        dem_kieu[kieu] += 1
        khoang = pham_vi(ten, kieu, gia_tri[ten], khuyet[ten] > 0)
        tu_dien.append((stt, ten, kieu, khoang, GIAI_THICH.get(ten, giai_thich) + "."))

    noi_dung = [
        "# Bảng 1. Mô tả bộ dữ liệu",
        bang_markdown(TIEU_DE, tu_dien),
        "## Thống kê chung",
        f"Bộ dữ liệu gồm {so_viet(so_dong)} dòng và {so_viet(len(ten_cot))} cột.",
        bang_markdown(("Kiểu", "Số cột", "Ý nghĩa"), (
            (kieu, dem_kieu[kieu], mo_ta) for kieu, mo_ta in KIEU.items()
        )),
        bang_markdown(("Nhóm", "Số cột", "Ý nghĩa"), (
            (nhom, dem_nhom[nhom], mo_ta) for nhom, mo_ta in NHOM.items()
        )),
        "### Ô khuyết",
        f"Bảng ghi số ô khuyết và tỉ lệ trên {so_viet(so_dong)} dòng của các cột có ô khuyết.",
        thong_ke_khuyet(khuyet, so_dong),
        "## Dữ liệu bổ sung",
        "Các cột dưới đây nằm ở tệp riêng, dùng cho phần phân tích mở rộng, không vào mô hình chính.",
        *(khoi for ten_tep in COT_BO_SUNG if (DU_LIEU / ten_tep).exists() for khoi in bang_bo_sung(ten_tep)),
    ]
    with (DU_LIEU / "tu-dien-du-lieu.csv").open("w", encoding="utf-8-sig", newline="") as tep:
        ghi = csv.writer(tep)
        ghi.writerow(TIEU_DE)
        ghi.writerows(tu_dien)
    (DU_LIEU / "tu-dien-du-lieu.md").write_text("\n\n".join(noi_dung) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
