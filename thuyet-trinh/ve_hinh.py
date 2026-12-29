"""Vẽ các hình cho slide và hình quy trình của báo cáo.

Chạy từ thư mục đồ án:
    python thuyet-trinh/ve_hinh.py                   # vẽ tất cả
    python thuyet-trinh/ve_hinh.py 05-them-bien      # chỉ vẽ hình được nêu tên

Hình slide lưu ở `thuyet-trinh/hinh/`, bản in của hình quy trình lưu ở `bao-cao/hinh/`.
Số liệu đọc từ `phan-tich/so-lieu.json`. Số nào phải tính lại từ dữ liệu thì đối chiếu với file đó,
lệch thì báo lỗi. Các hình về mô hình chỉ dùng tập xây dựng, trừ `07-residual-kiem-tra`.
"""

import argparse
import json
import sys
from functools import cache
from pathlib import Path

THUYET_TRINH = Path(__file__).resolve().parent
DO_AN = THUYET_TRINH.parent
sys.dont_write_bytecode = True  # không để lại __pycache__ trong thư mục phân tích
sys.path.insert(0, str(DO_AN / "phan-tich"))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.path import Path as DuongVe
from matplotlib.ticker import MultipleLocator, NullFormatter
from scipy.stats import gaussian_kde

import chung  # đặt sẵn font, nền trắng và lưới nhạt như hình trong notebook
import mo_hinh as mh

KHO_SLIDE, DPI_SLIDE = (9.5, 5.1), 200  # inch, ra đúng 1900 × 1020 px
KHO_IN, DPI_IN = (16 / 2.54, 7.5 / 2.54), 300
CO_CHU, CO_CHU_SO = 18, 20              # cỡ chữ thường và cỡ chữ của con số cần nhìn trước
CO_CHU_IN = 10
MAU, MAU_PHU, MAU_CHU, MAU_HAI = "#0072B2", "#9FB8C8", "#222222", "#D55E00"
MAU_VIEN = "#7A828A"

PHAN_VI_TRUC_GIA = 0.98            # trục giá dừng ở phân vị này, như hình trong notebook
KHUNG_KDE = (0.085, 0.2, 0.875, 0.775)  # trái, dưới, rộng, cao. Hai hình phân phối dùng chung
DINH_KDE = 0.76                    # đỉnh đường cong nằm ở 76% chiều cao khung, chừa chỗ cho nhãn
NGUONG_TIN_QUAN = 150              # slide chỉ vẽ quận có từ ngần này tin trong tập xây dựng
QUAN_VE_THEM = ("Quận 10",)
KHUNG_DU_DOAN = (0, 35)            # tỷ đồng. Khung cố định để hai tập dữ liệu vẽ ra so được với nhau
KHUNG_PHAN_DU = (-15, 25)
CAC_BAC = (1, 2, 3)

plt.rcParams.update({ten: CO_CHU for ten in (
    "font.size", "axes.labelsize", "xtick.labelsize", "ytick.labelsize", "legend.fontsize")})


# ---- Số liệu ----
@cache
def so_lieu():
    return json.loads(chung.SO_LIEU.read_text(encoding="utf-8"))


@cache
def du_lieu():
    tin = mh.doc_du_lieu()
    doi_chieu("số tin sau làm sạch", len(tin), so_lieu()["01-lam-sach"]["cuoi_cung"])
    return tin


@cache
def tap_xay_dung():
    """Phần dữ liệu dùng để chọn biến và fit. Phần để dành bị bỏ ngay tại đây."""
    tin = mh.chia_tap(du_lieu())[0]
    doi_chieu("số tin tập xây dựng", len(tin), so_lieu()["05-chon-bien"]["so_tin"]["xay_dung"])
    return tin


def doi_chieu(ten, tinh_duoc, da_ghi):
    """Báo lỗi khi số tính lại khác số đã ghi trong so-lieu.json."""
    if not np.isclose(tinh_duoc, da_ghi, rtol=1e-9, atol=0):
        raise ValueError(f"Lệch số liệu ở {ten}: tính được {tinh_duoc}, so-lieu.json ghi {da_ghi}")


def so_vn(so, le=2):
    """Viết số với dấu phẩy thập phân và dấu chấm hàng nghìn."""
    return f"{so:,.{le}f}".translate(str.maketrans(",.", ".,")).replace("-", "−")


