"""Lấy tiện ích quanh nhà từ OpenStreetMap và ghép vào từng tin của bộ dữ liệu sạch.

Hai lệnh, chạy theo thứ tự:
  tai   Tải các điểm tiện ích ở TP.HCM bằng một request. Ghi du-lieu/tien-ich-osm.csv.
  ghep  Tính khoảng cách và số điểm quanh từng tin, không cần mạng. Ghi du-lieu/tien-ich-theo-tin.csv.

Chạy từ thư mục đồ án: python -I thu-thap/tien_ich.py tai

Dữ liệu © những người đóng góp cho OpenStreetMap, giấy phép ODbL 1.0.
"""
import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I không tự thêm thư mục script
from chotot import DU_LIEU, NHAT_KY_REQUEST, VN_TZ, stdout_utf8
from dung_bang import haversine_km

OVERPASS_URL = 'https://overpass-api.de/api/interpreter'
USER_AGENT = 'academic-research-script/1.0'   # máy chủ Overpass từ chối tên kiểu trình duyệt
SO_DIEN_THOAI = re.compile(r'[\s\-]*\b0\d{9,10}\s*$')   # vài tiệm trên OSM ghi số điện thoại trong tên
FILE_SACH = DU_LIEU / 'nha-o-ban-sach.csv'
FILE_OSM = DU_LIEU / 'tien-ich-osm.csv'
FILE_THEO_TIN = DU_LIEU / 'tien-ich-theo-tin.csv'

# Khung tọa độ rộng hơn TP.HCM, để nhà sát ranh vẫn tìm được tiện ích ở bên kia ranh.
KHUNG = (10.30, 106.30, 11.22, 107.08)   # nam, tây, bắc, đông
BAN_KINH_KM = 1.0

# Nhóm tiện ích: (tên nhóm, khóa của OSM, các giá trị được nhận).
NHOM = [
    ('school', 'amenity', ('school', 'kindergarten')),
    ('university', 'amenity', ('university',)),
    ('hospital', 'amenity', ('hospital',)),
    ('market', 'amenity', ('marketplace',)),
    ('market', 'shop', ('supermarket',)),
    ('mall', 'shop', ('mall',)),
    ('convenience', 'shop', ('convenience',)),
    ('park', 'leisure', ('park',)),
    ('metro', 'station', ('subway',)),
]
TEN_NHOM = list(dict.fromkeys(nhom for nhom, _, _ in NHOM))
GA_CHUA_CHAY = {'Ga S10'}   # có trên bản đồ nhưng thuộc tuyến chưa vận hành


def cau_truy_van():
    dieu_kien = ''.join(f'nwr["{khoa}"~"^({"|".join(gia_tri)})$"];' for _, khoa, gia_tri in NHOM)
    khung = ','.join(str(so) for so in KHUNG)
    return f'[out:json][timeout:60][bbox:{khung}];({dieu_kien});out tags center;'


def nhom_cua(the):
    """Nhóm đầu tiên khớp, nên mỗi điểm chỉ được tính một lần."""
    for nhom, khoa, gia_tri in NHOM:
        if the.get(khoa) in gia_tri:
            return nhom
    return None


def goi_overpass(cau):
    """Gửi một câu truy vấn và ghi request vào nhật ký chung. Máy chủ quá tải (5xx) thì chờ rồi thử lại."""
    yeu_cau = urllib.request.Request(OVERPASS_URL, data=urllib.parse.urlencode({'data': cau}).encode(),
                                     headers={'User-Agent': USER_AGENT})
    for nghi in (10, 20, None):
        luc, du_lieu = datetime.now(VN_TZ).isoformat(timespec='seconds'), None
        try:
            with urllib.request.urlopen(yeu_cau, timeout=70) as tra_loi:
                ma, du_lieu = tra_loi.status, json.load(tra_loi)
            ghi_chu = f'OpenStreetMap, {len(du_lieu["elements"])} điểm tiện ích'
        except urllib.error.HTTPError as loi:
            ma, ghi_chu = loi.code, 'OpenStreetMap, lỗi'
        with open(NHAT_KY_REQUEST, 'a', encoding='utf-8', newline='') as f:
            csv.writer(f).writerow([luc, 'tien-ich', OVERPASS_URL, ma, '', '', ghi_chu])
        if du_lieu is not None:
            return du_lieu
        if ma < 500 or nghi is None:
            sys.exit(f'Overpass trả HTTP {ma}, chạy lại sau.')
        print(f'HTTP {ma}, chờ {nghi} giây')
        time.sleep(nghi)


