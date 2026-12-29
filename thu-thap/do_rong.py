"""Rút độ rộng hẻm, đường trước nhà từ tiêu đề và mô tả của tin.

Đi lại toàn bộ danh sách tin TP.HCM qua API, chỉ xét những tin đã có trong bộ dữ liệu sạch.
Tiêu đề và mô tả được đọc trong bộ nhớ rồi bỏ, chỉ con số độ rộng được lưu.

  thu       Đi hết các quận. Chạy lại thì bỏ qua quận đã xong. Ghi du-lieu/do-rong-duong.csv.
  tom-tat   Đếm lại kết quả và xét cổng dừng, không gọi mạng.

Chạy từ thư mục đồ án: python -I thu-thap/do_rong.py thu
"""
import argparse
import csv
import json
import random
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I không tự thêm thư mục script
from chotot import (API_WINDOW, CITIES, DU_LIEU, FILE_DEM, PAGE, VN_TZ, Blocked, Client,
                    stdout_utf8)

FILE_SACH = DU_LIEU / 'nha-o-ban-sach.csv'
FILE_DO_RONG = DU_LIEU / 'do-rong-duong.csv'
TEN_COT = ('list_id', 'road_width_m', 'road_type', 'district', 'crawled_at')

DO_RONG_HOP_LE = {'hem': (1, 30), 'duong': (2, 40)}   # mét, ngoài khoảng này thì coi là đọc nhầm
SO_DOAN_SOAT = 40                   # số đoạn trích ghi ra khi dùng --soat
CAN_CO_DO_RONG = 500                # cổng dừng: số tin có độ rộng
CAN_MOI_NHOM = 30                   # cổng dừng: số tin nhà hẻm trong mỗi nhóm độ rộng
NHOM_DO_RONG = (3, 5, 8)            # cận trên của các nhóm, nhóm cuối là từ 8 m trở lên

# Từ được phép đứng giữa "hẻm" và con số. Tên đường không nằm trong danh sách này, nên
# "đường Lê Văn Việt 30m" không bị đọc thành đường rộng 30 m.
TU_DEM = (r'xe hơi|xe tải|xe ba gác|ba gác|ô ?tô|oto|nhựa|bê ?tông|bt|trước nhà|trước mặt|trước cửa|'
          r'mặt tiền|vào|rộng|thông|lớn|to|đẹp|chuẩn|khoảng|hơn|tầm|gần|trên|quay đầu|tránh|né|nhau|bàn cờ|'
          r'nội bộ|trải|xh|xt|2 chiều')
# "đường Lê Đình Cẩn rộng 8m": tên đường được phép đứng giữa khi ngay sau nó là chữ "rộng".
TEN_DUONG = r'(?:(?<=đường)(?:\s+(?!nhà|đất|ngang|dài|dt|diện|mở)\w+){1,5}(?=\s+rộng))?'
MAU = re.compile(
    r'(?<!\w)(?P<loai>hẻm|hxh|hxt|ngõ|đường|lòng đường|mặt đường)'
    rf'{TEN_DUONG}'
    rf'(?:\s*(?:(?:{TU_DEM})(?!\w)|[:=~–-]))*\s*'
    r'(?P<so>\d{1,2}(?:[.,]\d)?)(?:\s*m?\s*[-–]\s*(?P<den>\d{1,2}(?:[.,]\d)?))?\s*'
    r'(?:mét|met|m)(?P<le>[13-9])?(?!\w)'                       # "3m5" là 3,5 m, "4m2" là mét vuông
    r'(?!\s*(?:x|×|\*|ngang|dài|vuông|ra|là ra|tới|đến)(?!\w))'  # kích thước nhà, khoảng cách
)
# Đứng ngay trước thì con số là khoảng cách, hoặc là con đường khác gần nhà.
MAU_BO = re.compile(r'(?:cách|mở rộng|ra|tới|đến|gần|sát|kế|thông|sau)\s+(?:\w+\s+){0,2}$')
SO_DIEN_THOAI = re.compile(r'(?:\+?84|0)(?:[\s.\-]*\d){8,10}')


def lam_phang(chu):
    """Chữ thường, gộp khoảng trắng, đưa chữ in đậm kiểu Unicode về chữ thường."""
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', chu or '')).lower()


def cac_do_rong(chu):
    """Mọi độ rộng đọc được trong một đoạn chữ đã làm phẳng: (loại, mét, vị trí)."""
    for khop in MAU.finditer(chu):
        if MAU_BO.search(chu[max(0, khop.start() - 25):khop.start()]):
            continue
        met = float(khop['so'].replace(',', '.'))
        if khop['den']:
            met = (met + float(khop['den'].replace(',', '.'))) / 2   # "4-5m" lấy trung bình
        elif khop['le']:
            met += int(khop['le']) / 10
        loai = 'duong' if 'đường' in khop['loai'] else 'hem'
        thap, cao = DO_RONG_HOP_LE[loai]
        if thap <= met <= cao:
            yield loai, round(met, 2), khop.span()


def chon_do_rong(tieu_de, mo_ta):
    """Độ rộng của lối vào nhà: ưu tiên hẻm hơn đường, tiêu đề hơn mô tả, chỗ nhắc đầu tiên.

    Trả về (mét, loại, đoạn chữ quanh chỗ khớp). Đoạn chữ chỉ để soát, không đưa vào bộ dữ liệu.
    """
    for loai_can in ('hem', 'duong'):
        for chu in (lam_phang(tieu_de), lam_phang(mo_ta)):
            for loai, met, (dau, cuoi) in cac_do_rong(chu):
                if loai == loai_can:
                    return met, loai, SO_DIEN_THOAI.sub(lambda so: '#' * len(so[0]), chu)[max(0, dau - 30):cuoi + 25]
    return '', '', ''