def so_gon(so):
    """Như so_vn nhưng bỏ phần thập phân bằng 0, ví dụ 9,2 và 18."""
    return so_vn(so, 2).rstrip("0").rstrip(",")


def hinh_slide(**tuy_chon):
    return plt.subplots(figsize=KHO_SLIDE, dpi=DPI_SLIDE, **tuy_chon)


# ---- Hai hình phân phối giá ----
def ve_phan_phoi(day, gioi_han, moc_truc, nhan_truc, trung_vi, trung_binh):
    """KDE kèm hai vạch. `trung_vi`, `trung_binh` là cặp (vị trí vạch, nhãn)."""
    fig = plt.figure(figsize=KHO_SLIDE, dpi=DPI_SLIDE)
    ax = fig.add_axes(KHUNG_KDE)
    x = np.linspace(*gioi_han, num=512)
    y = gaussian_kde(day)(x)
    cao = y.max() / DINH_KDE
    ax.plot(x, y, color=MAU, linewidth=3)
    ax.fill_between(x, y, color=MAU, alpha=0.18, linewidth=0)
    for (vi_tri, nhan), mau, net, can, lech in (
        (trung_vi, MAU_CHU, "-", "right", -8), (trung_binh, MAU_HAI, "--", "left", 8),
    ):
        ax.axvline(vi_tri, color=mau, linewidth=3, linestyle=net)
        ax.annotate(nhan, (vi_tri, 0.97), xycoords=("data", "axes fraction"), xytext=(lech, 0),
                    textcoords="offset points", ha=can, va="top", color=mau, fontsize=CO_CHU_SO)
    ax.set(xlim=gioi_han, ylim=(0, cao), xlabel=nhan_truc, ylabel="Mật độ")
    ax.set_xticks(*moc_truc)
    # Hai hình khác đơn vị mật độ nên không ghi số, chỉ giữ lưới ở cùng vị trí.
    ax.set_yticks(np.linspace(0, cao, 5), [""] * 5)
    ax.tick_params(axis="y", length=0)
    return fig, ax


def ve_gia():
    gia = mh.gia_ty(du_lieu())
    so_do = so_lieu()["02-tham-do-don-bien"]["so_do"]["price_vnd"]
    doi_chieu("trung vị giá", gia.median() * mh.HE_SO_TY, so_do["median"])
    doi_chieu("trung bình giá", gia.mean() * mh.HE_SO_TY, so_do["mean"])
    can_phai = gia.quantile(PHAN_VI_TRUC_GIA)
    print(f"  Trục giá dừng ở {so_vn(can_phai, 1)} tỷ, {(gia > can_phai).sum()} tin ngoài khung")
    moc = np.arange(0, can_phai, 5)
    return ve_phan_phoi(
        gia, (0, can_phai), (moc, [so_vn(m, 0) for m in moc]), "Giá rao bán (tỷ đồng)",
        (gia.median(), f"Trung vị\n{so_gon(gia.median())} tỷ"),
        (gia.mean(), f"Trung bình\n{so_vn(gia.mean(), 0)} tỷ"),
    )[0]


def ve_log_gia():
    log_gia = mh.sang_log(mh.gia_ty(du_lieu()))
    doi_chieu("độ lệch của log giá", log_gia.skew(),
              so_lieu()["02-tham-do-don-bien"]["gia_va_log_gia"]["skew log giá"])
    moc = [1, 10, 100]
    le = 0.03 * (log_gia.max() - log_gia.min())
    gioi_han = log_gia.min() - le, mh.sang_log(moc[-1]) + 0.03
    # Trung bình của log giá đổi về tỷ đồng là trung bình nhân, khác trung bình cộng của giá.
    trung_vi, trung_binh = mh.tu_log(log_gia.median()), mh.tu_log(log_gia.mean())
    fig, ax = ve_phan_phoi(
        log_gia, gioi_han, (mh.sang_log(np.array(moc)), [str(m) for m in moc]),
        "Giá rao bán (tỷ đồng, thang log)",
        (log_gia.median(), f"Trung vị\n{so_gon(trung_vi)} tỷ"),
        (log_gia.mean(), f"Trung bình của log giá,\nđổi về tiền: {so_vn(trung_binh)} tỷ"),
    )
    moc_phu = np.array([0.5, 0.6, 0.7, 0.8, 0.9, *range(2, 10), *range(20, 100, 10)])
    ax.set_xticks(mh.sang_log(moc_phu), minor=True)
    ax.tick_params(axis="x", which="major", length=9, width=1.5)
    ax.tick_params(axis="x", which="minor", length=4)
    return fig


