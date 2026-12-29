"""Phan dung chung: goi API cong khai cua Cho Tot (Nha Tot), nghi giua cac request,
ghi nhat ky tung request, va loc truong truoc khi luu.

Chi dung thu vien chuan de chay lai duoc tren moi may co Python 3.
"""
import csv
import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

DO_AN = Path(__file__).resolve().parent.parent
DU_LIEU = DO_AN / 'du-lieu'
THO = DU_LIEU / 'tho'
NHAT_KY_REQUEST = DU_LIEU / 'nhat-ky-request.csv'
FILE_DEM = DU_LIEU / 'dem-tin-theo-quan.json'
FILE_BANG_TRA = DU_LIEU / 'bang-tra-nhan.json'
FILE_TRUONG_LA = DU_LIEU / 'truong-la.json'

LIST_URL = 'https://gateway.chotot.com/v1/public/ad-listing'
DETAIL_URL = 'https://gateway.chotot.com/v1/public/ad-listing/{}'
REGIONS_URL = 'https://gateway.chotot.com/v2/public/chapy-pro/regions'

CATEGORY = 1020          # Nha o
AD_TYPES = 's,k'         # loai tin; chi giu type == 's' khi dung bang
CITIES = {'HCM': 13000, 'HN': 12000}
API_WINDOW = 10000       # moi truy van chi duyet duoc 10.000 tin dau
PAGE = 50                # so tin toi da moi request
USER_AGENT = 'Mozilla/5.0 (compatible; academic-research-script)'
VN_TZ = timezone(timedelta(hours=7))

# Truong duoc luu. Moi truong khac bi bo; ten truong la duoc ghi vao truong-la.json de xem xet.
KEEP = {
    # dinh danh tin, de bo trung va doi chieu voi tin goc
    'list_id', 'ad_id', 'category', 'type', 'state', 'status',
    # vi tri, khong co so nha
    'region_v2', 'region_name', 'region_name_v3', 'area_v2', 'area_name',
    'ward', 'ward_name', 'ward_name_v3', 'street_name', 'unique_street_id',
    'latitude', 'longitude', 'is_main_street',
    # dac diem can nha
    'house_type', 'size', 'living_size', 'width', 'length', 'floors', 'rooms', 'toilets',
    'property_legal_document', 'furnishing_sell', 'direction', 'pty_characteristics',
    'pty_project_name', 'projectid', 'pty_project_type', 'size_unit_string',
    # gia
    'price', 'price_string', 'is_price_not_valid', 'original_price', 'original_price_string',
    'price_diff', 'is_show_price_diff', 'price_million_per_m2',
    # thong tin tin dang, khong gan voi danh tinh nguoi dang
    'list_time', 'orig_list_time', 'number_of_images', 'contain_videos', 'has_video',
    'company_ad', 'protection_entitlement', 'is_sticky', 'sticky_ad_type',
}
# Truong da biet va co y bo: ca nhan, anh, mo ta tu do, so nha, toa do chi tiet, thong tin nguoi ban.
DROP_KNOWN = {
    'account_id', 'account_name', 'account_oid', 'full_name', 'phone', 'avatar', 'seller_info',
    'shop', 'shop_alias', 'image', 'images', 'thumbnail_image', 'webp_image', 'videos',
    'image_thumbnails', 'special_display_images', 'inspection_images', 'body', 'subject',
    'street_number', 'streetnumber_display', 'unitnumber_display', 'location', 'location_id',
    'pty_map', 'pty_map_v2', 'pty_map_modifier', 'date', 'average_rating',
    'average_rating_for_seller', 'total_rating', 'total_rating_for_seller', 'sold_ads',
    'is_shop_verified', 'is_zalo_show', 'cta_buttons', 'business_days', 'fee_type', 'job_tier',
    'label_campaigns', 'specific_service_offered', 'ad_features', 'ad_labels',
    'sticky_ad_platinum', 'stickyad_feature', 'special_display', 'pty_jupiter',
    'is_block_similar_ads_other_agent', 'category_name', 'region', 'area', 'project_oid',
    'pty_project_transaction_status', 'params', 'feature_params',
    'company_name', 'facebook_id', 'facebook_chat_only', 'phone_hidden',
    'address', 'detail_address', 'unitnumber', 'block', 'projectimages',
    # hiem: moi truong chi co o 1 trong 6.587 tin ngay 15/12/2026
    'property_back_condition', 'property_road_condition', 'street_id',
}


class Blocked(Exception):
    """API tra 403 hoac 429: phai dung ngay."""


def now_ms():
    return int(time.time() * 1000)


def stdout_utf8():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')