def doc_ket_qua():
    if not FILE_DO_RONG.exists():
        return []
    with open(FILE_DO_RONG, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def ghi_ket_qua(cac_dong):
    tam = FILE_DO_RONG.with_suffix('.csv.part')
    with open(tam, 'w', encoding='utf-8-sig', newline='') as f:
        ghi = csv.DictWriter(f, fieldnames=TEN_COT)
        ghi.writeheader()
        ghi.writerows(sorted(cac_dong, key=lambda dong: int(dong['list_id'])))
    tam.replace(FILE_DO_RONG)


def cmd_thu(args):
    with open(FILE_SACH, encoding='utf-8-sig', newline='') as f:
        quan_cua_tin = {dong['list_id']: dong['district'] for dong in csv.DictReader(f)}
    cac_quan = json.loads(FILE_DEM.read_text(encoding='utf-8'))['cities']['HCM']['areas']
    ket_qua = {dong['list_id']: dong for dong in doc_ket_qua()}
    quan_xong = {dong['district'] for dong in ket_qua.values()}

    soat, da_khop, chon_ngau_nhien = [], 0, random.Random(20261224)
    c = Client('do-rong', args.delay, max_requests=args.toi_da)
    try:
        for quan in cac_quan:
            if quan['name'] in quan_xong:
                continue
            cua_quan, o, tong = {}, 0, 1
            while o < min(tong, API_WINDOW):
                du_lieu = c.listing(CITIES['HCM'], quan['area_v2'], o, PAGE, note=f'HCM {quan["name"]}')
                tong = du_lieu.get('total') or 0
                luc = datetime.now(VN_TZ).strftime('%Y-%m-%d %H:%M:%S')
                for tin in du_lieu.get('ads', []):
                    list_id = str(tin.get('list_id'))
                    if quan_cua_tin.get(list_id) == quan['name']:
                        met, loai, doan = chon_do_rong(tin.get('subject'), tin.get('body'))
                        if args.soat and doan and list_id not in cua_quan:
                            # Lấy mẫu ngẫu nhiên đều dù chưa biết trước tổng số đoạn.
                            da_khop += 1
                            cho = len(soat) if len(soat) < SO_DOAN_SOAT else chon_ngau_nhien.randrange(da_khop)
                            if cho < SO_DOAN_SOAT:
                                soat[cho:cho + 1] = [f'{met} {loai} | {doan}']
                        cua_quan[list_id] = dict(zip(TEN_COT, (list_id, met, loai, quan['name'], luc)))
                if not du_lieu.get('ads'):
                    break
                o += PAGE
            ket_qua.update(cua_quan)
            ghi_ket_qua(ket_qua.values())
            print(f'{quan["name"]}: thấy lại {len(cua_quan)} tin, '
                  f'{sum(dong["road_width_m"] != "" for dong in cua_quan.values())} tin có độ rộng, '
                  f'{c.count} request', flush=True)
    except Blocked as loi:
        print('DỪNG: bị chặn. Chờ rồi chạy lại với --delay lớn hơn.', loi)
        sys.exit(2)
    finally:
        c.close()
        if args.soat:
            Path(args.soat).write_text('\n'.join(soat), encoding='utf-8')
    cmd_tom_tat(args)


def ten_nhom(met):
    duoi = 0
    for tren in NHOM_DO_RONG:
        if met < tren:
            return f'{duoi} đến dưới {tren} m' if duoi else f'dưới {tren} m'
        duoi = tren
    return f'từ {duoi} m'


def cmd_tom_tat(args):
    with open(FILE_SACH, encoding='utf-8-sig', newline='') as f:
        loai_nha = {dong['list_id']: dong['house_type'] for dong in csv.DictReader(f)}
    thay_lai = doc_ket_qua()
    co = [dong for dong in thay_lai if dong['road_width_m']]
    nha_hem = Counter(ten_nhom(float(dong['road_width_m'])) for dong in co
                      if 'hẻm' in loai_nha[dong['list_id']] and dong['road_type'] == 'hem')
    print(f'Bộ sạch {len(loai_nha)} tin, thấy lại {len(thay_lai)}, có độ rộng {len(co)}')
    print('Loại:', dict(Counter(dong['road_type'] for dong in co)))
    print('Nhà hẻm theo độ rộng hẻm:', dict(nha_hem))
    dat = len(co) >= CAN_CO_DO_RONG and len(nha_hem) == len(NHOM_DO_RONG) + 1 and min(nha_hem.values()) >= CAN_MOI_NHOM
    print('Cổng dừng:', 'ĐẠT' if dat else 'KHÔNG ĐẠT')


def main():
    stdout_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('lenh', choices=['thu', 'tom-tat'])
    ap.add_argument('--delay', type=float, default=3.0, help='giây nghỉ giữa các request (mặc định 3)')
    ap.add_argument('--toi-da', type=int, default=450, help='số request tối đa của lần chạy')
    ap.add_argument('--soat', metavar='FILE', help=f'ghi {SO_DOAN_SOAT} đoạn trích ngẫu nhiên để soát bằng mắt, soát xong thì xóa')
    args = ap.parse_args()
    {'thu': cmd_thu, 'tom-tat': cmd_tom_tat}[args.lenh](args)


if __name__ == '__main__':
    main()