# ---- Giá theo loại hình nhà ----
def ve_loai_hinh():
    tin = du_lieu()
    nhom = sorted(mh.gia_ty(tin).groupby(tin["house_type"]), key=lambda cap: cap[1].median(), reverse=True)
    doi_chieu("số tin của bốn loại hình", sum(len(gia) for _, gia in nhom),
              so_lieu()["04-tham-do-bien-phan-loai"]["anova"]["house_type"]["bo_nhom_nho"]["price_vnd"]["n"])
    fig, ax = hinh_slide(layout="constrained")
    cao_hop = 0.42
    hop = ax.boxplot(
        [gia for _, gia in nhom], positions=range(len(nhom)), manage_ticks=False, orientation="horizontal",
        whis=1.5, widths=cao_hop, patch_artist=True, showfliers=False,
        medianprops={"color": MAU_CHU, "linewidth": 4}, whiskerprops={"linewidth": 1.5}, capprops={"linewidth": 1.5},
    )
    so_an = 0
    for i, (patch, (_, gia)) in enumerate(zip(hop["boxes"], nhom)):
        patch.set(facecolor=MAU, edgecolor=MAU, alpha=0.32)
        rau = np.concatenate([duong.get_xdata() for duong in hop["whiskers"][2 * i:2 * i + 2]])
        so_an += int(((gia < rau.min()) | (gia > rau.max())).sum())
        ax.annotate(f"{so_gon(gia.median())} tỷ", (gia.median(), i - cao_hop / 2), xytext=(0, 4),
                    textcoords="offset points", ha="center", va="bottom", color=MAU_CHU, fontsize=CO_CHU_SO)
    print(f"  Không vẽ {so_an} tin ngoại lệ")
    ax.set_yticks(range(len(nhom)), [f"{ten.replace(', mặt tiền', ',\nmặt tiền')}\n({so_vn(len(gia), 0)} tin)"
                                     for ten, gia in nhom])
    ax.set(xscale="log", xlim=(0.45, 70), ylim=(len(nhom) - 0.65, -0.72),
           xlabel="Giá rao bán (tỷ đồng, thang log)\nKhông vẽ các tin ngoại lệ")
    moc = [0.5, 1, 2, 5, 10, 20, 50]
    ax.set_xticks(moc, [so_gon(m) for m in moc])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.grid(False)
    return fig


# ---- Thêm dần từng biến ----
def ve_them_bien():
    muc = so_lieu()["05-chon-bien"]
    vong, so_chon = muc["them_dan_bien"], len(muc["bien_duoc_chon"])
    y = np.array([v["rmse"] for v in vong])
    x = np.arange(len(vong))
    fig = plt.figure(figsize=KHO_SLIDE, dpi=DPI_SLIDE)
    ax = fig.add_axes((0.105, 0.31, 0.885, 0.67))
    ax.plot(x, y, color=MAU_PHU, linewidth=3, zorder=2)
    ax.scatter(x[:so_chon], y[:so_chon], s=170, color=MAU, zorder=3)
    ax.scatter(x[so_chon:], y[so_chon:], s=130, color=MAU_PHU, zorder=3)
    ax.axvline(so_chon - 0.5, color=MAU_CHU, linewidth=2, linestyle="--")
    for i in range(so_chon):
        # Đường đi xuống nên phía dưới mỗi chấm trống, riêng chấm đầu dốc quá thì đặt số bên phải.
        lech, can, doc = ((14, 0), "left", "center") if i == 0 else ((0, -15), "center", "top")
        ax.annotate(so_vn(y[i]), (x[i], y[i]), xytext=lech, textcoords="offset points",
                    ha=can, va=doc, color=MAU_CHU)

    def ghi_ten(vi_tri, chu, hang):
        """Tên biến viết ngang, so le hai hàng để năm tên cạnh nhau không chồng lên nhau."""
        ax.annotate(chu, (vi_tri, 0), xytext=(0, -13 - 48 * hang), textcoords="offset points", ha="center", va="top",
                    arrowprops={"arrowstyle": "-", "color": MAU_VIEN, "linewidth": 1, "shrinkA": 0, "shrinkB": 0,
                                "relpos": (0.5, 1)})

    for i, v in enumerate(vong[:so_chon]):
        ten = v["ten"] if len(v["ten"]) < 9 else "\n".join(v["ten"].rsplit(" ", 1))
        ghi_ten(x[i], ten, i % 2)
    con_lai = x[so_chon:]
    ax.plot([con_lai[0] - 0.2, con_lai[-1] + 0.2], [-0.035] * 2, transform=ax.get_xaxis_transform(),
            color=MAU_VIEN, linewidth=2, clip_on=False)
    ax.annotate(f"{len(con_lai)} biến còn lại", (con_lai.mean(), 0), xytext=(0, -18), textcoords="offset points",
                ha="center", va="top")
    ax.set(xlim=(-0.55, x[-1] + 0.45), ylim=(0, 7.5), ylabel="RMSE (tỷ đồng)")
    ax.set_xticks(x, [""] * len(x))
    ax.tick_params(axis="x", length=0)
    ax.yaxis.set_major_locator(MultipleLocator(2))
    return fig


