"""Dung bang CSV tu du lieu tho cua mot pha: doi ma sang nhan, tinh cot suy ra.

Chi bo 2 loai dong chac chan khong dung: tin trung list_id (cung mot tin lay 2 lan)
va tin khong phai tin ban (type khac 's'). Moi viec lam sach khac de cho buoc lam sach.

Chay tu thu muc do an:
  python -I thu-thap/dung_bang.py thu-thu
  python -I thu-thap/dung_bang.py thu-du
"""
import argparse
import csv
import json
import math
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chotot import CITIES, DU_LIEU, FILE_BANG_TRA, VN_TZ, raw_files, read_jsonl, stdout_utf8

# Moc trung tam de tinh khoang cach. Doi o day neu chon moc khac.
CENTERS = {
    'HCM': (10.7725, 106.6981),   # Cho Ben Thanh, Quan 1
    'HN': (21.0287, 105.8524),    # Ho Hoan Kiem
}
CITY_BY_REGION = {v: k for k, v in CITIES.items()}

# (ten cot, nhom, kieu, giai thich). Nhom:
#   goc     truong lay tu tin dang, tinh vao so cot cua bo du lieu
#   suy-ra  tinh tu cac cot goc
#   phu     thong tin trung y voi cot khac, giu de gom nhom theo cach khac
#   tham-do chi dung de tham do, khong dua vao mo hinh vi lam ro ri bien muc tieu
#   meta    dinh danh, co kiem tra, khong phan tich
COLUMNS = [
    ('list_id', 'meta', 'Int', 'Mã tin trên Nhà Tốt, để đối chiếu với tin gốc'),
    ('city', 'goc', 'Object', 'Thành phố: HCM hoặc HN'),
    ('district', 'goc', 'Object', 'Quận, huyện theo địa giới trước khi sắp xếp'),
    ('ward', 'goc', 'Object', 'Phường, xã theo địa giới trước khi sắp xếp'),
    ('ward_new', 'phu', 'Object', 'Phường, xã theo địa giới sau khi sắp xếp'),
    ('street', 'goc', 'Object', 'Tên đường, không có số nhà'),
    ('lat', 'goc', 'Float', 'Vĩ độ, làm tròn 3 chữ số (khoảng 100 m)'),
    ('lon', 'goc', 'Float', 'Kinh độ, làm tròn 3 chữ số'),
    ('house_type', 'goc', 'Object', 'Loại hình nhà ở'),
    ('land_area_m2', 'goc', 'Float', 'Diện tích đất (m²), xấp xỉ ngang nhân dài'),
    ('living_area_m2', 'goc', 'Float', 'Diện tích sử dụng (m²). Người đăng ghi không thống nhất: có tin ghi bằng diện tích đất, có tin ghi tổng diện tích sàn'),
    ('width_m', 'goc', 'Float', 'Chiều ngang (m)'),
    ('length_m', 'goc', 'Float', 'Chiều dài (m)'),
    ('floors', 'goc', 'Int', 'Tổng số tầng'),
    ('bedrooms', 'goc', 'Int', 'Số phòng ngủ'),
    ('toilets', 'goc', 'Int', 'Số phòng vệ sinh'),
    ('legal_status', 'goc', 'Object', 'Giấy tờ pháp lý'),
    ('furnishing', 'goc', 'Object', 'Tình trạng nội thất'),
    ('direction', 'goc', 'Object', 'Hướng cửa chính'),
    ('is_main_street', 'goc', 'Int', 'Cờ is_main_street của API, chưa rõ nghĩa: nhiều tin nhà hẻm cũng có cờ này. Trống nếu tin không có'),
    ('features', 'goc', 'Object', 'Đặc điểm nhà, đất, nhiều giá trị cách nhau bởi dấu chấm phẩy'),
    ('project_name', 'goc', 'Object', 'Tên dự án, khu dân cư, nếu có'),
    ('is_broker', 'goc', 'Int', '1 nếu tin của môi giới hoặc doanh nghiệp'),
    ('n_images', 'goc', 'Int', 'Số ảnh của tin'),
    ('has_video', 'goc', 'Int', '1 nếu tin có video'),
    ('posted_at', 'goc', 'Datetime', 'Thời điểm đăng lần đầu, giờ Việt Nam'),
    ('refreshed_at', 'goc', 'Datetime', 'Thời điểm đẩy tin gần nhất, giờ Việt Nam'),
    ('price_vnd', 'goc', 'Int', 'Giá rao bán (VND), biến mục tiêu'),
    ('original_price_vnd', 'tham-do', 'Int', 'Giá trước lần đổi giá gần nhất (VND). Thường bằng đúng giá hiện tại nên không đưa vào mô hình'),
    ('price_per_m2_million', 'tham-do', 'Float', 'Giá trên m² do trang tính (triệu VND/m²)'),
    ('days_listed', 'suy-ra', 'Float', 'Số ngày từ lúc đăng lần đầu tới lúc thu thập'),
    ('price_reduced', 'suy-ra', 'Int', '1 nếu giá hiện tại thấp hơn giá trước đó'),
    ('dist_center_km', 'suy-ra', 'Float', 'Khoảng cách đường chim bay tới trung tâm thành phố (km)'),
    ('n_features', 'suy-ra', 'Int', 'Số đặc điểm nhà, đất được ghi'),
    # cac cot feat_<ten> 0/1 duoc chen o day theo bang tra
    ('is_price_not_valid', 'meta', 'Int', '1 nếu trang gắn cờ giá không hợp lệ'),
    ('ad_type', 'meta', 'Object', 'Loại tin của API, s là tin bán'),
    ('crawled_at', 'meta', 'Datetime', 'Thời điểm thu thập, giờ Việt Nam'),
]


