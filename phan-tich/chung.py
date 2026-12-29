"""Đường dẫn, thiết lập hình và cách ghi số liệu dùng chung cho đồ án."""

import hashlib
import json
import re
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from filelock import FileLock
from IPython.display import Image, Markdown, display
from matplotlib.axis import Axis
from matplotlib.text import Text
from matplotlib.ticker import Formatter


PHAN_TICH = Path(__file__).resolve().parent
DO_AN = PHAN_TICH.parent
DU_LIEU = DO_AN / "du-lieu"
HINH = PHAN_TICH / "hinh"
SO_LIEU = PHAN_TICH / "so-lieu.json"
NHAN_DINH = DO_AN / "nhan-dinh.md"
TIEU_DE = re.compile(r"^(#{1,3})[ \t]+([^\n]+)$", re.MULTILINE)

plt.rcParams.update({
    "figure.figsize": (16, 9),
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#dddddd",
    "font.family": "DejaVu Sans",
    "font.size": 14,
    "figure.titlesize": 18,
    "figure.labelsize": 14,
    "axes.titlesize": 18,
    "axes.labelsize": 14,
    "xtick.labelsize": 14,
    "ytick.labelsize": 14,
    "legend.fontsize": 14,
    "legend.title_fontsize": 14,
    "savefig.dpi": 150,
    "savefig.facecolor": "white",
})


def doc_nhan_dinh():
    """Đọc các mục `### <mã hình>` trong nhan-dinh.md thành từ điển mã hình -> nội dung."""
    if not NHAN_DINH.exists():
        return {}
    nguon = NHAN_DINH.read_text(encoding="utf-8-sig")
    tieu_de = list(TIEU_DE.finditer(nguon))
    nhan_dinh = {}
    for i, muc in enumerate(tieu_de):
        if muc[1] == "###":
            diem_cuoi = tieu_de[i + 1].start() if i + 1 < len(tieu_de) else len(nguon)
            nhan_dinh[muc[2].strip()] = nguon[muc.end():diem_cuoi].strip()
    return nhan_dinh


def so_kieu_viet(chu):
    """Đổi dấu chấm thập phân thành dấu phẩy và gạch nối đứng trước số thành dấu trừ."""
    return re.sub(r"(?<!\w)-(?=\d)", "−", re.sub(r"(?<=\d)\.(?=\d)", ",", chu))


class TrucKieuViet(Formatter):
    """Bọc cách ghi nhãn sẵn có của trục, chỉ đổi kiểu viết số."""

    def __init__(self, goc):
        self.goc = goc

    def __call__(self, gia_tri, vi_tri=None):
        return so_kieu_viet(self.goc(gia_tri, vi_tri))

    def format_ticks(self, cac_gia_tri):
        return [so_kieu_viet(nhan) for nhan in self.goc.format_ticks(cac_gia_tri)]


def viet_so_kieu_viet(fig):
    """Đổi mọi số trong hình sang dấu phẩy thập phân. Dùng khi hình không có dấu chấm hàng nghìn."""
    fig.canvas.draw()
    for truc in fig.findobj(Axis):
        truc.set_major_formatter(TrucKieuViet(truc.get_major_formatter()))
    for chu in fig.findobj(Text):
        chu.set_text(so_kieu_viet(chu.get_text()))


def luu_hinh(fig, ma):
    """Lưu PNG, hiển thị chính PNG đó trong notebook, kèm nhận định của hình nếu đã có."""
    HINH.mkdir(parents=True, exist_ok=True)
    file_hinh = HINH / f"{ma}.png"
    fig.savefig(file_hinh)
    plt.close(fig)
    display(Image(filename=str(file_hinh)))
    nhan_dinh = doc_nhan_dinh().get(ma)
    if nhan_dinh:
        display(Markdown(nhan_dinh))


def gia_tri_json(gia_tri):
    if isinstance(gia_tri, np.ndarray):
        return gia_tri.tolist()
    if isinstance(gia_tri, np.floating):
        return float(gia_tri)
    if isinstance(gia_tri, np.generic):
        return gia_tri.item()
    raise TypeError(f"Kiểu {type(gia_tri).__name__} không ghi được vào JSON")


def ghi_json(path, noi_dung):
    van_ban = json.dumps(noi_dung, default=gia_tri_json, ensure_ascii=False, indent=2, allow_nan=False)
    tam = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False
        ) as file_tam:
            tam = Path(file_tam.name)
            file_tam.write(van_ban + "\n")
        tam.replace(path)
    finally:
        if tam is not None:
            tam.unlink(missing_ok=True)


def ghi_so_lieu(notebook, **so_lieu):
    """Cập nhật một khóa trong so-lieu.json, kể cả khi các notebook chạy đồng thời."""
    ma_khoa = hashlib.sha256(str(SO_LIEU.resolve()).encode("utf-8")).hexdigest()
    khoa = Path(tempfile.gettempdir()) / f"do-an-so-lieu-{ma_khoa}.lock"
    with FileLock(khoa, timeout=30):
        tat_ca = json.loads(SO_LIEU.read_text(encoding="utf-8")) if SO_LIEU.exists() else {}
        tat_ca[notebook] = so_lieu
        ghi_json(SO_LIEU, tat_ca)