# ---- Hệ số của mô hình ----
def ve_he_so_bien_so():
    thay_doi = {dong["thay_doi"]: dong["phan_tram"] for dong in so_lieu()["06-mo-hinh"]["doc_he_so"]["bien_so"]}
    ten = ["Diện tích đất tăng 10%", "Thêm một tầng", "Thêm một phòng ngủ"]
    phan_tram = [thay_doi[t] for t in ten]
    fig, ax = hinh_slide(layout="constrained")
    thanh = ax.barh([t.replace("đất tăng", "đất\ntăng").replace("một phòng", "một\nphòng") for t in ten],
                    phan_tram, height=0.55, color=MAU)
    ax.bar_label(thanh, [f"+{so_vn(p, 1)}%" for p in phan_tram], padding=8, fontsize=26, color=MAU_CHU)
    ax.axvline(0, color=MAU_CHU, linewidth=1.5)
    ax.invert_yaxis()
    ax.yaxis.grid(False)
    ax.set_xlim(0, 11.4)
    ax.xaxis.set_major_locator(MultipleLocator(2))
    ax.xaxis.set_major_formatter(lambda gia_tri, _: so_vn(gia_tri, 0) + "%")
    ax.set_xlabel("Giá dự đoán đổi bao nhiêu phần trăm")
    return fig