def cmd_tai():
    du_lieu = goi_overpass(cau_truy_van())
    luc = datetime.now(VN_TZ).strftime('%Y-%m-%d %H:%M:%S')
    cac_dong = []
    for diem in du_lieu['elements']:
        the = diem.get('tags', {})
        nhom, ten = nhom_cua(the), SO_DIEN_THOAI.sub('', the.get('name', ''))
        toa_do = diem.get('center', diem)   # tòa nhà, khuôn viên thì lấy tâm
        if nhom is None or 'lat' not in toa_do or (nhom == 'metro' and ten in GA_CHUA_CHAY):
            continue
        cac_dong.append((nhom, ten, round(toa_do['lat'], 6), round(toa_do['lon'], 6), luc))
    cac_dong.sort(key=lambda dong: (TEN_NHOM.index(dong[0]), *dong[1:]))
    with open(FILE_OSM, 'w', encoding='utf-8-sig', newline='') as f:
        ghi = csv.writer(f)
        ghi.writerow(('group', 'name', 'lat', 'lon', 'crawled_at'))
        ghi.writerows(cac_dong)
    print('Dữ liệu OpenStreetMap cập nhật tới', du_lieu['osm3s']['timestamp_osm_base'])
    print(len(cac_dong), 'điểm:', dict(Counter(dong[0] for dong in cac_dong)))


def do_quanh(vi_tri, tien_ich):
    """Với mỗi nhóm: khoảng cách tới điểm gần nhất (km) và số điểm trong bán kính."""
    ket_qua = []
    for nhom in TEN_NHOM:
        khoang_cach = [haversine_km(vi_tri, diem) for diem in tien_ich[nhom]]
        ket_qua += [round(min(khoang_cach), 3), sum(km <= BAN_KINH_KM for km in khoang_cach)]
    return ket_qua


def cmd_ghep():
    tien_ich = {nhom: [] for nhom in TEN_NHOM}
    with open(FILE_OSM, encoding='utf-8-sig', newline='') as f:
        for dong in csv.DictReader(f):
            tien_ich[dong['group']].append((float(dong['lat']), float(dong['lon'])))
    with open(FILE_SACH, encoding='utf-8-sig', newline='') as f:
        cac_tin = [(dong['list_id'], dong['lat'], dong['lon']) for dong in csv.DictReader(f)]

    ten_cot = ['list_id']
    for nhom in TEN_NHOM:
        ten_cot += [f'dist_{nhom}_km', f'n_{nhom}_1km']
    da_tinh = {}   # nhiều tin trùng tọa độ nên chỉ tính một lần cho mỗi điểm
    with open(FILE_THEO_TIN, 'w', encoding='utf-8-sig', newline='') as f:
        ghi = csv.writer(f)
        ghi.writerow(ten_cot)
        for list_id, lat, lon in cac_tin:
            if not lat or not lon:
                ghi.writerow([list_id] + [''] * (len(ten_cot) - 1))
                continue
            if (lat, lon) not in da_tinh:
                da_tinh[lat, lon] = do_quanh((float(lat), float(lon)), tien_ich)
            ghi.writerow([list_id] + da_tinh[lat, lon])
    print(f'{len(cac_tin)} tin, {len(da_tinh)} tọa độ khác nhau, {len(ten_cot) - 1} cột tiện ích')


def main():
    stdout_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('lenh', choices=['tai', 'ghep'])
    {'tai': cmd_tai, 'ghep': cmd_ghep}[ap.parse_args().lenh]()


if __name__ == '__main__':
    main()