class Client:
    """Goi API tuan tu, nghi `delay` giay (cong ngau nhien toi 1 giay) giua cac request,
    ghi moi request vao nhat-ky-request.csv."""

    def __init__(self, phase, delay=3.0, max_requests=500):
        self.phase = phase
        self.delay = delay
        self.max_requests = max_requests
        self.count = 0
        self._last = 0.0
        DU_LIEU.mkdir(parents=True, exist_ok=True)
        new = not NHAT_KY_REQUEST.exists()
        self._log = open(NHAT_KY_REQUEST, 'a', encoding='utf-8', newline='')
        self._csv = csv.writer(self._log)
        if new:
            self._csv.writerow(['thoi_diem', 'pha', 'url', 'http', 'so_tin', 'total', 'ghi_chu'])

    def close(self):
        self._log.close()

    def _wait(self):
        gap = self.delay + random.random() - (time.monotonic() - self._last)
        if gap > 0:
            time.sleep(gap)

    def get(self, url, params=None, note=''):
        if self.count >= self.max_requests:
            raise RuntimeError(f'vuot gioi han {self.max_requests} request cua lan chay nay')
        full = url + ('?' + urllib.parse.urlencode(params) if params else '')
        for attempt in range(3):
            self._wait()
            self._last = time.monotonic()
            self.count += 1
            stamp = datetime.now(VN_TZ).isoformat(timespec='seconds')
            try:
                req = urllib.request.Request(full, headers={'User-Agent': USER_AGENT,
                                                            'Accept': 'application/json'})
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = json.loads(r.read().decode('utf-8'))
                    status = r.status
            except urllib.error.HTTPError as e:
                self._csv.writerow([stamp, self.phase, full, e.code, '', '', note])
                self._log.flush()
                if e.code in (403, 429):
                    raise Blocked(f'HTTP {e.code} tai {full}') from e
                if e.code >= 500 and attempt < 2:
                    time.sleep(15 * (attempt + 1))
                    continue
                raise
            except (urllib.error.URLError, TimeoutError) as e:
                self._csv.writerow([stamp, self.phase, full, 'loi-mang', '', '', f'{note} {e}'])
                self._log.flush()
                if attempt < 2:
                    time.sleep(15 * (attempt + 1))
                    continue
                raise
            n_ads = len(data.get('ads', [])) if isinstance(data, dict) else ''
            total = data.get('total', '') if isinstance(data, dict) else ''
            self._csv.writerow([stamp, self.phase, full, status, n_ads, total, note])
            self._log.flush()
            return data
        raise RuntimeError('khong toi duoc day')

    def listing(self, region_v2, area_v2=None, offset=0, limit=PAGE, note=''):
        params = {'cg': CATEGORY, 'st': AD_TYPES, 'region_v2': region_v2}
        if area_v2:
            params['area_v2'] = area_v2
        params.update({'limit': limit, 'o': offset})
        return self.get(LIST_URL, params, note)


def listing_labels(ad):
    """Nhan co san ngay trong tin cua API danh sach: {id truong: nhan}."""
    out = {}
    fp = ad.get('feature_params') or {}
    for block in fp.values() if isinstance(fp, dict) else []:
        for item in (block or {}).get('items', []) if isinstance(block, dict) else []:
            if isinstance(item, dict) and item.get('id') and item.get('value'):
                out[item['id']] = item['value']
    for item in ad.get('params') or []:
        if isinstance(item, dict) and item.get('id') and item.get('value'):
            out.setdefault(item['id'], item['value'])
    return out


def sanitize(ad, query, crawled_at, unknown):
    """Giu cac truong trong KEEP, lam tron toa do 3 chu so, gan nhan co san va thong tin truy van.
    Ten truong chua biet duoc dem vao `unknown`, gia tri cua chung khong duoc luu."""
    out = {k: ad[k] for k in KEEP if k in ad}
    for k in ('latitude', 'longitude'):
        if isinstance(out.get(k), (int, float)):
            out[k] = round(out[k], 3)
    out['_labels'] = listing_labels(ad)
    out['_query'] = query
    out['_crawled_at'] = crawled_at
    for k in ad:
        if k not in KEEP and k not in DROP_KNOWN:
            unknown[k] = unknown.get(k, 0) + 1
    return out


def save_unknown(unknown):
    old = json.loads(FILE_TRUONG_LA.read_text(encoding='utf-8')) if FILE_TRUONG_LA.exists() else {}
    for k, v in unknown.items():
        old[k] = old.get(k, 0) + v
    FILE_TRUONG_LA.write_text(json.dumps(old, ensure_ascii=False, indent=1, sort_keys=True),
                              encoding='utf-8')


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.part')
    with open(tmp, 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    tmp.replace(path)


def read_jsonl(path):
    with open(path, encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def raw_files(phase):
    folder = THO / phase
    return sorted(folder.glob('*.jsonl')) if folder.exists() else []