def ve_he_so_quan():
    muc = so_lieu()["06-mo-hinh"]["doc_he_so"]
    moc = muc["quan_moc"]
    quan = [q for q in muc["quan"] if q["so_tin"] >= NGUONG_TIN_QUAN or q["ten"] in QUAN_VE_THEM]
    ten_gon = [q["ten"].replace("Thành phố", "TP.") if not q["ten"].startswith("Quận ") or q["ten"][5:].isdigit()
               else q["ten"].removeprefix("Quận ") for q in quan]
    fig, ax = hinh_slide(layout="constrained")
    thanh = ax.barh([f"{ten} ({q['so_tin']})" for ten, q in zip(ten_gon, quan)], [q["gap_nhom_moc"] for q in quan],
                    height=0.7, color=[MAU_PHU if q["ten"] == moc else MAU for q in quan])
    ax.bar_label(thanh, [so_vn(q["gap_nhom_moc"]) + (" (mốc)" if q["ten"] == moc else "") for q in quan],
                 padding=7, color=MAU_CHU, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    ax.axvline(1, color=MAU_CHU, linewidth=2, linestyle="--")
    ax.invert_yaxis()
    ax.yaxis.grid(False)
    ax.margins(y=0.015)
    ax.set_xlim(0, 2.2)
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    ax.xaxis.set_major_formatter(lambda gia_tri, _: so_vn(gia_tri, 1))
    ax.set_xlabel(f"Giá dự đoán gấp mấy lần {moc.removeprefix('Quận ')}")
    return fig


# ---- Phần dư ----
def ve_phan_du(gia_du_doan, phan_du, khung_x=KHUNG_DU_DOAN, khung_y=KHUNG_PHAN_DU):
    """Mỗi chấm là một tin. Nhận giá dự đoán và phần dư theo tỷ đồng, của tập dữ liệu nào cũng được."""
    gia_du_doan, phan_du = np.asarray(gia_du_doan), np.asarray(phan_du)
    trong = ((gia_du_doan >= khung_x[0]) & (gia_du_doan <= khung_x[1])
             & (phan_du >= khung_y[0]) & (phan_du <= khung_y[1]))
    print(f"  {len(trong)} tin, {(~trong).sum()} tin ngoài khung")
    fig, ax = hinh_slide(layout="constrained")
    ax.scatter(gia_du_doan, phan_du, s=34, alpha=0.3, color=MAU, linewidths=0)
    ax.axhline(0, color=MAU_HAI, linewidth=3.5, linestyle="--")
    ax.set(xlim=khung_x, ylim=khung_y, xlabel="Giá dự đoán (tỷ đồng)", ylabel="Phần dư (tỷ đồng)")
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_major_locator(MultipleLocator(5))
    for truc in (ax.xaxis, ax.yaxis):
        truc.set_major_formatter(lambda gia_tri, _: so_vn(gia_tri, 0))
    return fig


def ve_phan_du_xay_dung():
    tin = tap_xay_dung()
    gia = mh.gia_ty(tin)
    bien = mh.bien_da_chon()
    gia_du_doan = mh.tao_pipeline(bien).fit(tin[bien], gia).predict(tin[bien])
    da_ghi = next(dong for dong in so_lieu()["06-mo-hinh"]["thuoc_do_tren_tap_xay_dung"]["nam_bien"]
                  if dong["bac"] == 1 and dong["dang"].startswith("Log giá"))
    for ten, gia_tri in mh.tinh_sai_so(gia, gia_du_doan).items():
        doi_chieu(f"{ten} trên tập xây dựng", gia_tri, da_ghi[ten])
    return ve_phan_du(gia_du_doan, gia - gia_du_doan)


def ve_phan_du_kiem_tra():
    """Mô hình học trên tập xây dựng, phần dư vẽ trên các tin nó chưa thấy."""
    kiem_tra = mh.chia_tap(du_lieu())[1]
    gia = mh.gia_ty(kiem_tra)
    bien = mh.bien_da_chon()
    gia_du_doan = mh.tao_pipeline(bien).fit(tap_xay_dung()[bien], mh.gia_ty(tap_xay_dung())).predict(kiem_tra[bien])
    da_ghi = so_lieu()["07-danh-gia"]["kiem_tra_mo_hinh_chon"]
    doi_chieu("số tin tập kiểm tra", len(kiem_tra), da_ghi["so_tin"])
    for ten, gia_tri in mh.tinh_sai_so(gia, gia_du_doan).items():
        doi_chieu(f"{ten} trên tập kiểm tra", gia_tri, da_ghi["thuoc_do"][ten])
    return ve_phan_du(gia_du_doan, gia - gia_du_doan)


# ---- Sai số theo bậc ----
def ve_theo_bac():
    """RMSE trung vị của 15 lần đo trên phần đã học và phần chưa thấy. Tên hai đường ghi ngay cạnh đường."""
    theo_bac = so_lieu()["07-danh-gia"]["theo_bac"]
    bac = [dong["bac"] for dong in theo_bac]
    fig, ax = hinh_slide(layout="constrained")
    for khoa, ten, mau, cac_bac_ghi_so, lech, vi_tri_ten in (
        ("rmse_giu_ra_trung_vi", "Tin chưa thấy", MAU, (1, 5, 6), 13, (4.4, 11.3)),
        ("rmse_hoc_trung_vi", "Tin đã học", MAU_HAI, (1, 6), -13, (3.5, 2.35)),
    ):
        rmse = [dong[khoa] for dong in theo_bac]
        ax.plot(bac, rmse, "o-", color=mau, linewidth=4, markersize=11, clip_on=False, zorder=3)
        ax.text(*vi_tri_ten, ten, color=mau, fontsize=CO_CHU_SO, ha="center", va="center")
        for b in cac_bac_ghi_so:
            ax.annotate(so_vn(rmse[b - 1]), (b, rmse[b - 1]), xytext=(-12 if b == 5 else 0, lech),
                        textcoords="offset points", ha="right" if b == 5 else "center",
                        va="bottom" if lech > 0 else "top", color=mau, fontsize=CO_CHU_SO)
    ax.set(xlim=(0.6, 6.4), ylim=(0, 15), xlabel="Bậc của mô hình", ylabel="RMSE (tỷ đồng)")
    ax.set_xticks(bac)
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_major_formatter(lambda gia_tri, _: so_vn(gia_tri, 0))
    ax.xaxis.grid(False)
    return fig


# ---- Hình quy trình ----
def khung_ve(kho, dpi):
    """Khung phủ kín hình, đơn vị là point, nên tọa độ và cỡ chữ cùng một thước."""
    fig = plt.figure(figsize=kho, dpi=dpi)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, kho[0] * 72), ylim=(0, kho[1] * 72))
    ax.axis("off")
    return fig, ax