def slug(text):
    t = unicodedata.normalize('NFD', text.replace('đ', 'd').replace('Đ', 'D'))
    t = ''.join(ch for ch in t if not unicodedata.combining(ch)).lower()
    out = ''.join(ch if ch.isalnum() else '_' for ch in t)
    while '__' in out:
        out = out.replace('__', '_')
    return out.strip('_')


def ts(ms):
    if not isinstance(ms, (int, float)) or ms <= 0:
        return ''
    return datetime.fromtimestamp(ms / 1000, VN_TZ).strftime('%Y-%m-%d %H:%M:%S')


def haversine_km(a, b):
    (la1, lo1), (la2, lo2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = p2 - p1, math.radians(lo2 - lo1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def num(v):
    return '' if v is None or v == '' else v


def flag(v):
    return '' if v is None else int(bool(v))


def feature_columns(lookup):
    chars = lookup.get('nhan', {}).get('pty_characteristics', {})
    cols = []
    for code, label in sorted(chars.items(), key=lambda kv: int(kv[0])):
        cols.append((code, 'feat_' + slug(label), label))
    return cols


def build_row(ad, lookup, feat_cols):
    lab = lookup.get('nhan', {})

    def label(field):
        v = ad.get(field)
        if v is None:
            return ''
        return lab.get(field, {}).get(str(v), f'ma_{v}')

    city = CITY_BY_REGION.get(ad.get('region_v2'), ad.get('_query', {}).get('city', ''))
    price, orig = ad.get('price'), ad.get('original_price')
    codes = [str(x) for x in ad.get('pty_characteristics') or []]
    lat, lon = ad.get('latitude'), ad.get('longitude')
    crawled = ad.get('_crawled_at')
    posted = ad.get('orig_list_time')
    row = {
        'list_id': ad.get('list_id'),
        'city': city,
        'district': ad.get('area_name', ''),
        'ward': ad.get('ward_name', ''),
        'ward_new': ad.get('ward_name_v3', ''),
        'street': ad.get('street_name', ''),
        'lat': num(lat), 'lon': num(lon),
        'house_type': label('house_type'),
        'land_area_m2': num(ad.get('size')),
        'living_area_m2': num(ad.get('living_size')),
        'width_m': num(ad.get('width')),
        'length_m': num(ad.get('length')),
        'floors': num(ad.get('floors')),
        'bedrooms': num(ad.get('rooms')),
        'toilets': num(ad.get('toilets')),
        'legal_status': label('property_legal_document'),
        'furnishing': label('furnishing_sell'),
        'direction': label('direction'),
        'is_main_street': flag(ad.get('is_main_street')),
        'features': '; '.join(lab.get('pty_characteristics', {}).get(c, f'ma_{c}') for c in codes),
        'project_name': ad.get('pty_project_name') or '',
        'is_broker': int(bool(ad.get('company_ad'))),
        'n_images': num(ad.get('number_of_images')),
        'has_video': int(ad.get('contain_videos') == 1 or bool(ad.get('has_video'))),
        'posted_at': ts(posted),
        'refreshed_at': ts(ad.get('list_time')),
        'price_vnd': num(price),
        'original_price_vnd': num(orig),
        'price_per_m2_million': num(ad.get('price_million_per_m2')),
        'days_listed': round((crawled - posted) / 86400000, 1) if crawled and posted else '',
        'price_reduced': int(bool(price and orig and orig > price)),
        'dist_center_km': (round(haversine_km((lat, lon), CENTERS[city]), 2)
                           if isinstance(lat, (int, float)) and isinstance(lon, (int, float)) and city in CENTERS
                           else ''),
        'n_features': len(codes),
        'is_price_not_valid': flag(ad.get('is_price_not_valid')),
        'ad_type': ad.get('type', ''),
        'crawled_at': ts(crawled),
    }
    for code, col, _ in feat_cols:
        row[col] = int(code in codes)
    return row


def header(feat_cols):
    names = [c[0] for c in COLUMNS]
    i = names.index('n_features') + 1
    return names[:i] + [c[1] for c in feat_cols] + names[i:]


def build(phase):
    lookup = json.loads(FILE_BANG_TRA.read_text(encoding='utf-8')) if FILE_BANG_TRA.exists() else {}
    feat_cols = feature_columns(lookup)
    raw = []
    for p in raw_files(phase):
        raw += read_jsonl(p)
    steps = {'so_tin_lay_ve': len(raw)}
    # bo trung list_id, giu ban thu sau cung
    latest = {}
    for ad in raw:
        k = ad.get('list_id')
        if k not in latest or ad.get('_crawled_at', 0) >= latest[k].get('_crawled_at', 0):
            latest[k] = ad
    steps['bo_trung_list_id'] = len(raw) - len(latest)
    ads = list(latest.values())
    sell = [a for a in ads if a.get('type') == 's']
    steps['bo_khong_phai_tin_ban'] = len(ads) - len(sell)
    steps['con_lai'] = len(sell)
    steps['theo_thanh_pho'] = {c: sum(1 for a in sell if CITY_BY_REGION.get(a.get('region_v2')) == c)
                               for c in CITIES}
    rows = [build_row(a, lookup, feat_cols) for a in sell]
    rows.sort(key=lambda r: (r['city'], r['district'], r['list_id']))
    out = DU_LIEU / f'nha-o-ban-{phase}.csv'
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=header(feat_cols))
        w.writeheader()
        w.writerows(rows)
    steps['thoi_diem'] = datetime.now(VN_TZ).isoformat(timespec='seconds')
    steps['file'] = out.name
    steps['ma_chua_co_nhan'] = sorted({v for r in rows for v in r.values() if isinstance(v, str) and 'ma_' in v})
    (DU_LIEU / f'dem-buoc-{phase}.json').write_text(json.dumps(steps, ensure_ascii=False, indent=1),
                                                    encoding='utf-8')
    return out, steps


def main():
    stdout_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument('phase', choices=['thu-thu', 'thu-du'])
    args = ap.parse_args()
    out, steps = build(args.phase)
    print(out)
    print(json.dumps(steps, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