def ve_o(ax, x, y, rong, cao, dong_dau, cac_dong=(), nhan_manh=False, net="-", co_chu=CO_CHU_IN):
    """Ô có tâm (x, y). Dòng đầu đậm, các dòng sau thường. Ô nhấn mạnh có nền xanh."""
    ax.add_patch(FancyBboxPatch(
        (x - rong / 2, y - cao / 2), rong, cao, boxstyle=f"round,pad=0,rounding_size={co_chu * 0.35}",
        facecolor=MAU if nhan_manh else "white", edgecolor=MAU if nhan_manh else MAU_VIEN,
        linewidth=co_chu / 9, linestyle=net, zorder=2,
    ))
    dong_dau = [dong_dau] if isinstance(dong_dau, str) else dong_dau
    dong = [(chu, "bold") for chu in dong_dau] + [(chu, "normal") for chu in cac_dong]
    buoc = co_chu * 1.28
    for i, (chu, dam) in enumerate(dong):
        ax.text(x, y + ((len(dong) - 1) / 2 - i) * buoc, chu, ha="center", va="center_baseline", fontsize=co_chu,
                fontweight=dam, color="white" if nhan_manh else MAU_CHU, zorder=3)


def ve_mui_ten(ax, *diem, mau=MAU_CHU, day=1.2, net="-"):
    """Mũi tên gấp khúc đi qua các điểm, đầu nhọn ở điểm cuối."""
    than = DuongVe(diem)
    dau = day * 5
    if net != "-":  # vẽ rời đầu mũi tên để đầu không bị nét đứt
        ax.add_patch(FancyArrowPatch(path=than, arrowstyle="-", color=mau, linewidth=day, linestyle=net, zorder=1))
        than = DuongVe([tuple(np.array(diem[-1]) - _huong(diem) * dau), diem[-1]])
    ax.add_patch(FancyArrowPatch(
        path=than, arrowstyle="-|>,head_length=0.5,head_width=0.28", mutation_scale=dau * 2, color=mau,
        linewidth=day, joinstyle="miter", capstyle="butt", zorder=1,
    ))


def _huong(diem):
    vec = np.subtract(diem[-1], diem[-2])
    return vec / np.linalg.norm(vec)


def ve_quy_trinh_slide():
    muc_01, so_tin = so_lieu()["01-lam-sach"], so_lieu()["05-chon-bien"]["so_tin"]
    ti_le = round(100 * mh.TI_LE_KIEM_TRA)
    fig, ax = khung_ve(KHO_SLIDE, DPI_SLIDE)
    cao, y, ho = 92, 232, 25
    cac_o = [("Thu", "thập"), ("Làm", "sạch"), ("Thăm", "dò"), ("Chọn", "biến"), ("Xây mô", "hình"),
             ("Đánh", "giá"), ("Demo",)]
    rong = [88 if "Xây mô" in dong else 74 for dong in cac_o]
    trai = (KHO_SLIDE[0] * 72 - sum(rong) - ho * (len(rong) - 1)) / 2
    x = [trai + sum(rong[:i]) + ho * i + rong[i] / 2 for i in range(len(rong))]
    for x_o, rong_o, dong in zip(x, rong, cac_o):
        ve_o(ax, x_o, y, rong_o, cao, dong, co_chu=CO_CHU)
        if x_o != x[-1]:
            ve_mui_ten(ax, (x_o + rong_o / 2, y), (x_o + rong_o / 2 + ho, y), day=2.2)
    for i, so in ((0, muc_01["dau_vao"]), (1, muc_01["cuoi_cung"]), (3, so_tin["xay_dung"])):
        ax.text(x[i] - rong[i] / 2, y + cao / 2 + 10, f"{so_vn(so, 0)} tin", ha="left", va="bottom",
                fontsize=CO_CHU, color=MAU_CHU)
    y_nhanh, rong_nhanh, cao_nhanh = 75, 236, 78
    x_nhanh = (x[1] + x[5]) / 2
    ve_o(ax, x_nhanh, y_nhanh, rong_nhanh, cao_nhanh, f"{ti_le}% tin để riêng",
         (f"{so_vn(so_tin['kiem_tra'], 0)} tin",), nhan_manh=True, co_chu=CO_CHU_SO)
    ve_mui_ten(ax, (x[1], y - cao / 2), (x[1], y_nhanh), (x_nhanh - rong_nhanh / 2, y_nhanh), mau=MAU, day=3.5)
    ve_mui_ten(ax, (x_nhanh + rong_nhanh / 2, y_nhanh), (x[5], y_nhanh), (x[5], y - cao / 2), mau=MAU, day=3.5)
    return fig


def ve_quy_trinh_in():
    muc_01, muc_05 = so_lieu()["01-lam-sach"], so_lieu()["05-chon-bien"]
    so_tin = muc_05["so_tin"]
    ti_le = round(100 * mh.TI_LE_KIEM_TRA)
    so_doi_chieu = pd.read_csv(chung.DU_LIEU / "doi-chieu" / "doi-chieu.csv")["list_id"].nunique()
    fig, ax = khung_ve(KHO_IN, DPI_IN)
    rong_hinh, cao_hinh = KHO_IN[0] * 72, KHO_IN[1] * 72

    # Ba tầng: nhánh phụ ở trên cùng, rồi hai hàng của quy trình chính.
    cao = {"phu": 46, "tren": 46, "duoi": 59}
    y_phu = cao_hinh - 2 - cao["phu"] / 2
    y_tren = y_phu - cao["phu"] / 2 - 15 - cao["tren"] / 2
    y_duoi = 22 + cao["duoi"] / 2
    o = {}

    def dat(ma, x, y, rong, cao_o, dong_dau, cac_dong, **tuy_chon):
        ve_o(ax, x, y, rong, cao_o, dong_dau, cac_dong, **tuy_chon)
        o[ma] = {"x": x, "y": y, "trai": x - rong / 2, "phai": x + rong / 2, "tren": y + cao_o / 2, "duoi": y - cao_o / 2}

    def xep_hang(y, cao_o, cac_o):
        """Xếp các ô thành một hàng rộng hết khổ, khoảng hở giữa các ô bằng nhau."""
        ho = (rong_hinh - 2 - sum(rong for _, rong, *_ in cac_o)) / (len(cac_o) - 1)
        x = 1
        for ma, rong, dong_dau, cac_dong, *nhan_manh in cac_o:
            dat(ma, x + rong / 2, y, rong, cao_o, dong_dau, cac_dong, nhan_manh=bool(nhan_manh))
            x += rong + ho

    xep_hang(y_tren, cao["tren"], [
        ("A", 86, "Thu thập", ("API công khai", f"{so_vn(muc_01['dau_vao'], 0)} tin")),
        ("B", 98, "Làm sạch", (f"{len(muc_01['sau_tung_buoc'])} bước", f"{so_vn(muc_01['cuoi_cung'], 0)} tin TP.HCM")),
        ("D", 110, "Chia ngẫu nhiên", (f"{100 - ti_le}% / {ti_le}%",)),
        ("E", 92, "Tập xây dựng", (f"{so_vn(so_tin['xay_dung'], 0)} tin",)),
    ])
    xep_hang(y_duoi, cao["duoi"], [
        ("F", 80, "Tập kiểm tra", (f"{so_vn(so_tin['kiem_tra'], 0)} tin", "cất riêng"), True),
        ("G", 100, ("Chọn dạng biến", "và chọn biến"),
         ("kiểm tra chéo", f"{len(muc_05['ung_vien'])} → {len(muc_05['bien_duoc_chon'])} biến")),
        ("H", 76, "Xây mô hình", (f"bậc {', '.join(map(str, CAC_BAC))}", "trên log giá")),
        ("I", 70, "Đánh giá", ("RMSE, MAE,", "R², sai số", "phần trăm")),
        ("K", 72, "Demo", ("dự đoán", "một căn nhà")),
    ])
    dat("phu", 56, y_phu, 110, 32, ("Đối chiếu",), (f"{so_doi_chieu} tin với trang gốc",), net="--")
    dat("C", (o["B"]["x"] + o["D"]["x"]) / 2 + 30, y_phu, 122, cao["phu"], "Thăm dò",
        ("phân phối,", "tương quan, ANOVA"))

    for tu, toi in (("A", "B"), ("B", "D"), ("D", "E"), ("G", "H"), ("H", "I"), ("I", "K")):
        ve_mui_ten(ax, (o[tu]["phai"], o[tu]["y"]), (o[toi]["trai"], o[toi]["y"]))
    ve_mui_ten(ax, (o["A"]["x"], o["A"]["tren"]), (o["A"]["x"], o["phu"]["duoi"]), net="--")
    ve_mui_ten(ax, (o["B"]["x"], o["B"]["tren"]), (o["B"]["x"], y_phu), (o["C"]["trai"], y_phu))
    ve_mui_ten(ax, (o["C"]["phai"], y_phu), (o["E"]["x"], y_phu), (o["E"]["x"], o["E"]["tren"]), net="--")
    ax.text((o["C"]["phai"] + rong_hinh) / 2 + 2, y_phu + 5, "tiêu chí lọc biến", ha="center", va="bottom",
            fontsize=CO_CHU_IN, color=MAU_CHU)
    # Đường tới F đi cao hơn đường tới G, nên hai đường không cắt nhau.
    ho = o["D"]["duoi"] - o["G"]["tren"]
    y_f, y_g = o["D"]["duoi"] - ho * 0.25, o["D"]["duoi"] - ho * 0.5
    ve_mui_ten(ax, (o["D"]["x"], o["D"]["duoi"]), (o["D"]["x"], y_f), (o["F"]["x"], y_f), (o["F"]["x"], o["F"]["tren"]),
               mau=MAU, day=1.8)
    ve_mui_ten(ax, (o["E"]["x"], o["E"]["duoi"]), (o["E"]["x"], y_g), (o["G"]["x"], y_g), (o["G"]["x"], o["G"]["tren"]))
    ve_mui_ten(ax, (o["F"]["x"], o["F"]["duoi"]), (o["F"]["x"], 4), (o["I"]["x"], 4), (o["I"]["x"], o["I"]["duoi"]),
               mau=MAU, day=1.8)
    return fig


HINH_SLIDE = THUYET_TRINH / "hinh"
HINH = {  # tên gọi trên dòng lệnh: (hàm vẽ, file lưu)
    "quy-trinh": (ve_quy_trinh_slide, HINH_SLIDE / "quy-trinh.png"),
    "02-pp-price_vnd": (ve_gia, HINH_SLIDE / "02-pp-price_vnd.png"),
    "02-pp-log_gia": (ve_log_gia, HINH_SLIDE / "02-pp-log_gia.png"),
    "04-box-house_type": (ve_loai_hinh, HINH_SLIDE / "04-box-house_type.png"),
    "05-them-bien": (ve_them_bien, HINH_SLIDE / "05-them-bien.png"),
    "06-he-so-bien-so": (ve_he_so_bien_so, HINH_SLIDE / "06-he-so-bien-so.png"),
    "06-he-so-quan": (ve_he_so_quan, HINH_SLIDE / "06-he-so-quan.png"),
    "06-residual-da-bien-log-gia": (ve_phan_du_xay_dung, HINH_SLIDE / "06-residual-da-bien-log-gia.png"),
    "07-bac-rmse": (ve_theo_bac, HINH_SLIDE / "07-bac-rmse.png"),
    "07-residual-kiem-tra": (ve_phan_du_kiem_tra, HINH_SLIDE / "07-residual-kiem-tra.png"),
    "quy-trinh-in": (ve_quy_trinh_in, DO_AN / "bao-cao" / "hinh" / "quy-trinh.png"),
}


def main():
    for luong in (sys.stdout, sys.stderr):
        luong.reconfigure(encoding="utf-8")
    doc = argparse.ArgumentParser(description="Vẽ các hình cho slide và hình quy trình của báo cáo.")
    doc.add_argument("ten", nargs="*", metavar="tên hình", help="Bỏ trống để vẽ tất cả. Có: " + ", ".join(HINH))
    cac_ten = doc.parse_args().ten
    sai = [ten for ten in cac_ten if ten not in HINH]
    if sai:
        doc.error(f"không có hình {', '.join(sai)}. Có: {', '.join(HINH)}")
    for ten in cac_ten or HINH:
        print(ten)
        ham, file_hinh = HINH[ten]
        file_hinh.parent.mkdir(parents=True, exist_ok=True)
        fig = ham()
        fig.savefig(file_hinh, dpi="figure")
        plt.close(fig)


if __name__ == "__main__":
    main()
