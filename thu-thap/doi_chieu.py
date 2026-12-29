"""Chọn mẫu và lưu chữ hiển thị của tin Nhà Tốt để đối chiếu offline."""

import argparse
import csv
import json
import os
import random
import re
import subprocess
import sys
import time
import unicodedata
import uuid
from collections import Counter
from datetime import datetime
from decimal import Decimal
from itertools import takewhile
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chotot import DO_AN, DU_LIEU, FILE_BANG_TRA, VN_TZ, stdout_utf8


SEED = 20261215
CO_MAU = {'HCM': 28, 'HN': 12}
NGUON = DU_LIEU / 'nha-o-ban-thu-du.csv'
THU_MUC_TAM = DO_AN / '.temp' / 'doi-chieu'
FILE_MAU = THU_MUC_TAM / 'mau.json'
THU_MUC_CHU = THU_MUC_TAM / 'chu-trang'
PROFILE = THU_MUC_TAM / 'chromium'
FILE_TIN_KIEM_MA = THU_MUC_TAM / 'tin-kiem-ma.json'
KET_QUA = DU_LIEU / 'doi-chieu'
CHO_TRANG = 30
CHO_NGUOI = 300
TRANG_THAI = ('hien_thi', 'da_go', 'khong_mo_duoc')
NHOM_SO = ('khop', 'lech', 'chi_du_lieu', 'chi_trang', 'trong')

THONG_SO = re.compile(
    r'Diện tích (?:đất|sử dụng)|Loại hình nhà ở|Giấy tờ pháp lý|'
    r'Số phòng ngủ|Giá/m²|\d+\s*(?:tỷ|triệu)\b', re.I
)
TIN_DA_GO = re.compile(
    r'^(?:(?:rất tiếc[,!]?\s*)?tin(?: đăng)?(?: này)? (?:đã (?:bị )?'
    r'(?:gỡ(?: bỏ)?|xóa|ẩn|bán|hết hạn)|không (?:còn (?:hiển thị|tồn tại)|tồn tại))'
    r'|không tìm thấy tin(?: đăng)?)[.!]?$' , re.I | re.M
)
THU_THACH = re.compile(
    r'just a moment|attention required|verify (?:that )?you are human|'
    r'checking your browser|xác minh bạn là con người|'
    r'^(?:(?:http|error|lỗi)\s+)?403(?:\s+forbidden)?[.!]?$', re.I | re.M
)
QUA_NHIEU = re.compile(r'^(?:(?:http|error|lỗi)\s+)?429(?:\s+too many requests)?[.!]?$|^too many requests[.!]?$', re.I | re.M)
DIEN_THOAI = re.compile(
    r'(?<!\d)(?:(?:\(\+84\)|\+84|0084|84)[ .\-\u00a0]*|0)'
    r'(?:[35789](?:[ .\-\u00a0]*\d){8}|2(?:[ .\-\u00a0]*\d){9}'
    r'|1[2689](?:[ .\-\u00a0]*\d){8})(?!\d)'
)
GIA_BANG_SO = re.compile(r'[1-9]\d{0,2}(?:[., ]\d{3})+|[1-9]\d*')
DON_VI_TIEN = re.compile(r'^\s*(?:₫|đ\b|đồng\b|VND\b|tỷ\b|triệu\b)', re.I)
SO_AN_MOT_PHAN = re.compile(r'(Hiện số\s+)(\d[\d .-]*[×xX*•●]+)', re.I)
KY_TU_UTF16_LOI = re.compile(r'[\ud800-\udfff]')
SAI_SO = {
    'price_vnd': Decimal('1000000'),
    'land_area_m2': Decimal('0.01'),
    'width_m': Decimal('0.01'),
    'length_m': Decimal('0.01'),
    'floors': Decimal('0'),
    'bedrooms': Decimal('0'),
    'toilets': Decimal('0'),
}
COT_SO = (*SAI_SO, 'legal_status', 'house_type')
NHAN_VI_TRI = 'nhan_vi_tri_trang'
NHAN_NGUOI_DANG = 'nhan_nguoi_dang_trang'
NHAN_THOI_GIAN = 'nhan_thoi_gian_trang'
NHAN_THONG_SO = {
    'land_area_m2': ('Diện tích đất', 'Diện tích'),
    'width_m': ('Chiều ngang',),
    'length_m': ('Chiều dài',),
    'floors': ('Tổng số tầng', 'Số tầng'),
    'bedrooms': ('Số phòng ngủ',),
    'toilets': ('Số phòng vệ sinh',),
    'legal_status': ('Giấy tờ pháp lý',),
    'house_type': ('Loại hình nhà ở',),
    NHAN_VI_TRI: ('Vị trí nhà', 'Vị trí'),
    'dac_diem': ('Đặc điểm nhà/đất', 'Đặc điểm nhà, đất'),
}
NHAN_KHAC = ('Diện tích sử dụng', 'Giá/m²', 'Hướng cửa chính', 'Tình trạng nội thất',
             'Tình trạng bất động sản', 'Tình trạng nhà', 'Xem thêm', 'Thu gọn')
SO_VN = r'[0-9]+(?:[., \u00a0\u202f][0-9]+)*'
GIA_TRANG = re.compile(rf'({SO_VN})\s*(tỷ|tỉ|triệu|nghìn|ngàn|đồng|VND|đ|₫)', re.I)
HE_SO_GIA = {
    'tỷ': 10**9, 'tỉ': 10**9, 'triệu': 10**6, 'nghìn': 10**3, 'ngàn': 10**3,
    'đồng': 1, 'vnd': 1, 'đ': 1, '₫': 1,
}
DAU_THONG_SO = re.compile(r'^(?:Đặc điểm bất động sản|Thông tin chi tiết|Thông số bất động sản)$', re.I)
HET_THONG_SO = re.compile(r'^(?:Mô tả(?: chi tiết)?|Vị trí bất động sản|Bản đồ)$', re.I)
TIN_KHAC = re.compile(r'^(?:Xem thêm các .{0,3}Tin đăng tương tự.*|Tin đăng tương tự|'
                     r'Có thể bạn quan tâm|Tin đăng khác của (?:người bán|người đăng))$', re.I)
NHAN_NGUOI = re.compile(r'(?:Môi giới|Đối tác|Cá nhân|Chính chủ|Doanh nghiệp)', re.I)
NHAN_HOAT_DONG = re.compile(r'^(?:Đang hoạt động|Hoạt động(?:\s|$))', re.I)
NHAN_GIO = re.compile(r'(?:Cập nhật|Đã đăng|Đăng)(?: vào)?\s+(?:vừa xong|hôm nay|hôm qua|'
                      r'(?:\d+|một) (?:giây|phút|giờ|ngày|tuần|tháng|năm) trước|\d{1,2}/\d{1,2}/\d{4})', re.I)
VI_TRI = re.compile(r'(?:Nhà mặt phố, mặt tiền|Nhà ngõ, hẻm|Nhà mặt tiền|Nhà trong hẻm|Nhà trong ngõ|'
                    r'Mặt tiền|Mặt phố|Hẻm|Ngõ|Hẻm xe hơi|Hẻm ô tô|Hẻm xe tải)', re.I)


def ghi_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                            suffix='.part', delete=False) as output:
        tmp = Path(output.name)
        json.dump(data, output, ensure_ascii=False, indent=2)
        output.write('\n')
    tmp.replace(path)


def doc_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def doc_du_lieu():
    with NGUON.open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def chon():
    rows = doc_du_lieu()
    rng = random.Random(SEED)
    sample = []
    for city, count in CO_MAU.items():
        group = sorted((r for r in rows if r['city'] == city),
                       key=lambda r: (r['district'], int(r['list_id'])))
        size = len(group)
        if size < count:
            raise RuntimeError(f'{city} có {size} tin, dưới cỡ mẫu {count}.')
        # Chỉ số floor((offset + i*N)/n) biểu diễn bước N/n bằng số nguyên.
        # offset đều trên [0, N) cho mỗi dòng xác suất n/N.
        offset = rng.randrange(size)
        for i in range(count):
            row = group[(offset + i * size) // count]
            sample.append({key: row[key] for key in ('list_id', 'city', 'district')})
    if len({r['list_id'] for r in sample}) != len(sample):
        raise RuntimeError('Mẫu có mã tin trùng.')
    ghi_json(FILE_MAU, {'seed': SEED, 'tin': sample})
    print(f'Seed {SEED}. Mẫu {len(sample)} tin: {dict(Counter(r["city"] for r in sample))}.')
    print(f'Tin đầu: {sample[0]["list_id"]}. Danh sách: {FILE_MAU}')


def che_dien_thoai(text):
    def che(match):
        value = match.group()
        if GIA_BANG_SO.fullmatch(value) and DON_VI_TIEN.match(text[match.end():]):
            return value
        return '[đã che số điện thoại]'

    text = KY_TU_UTF16_LOI.sub('\ufffd', text)
    text = DIEN_THOAI.sub(che, text)
    return SO_AN_MOT_PHAN.sub(r'\1[đã che số điện thoại]', text)


def doc_trang(page, loi_playwright):
    # inner_text() lấy chữ đang hiển thị, kể cả khi tiêu đề chứa dấu xuống dòng.
    try:
        return (page.url, page.title(), page.locator('body').inner_text(timeout=1500),
                page.locator('h1:visible').count() > 0)
    except loi_playwright:
        # Sau khi người chạy thao tác, tài liệu cũ có thể biến mất giữa hai lần đọc.
        return page.url, '', '', False


def mo_thu_gon(page, loi_playwright):
    start = page.get_by_text(DAU_THONG_SO).filter(visible=True)
    end = page.get_by_text(HET_THONG_SO).filter(visible=True)
    controls = page.locator('button, [role="button"], a[href="#"]')
    controls = controls.filter(has_text=re.compile(r'^\s*Xem thêm\s*$', re.I), visible=True)
    try:
        if not start.count() or not end.count() or not controls.count():
            return False
        bounds = [start.first.element_handle(timeout=1500), end.first.element_handle(timeout=1500)]
        index = controls.evaluate_all('''(buttons, [start, end]) => buttons.findIndex(button =>
            (start.compareDocumentPosition(button) & Node.DOCUMENT_POSITION_FOLLOWING) &&
            (button.compareDocumentPosition(end) & Node.DOCUMENT_POSITION_FOLLOWING))''', bounds)
        if index < 0:
            return False
        controls.nth(index).click(timeout=1500)
    except loi_playwright:
        return False
    return True


def trang_thai_trang(list_id, url, title, body, has_heading, status):
    path = urlsplit(url)
    host = path.hostname or ''
    is_nhatot = host == 'nhatot.com' or host.endswith('.nhatot.com')
    current_id = re.search(r'/(\d+)\.htm/?$', path.path)
    if status == 429 or QUA_NHIEU.search(title) or QUA_NHIEU.search(body[:300]):
        return 'qua_nhieu'
    if status == 403 or THU_THACH.search(title) or THU_THACH.search(body[:400]):
        return 'thu_thach'
    if status in (404, 410) or ((is_nhatot or host == 'www.chotot.com') and TIN_DA_GO.search(body)):
        return 'da_go'
    if is_nhatot and current_id and current_id[1] == list_id and has_heading and THONG_SO.search(body):
        return 'hien_thi'
    if is_nhatot and not current_id and body.strip() and (
        path.path == '/' or path.path.startswith(('/mua-ban', '/thue', '/tim-kiem'))
    ):
        return 'da_go'
    return 'dang_tai'


def luu_trang(page, list_id, loi_playwright):
    print(f'Đang mở tin {list_id}.', flush=True)
    url_dau = f'https://www.chotot.com/{list_id}.htm'
    try:
        response = page.goto(url_dau, wait_until='commit', timeout=CHO_TRANG * 1000)
    except loi_playwright:
        response = None
    status = response.status if response is not None else None
    if status == 429:
        return {'list_id': list_id, 'trang_thai': 'khong_mo_duoc', 'url': che_dien_thoai(page.url),
                'tieu_de': '', 'chu': '', 'mo_luc': datetime.now(VN_TZ).isoformat(timespec='seconds'),
                'so_lan_thu_thach': 0, 'ly_do_dung': 'HTTP 429', 'da_bam_xem_them': False}

    # Chỉ dùng mã HTTP từ điều hướng ban đầu. Mọi lần kiểm sau đọc chữ trên cửa sổ.
    status_url = response.url if response is not None else ''
    deadline = time.monotonic() + CHO_TRANG
    han_cho = None
    attempts = 0
    da_xem_them = False
    truoc_khi_bam = None
    chi_tiet_tu = None
    ly_do_dung = ''
    while True:
        url, title, body, has_heading = doc_trang(page, loi_playwright)
        if url != status_url or (status == 403 and has_heading and THONG_SO.search(body)):
            status = None
        state = trang_thai_trang(list_id, url, title, body, has_heading, status)
        now = time.monotonic()
        if state == 'qua_nhieu':
            ly_do_dung = 'HTTP 429'
            break
        if truoc_khi_bam is not None and state in ('da_go', 'dang_tai') and url != truoc_khi_bam[0]:
            url, title, body = truoc_khi_bam
            state = 'hien_thi'
            break
        if state == 'thu_thach':
            if attempts and (han_cho is None or chi_tiet_tu is not None):
                attempts += 1
                ly_do_dung = 'Thử thách xuất hiện lại trên cùng tin.'
                break
            if han_cho is None:
                attempts += 1
                han_cho = now + CHO_NGUOI
                print(f'Tin {list_id} đang ở trang thử thách. Hãy thao tác trong cửa sổ Chromium. '
                      'Script sẽ tự kiểm tra trong tối đa 5 phút.', flush=True)
        elif state in ('hien_thi', 'da_go'):
            if chi_tiet_tu is None:
                chi_tiet_tu = now
            if now - chi_tiet_tu >= 2:
                if state == 'hien_thi' and not da_xem_them and mo_thu_gon(page, loi_playwright):
                    truoc_khi_bam = (url, title, body)
                    da_xem_them = True
                    chi_tiet_tu = now
                    continue
                break
        elif han_cho is None:
            chi_tiet_tu = None
        if han_cho is not None and now >= han_cho:
            ly_do_dung = 'Hết 5 phút chờ trang tin sau thử thách.'
            break
        if han_cho is None and now >= deadline:
            break
        # wait_for_timeout giữ Playwright xử lý các thao tác trên cửa sổ.
        try:
            page.wait_for_timeout(2000 if attempts else 700)
        except loi_playwright:
            if not page.is_closed():
                raise
            ly_do_dung = 'Cửa sổ đóng trước khi đọc xong tin.'
            break

    if ly_do_dung or state not in ('hien_thi', 'da_go'):
        state = 'khong_mo_duoc'
    return {'list_id': list_id, 'trang_thai': state, 'url': che_dien_thoai(url),
            'tieu_de': che_dien_thoai(title), 'chu': che_dien_thoai(body),
            'mo_luc': datetime.now(VN_TZ).isoformat(timespec='seconds'),
            'so_lan_thu_thach': attempts, 'ly_do_dung': ly_do_dung,
            'da_bam_xem_them': da_xem_them}


def mo_cac_tin(page, pending, loi_playwright):
    for index, list_id in enumerate(pending):
        if index:
            page.wait_for_timeout(random.randint(5000, 8000))
        result = luu_trang(page, list_id, loi_playwright)
        path = THU_MUC_CHU / f'{list_id}.json'
        if path.exists():
            stamp = datetime.now(VN_TZ).strftime('%Y%m%dT%H%M%S%f')
            ghi_json(THU_MUC_TAM / 'lan-mo' / f'{list_id}-{stamp}.json', doc_json(path))
        ghi_json(path, result)
        print(f'{list_id}: {result["trang_thai"]}', flush=True)
        if result['ly_do_dung']:
            print(result['ly_do_dung'], flush=True)
            return 2
    return 0


def mo_trong_chrome(playwright, pending, loi_playwright, profile):
    local = Path(os.environ['LOCALAPPDATA'])
    chrome_data = local / 'Google' / 'Chrome' / 'User Data'
    if not re.fullmatch(r'Default|Profile \d+', profile) or not (chrome_data / profile).is_dir():
        raise ValueError('Chỉ định thư mục profile có sẵn của Chrome, ví dụ "Profile 4".')
    port_file = chrome_data / 'DevToolsActivePort'
    if not port_file.is_file():
        raise RuntimeError('Chrome chưa cấp đầu kết nối DevTools cục bộ. Mở chrome://inspect/#remote-debugging.')
    parts = port_file.read_text(encoding='ascii').split()
    if len(parts) != 2 or not re.fullmatch(r'\d{1,5}', parts[0]) or not re.fullmatch(r'/devtools/browser/[0-9a-f-]+', parts[1], re.I):
        raise RuntimeError('Đầu kết nối DevTools cục bộ không đúng định dạng.')
    endpoint = f'ws://127.0.0.1:{parts[0]}{parts[1]}'
    roots = [Path(os.environ[key]) for key in ('ProgramFiles', 'ProgramFiles(x86)') if key in os.environ]
    candidates = (root / 'Google' / 'Chrome' / 'Application' / 'chrome.exe' for root in [*roots, local])
    chrome = next((path for path in candidates if path.is_file()), None)
    if chrome is None:
        raise RuntimeError('Không tìm thấy Google Chrome.')
    marker = f'dl01-{uuid.uuid4().hex}'
    target = f'{FILE_MAU.as_uri()}#{marker}'
    subprocess.Popen([str(chrome), f'--profile-directory={profile}', '--new-window', target])
    time.sleep(3)
    print('Đang xin Chrome cho phép kết nối Playwright. Bấm Allow khi thấy hộp thoại.', flush=True)
    try:
        browser = playwright.chromium.connect_over_cdp(endpoint, timeout=120_000, no_defaults=True)
    except loi_playwright as error:
        raise RuntimeError('Chrome chưa chấp nhận kết nối Playwright trong thời gian chờ.') from error
    pages = [page for context in browser.contexts for page in context.pages if urlsplit(page.url).fragment == marker]
    if len(pages) != 1:
        total = sum(len(context.pages) for context in browser.contexts)
        raise RuntimeError(f'Tìm thấy {len(pages)} tab đối chiếu trong số {total} tab Chrome. '
                           'Cần đúng một tab đã mở trong profile được chỉ định.')
    return mo_cac_tin(pages[0], pending, loi_playwright)


def mo_trang(limit, chrome_profile, thu_lai):
    from playwright.sync_api import Error, sync_playwright

    sample = doc_json(FILE_MAU)['tin'][:limit]
    ids = [row['list_id'] for row in sample]
    if thu_lai and thu_lai not in ids:
        raise ValueError('Mã tin đọc lại phải thuộc phạm vi mẫu đang mở.')
    pending = [list_id for list_id in ids if list_id == thu_lai or not (THU_MUC_CHU / f'{list_id}.json').exists()]
    if not pending:
        print('Các tin trong phạm vi đã có file chữ.')
        return 0
    with sync_playwright() as playwright:
        if chrome_profile:
            return mo_trong_chrome(playwright, pending, Error, chrome_profile)
        context = playwright.chromium.launch_persistent_context(str(PROFILE), headless=False)
        try:
            page = context.pages[0] if context.pages else context.new_page()
            return mo_cac_tin(page, pending, Error)
        finally:
            context.close()


def nhap_tay(args):
    path = Path(args.nhap_tay)
    sample_ids = {item['list_id'] for item in doc_json(FILE_MAU)['tin']}
    if FILE_TIN_KIEM_MA.exists():
        sample_ids.add(doc_json(FILE_TIN_KIEM_MA)['list_id'])
    if path.is_dir():
        if args.ma_tin or args.url_cuoi or args.tieu_de or args.mo_luc or args.trang_thai != 'hien_thi':
            raise ValueError('Khi nhập thư mục, mỗi tệp phải mang mã tin và chứa chữ của tin còn hiển thị.')
        for item in sorted(path.glob('*.txt')):
            luu_nhap_tay(item, args, sample_ids)
    else:
        luu_nhap_tay(path, args, sample_ids)


def luu_nhap_tay(path, args, sample_ids):
    list_id = args.ma_tin or path.stem
    if list_id not in sample_ids:
        raise ValueError('Tên tệp phải là mã tin trong mẫu hoặc mã của tin kiểm mã đã chọn.')
    if args.url_cuoi:
        url = urlsplit(args.url_cuoi)
        has_ad = url.hostname in ('nhatot.com', 'www.nhatot.com') and url.path.endswith(f'/{list_id}.htm')
        if args.trang_thai == 'hien_thi' and not has_ad:
            raise ValueError('URL của tin hiển thị phải là link Nhà Tốt có đúng mã tin.')
    opened = ''
    if args.mo_luc:
        opened = datetime.fromisoformat(args.mo_luc)
        if not opened.tzinfo:
            opened = opened.replace(tzinfo=VN_TZ)
        opened = opened.astimezone(VN_TZ).isoformat(timespec='seconds')
    body = path.read_text(encoding='utf-8-sig')
    if args.trang_thai == 'hien_thi' and not THONG_SO.search(body):
        raise ValueError('Tệp chữ của tin hiển thị chưa có khối thông số hoặc giá.')
    result = THU_MUC_CHU / f'{list_id}.json'
    if result.exists():
        old = doc_json(result)
        if old['trang_thai'] == 'hien_thi':
            print(f'Bỏ qua tin {list_id} vì đã có tệp chữ của trang hiển thị.')
            return
        stamp = datetime.now(VN_TZ).strftime('%Y%m%dT%H%M%S%f')
        ghi_json(THU_MUC_TAM / 'lan-mo' / f'{list_id}-{stamp}.json', old)
    ghi_json(result, {
        'list_id': list_id, 'trang_thai': args.trang_thai,
        'url': che_dien_thoai(args.url_cuoi), 'tieu_de': che_dien_thoai(args.tieu_de),
        'mo_luc': opened, 'chu': che_dien_thoai(body), 'nguon_chu': 'nhap_tay',
        'luu_luc': datetime.fromtimestamp(path.stat().st_mtime, VN_TZ).isoformat(timespec='seconds'),
    })
    print(f'Đã nhập chữ trang tin {list_id}: {result}')


def doc_mau_da_mo():
    sample = doc_json(FILE_MAU)
    source = {row['list_id']: row for row in doc_du_lieu()}
    found = []
    missing = []
    for item in sample['tin']:
        list_id = item['list_id']
        path = THU_MUC_CHU / f'{list_id}.json'
        if not path.is_file():
            missing.append(list_id)
            continue
        saved = doc_json(path)
        if saved['list_id'] != list_id or saved['trang_thai'] not in TRANG_THAI:
            raise ValueError(f'Tệp chữ không hợp lệ: {path}')
        found.append((source[list_id], saved))
    count = sum(saved['trang_thai'] == 'hien_thi' for _, saved in found)
    if missing or count < 30:
        raise RuntimeError(f'Mẫu có {count} tin hiển thị và {len(missing)} tin chưa có tệp. '
                           'Cần đủ trạng thái 40 tin và ít nhất 30 tin hiển thị.')
    return sample['seed'], source, found


def chon_tin_kiem_ma():
    _, source, found = doc_mau_da_mo()
    if any(data['toilets'] == '7' and saved['trang_thai'] == 'hien_thi' for data, saved in found):
        print('Mẫu có tin hiển thị với toilets = 7.')
        return
    if not FILE_TIN_KIEM_MA.exists():
        sample_ids = {data['list_id'] for data, _ in found}
        candidates = (r for r in source.values() if r['list_id'] not in sample_ids and r['toilets'] == '7')
        chosen = max(candidates, key=lambda r: (r['refreshed_at'], int(r['list_id'])), default=None)
        if chosen is None:
            raise RuntimeError('Không có tin ngoài mẫu chứa toilets = 7.')
        ghi_json(FILE_TIN_KIEM_MA, {key: chosen[key] for key in ('list_id', 'city', 'district')})
    list_id = doc_json(FILE_TIN_KIEM_MA)['list_id']
    print(f'Tin kiểm mã ngoài mẫu: https://www.chotot.com/{list_id}.htm')


def nhan_chuan(value):
    return ''.join(unicodedata.normalize('NFC', value).casefold().split())


def doc_so_vn(value):
    value = ''.join(value.split())
    if ',' in value:
        value = value.replace('.', '').replace(',', '.')
    elif re.fullmatch(r'\d{1,3}(?:\.\d{3})+', value):
        value = value.replace('.', '')
    return Decimal(value)


def doc_gia(value):
    match = GIA_TRANG.fullmatch(value)
    return doc_so_vn(match[1]) * HE_SO_GIA[match[2].casefold()] if match else None


def doc_gia_tri(field, value):
    if field == 'price_vnd':
        return doc_gia(value)
    if field in ('land_area_m2', 'width_m', 'length_m'):
        unit = 'm[²2]' if field == 'land_area_m2' else 'm'
        match = re.fullmatch(rf'({SO_VN})(?:\s*{unit})?', value, re.I)
        return doc_so_vn(match[1]) if match else None
    if field in ('floors', 'bedrooms', 'toilets'):
        suffix = r'(?:\s*(?:tầng|phòng(?: ngủ| vệ sinh)?|PN|WC))?'
        match = re.fullmatch(rf'(\d+){suffix}', value, re.I)
        if match:
            return Decimal(match[1])
        match = re.fullmatch(rf'(?:nhiều hơn|hơn|trên|>)\s*(\d+){suffix}', value, re.I)
        cutoff = {'bedrooms': 10, 'toilets': 6}.get(field)
        return Decimal(cutoff + 1) if match and cutoff is not None and int(match[1]) == cutoff else None
    return nhan_chuan(value)


def gia_hien_tai(header, footer):
    prices = {doc_gia(line): line for line in header if GIA_TRANG.fullmatch(line)}
    if len(prices) <= 1:
        return next(iter(prices.values()), '')
    for idx, line in enumerate(header[:-1]):
        if nhan_chuan(line.rstrip(':')) in ('giábán', 'giáhiệntại') and doc_gia(header[idx + 1]) is not None:
            return header[idx + 1]
    # Bar thông tin của tin đang mở lặp lại giá hiện tại sau khối Chat nhanh.
    chat = next((i for i, line in enumerate(footer) if line.casefold() == 'chat nhanh:'), None)
    if chat is not None:
        repeated = {doc_gia(line) for line in footer[chat+1:chat+15] if GIA_TRANG.fullmatch(line)}
        common = prices.keys() & repeated
        if len(common) == 1:
            return prices[common.pop()]
    raise ValueError('Có nhiều giá ở đầu tin, chưa xác định duy nhất được giá hiện tại từ chữ đã lưu.')


def doc_cap_nhan(lines):
    keys = {nhan_chuan(label) for choices in NHAN_THONG_SO.values() for label in choices}
    keys.update(nhan_chuan(label) for label in NHAN_KHAC)
    feature_keys = {nhan_chuan(label) for label in NHAN_THONG_SO['dac_diem']}
    cells = {}
    for index, line in enumerate(lines):
        label, _, inline = line.partition(':')
        key = nhan_chuan(label)
        if key not in keys:
            continue
        value = inline.strip()
        if not value and index + 1 < len(lines):
            following = lines[index + 1]
            if nhan_chuan(following.partition(':')[0]) not in keys:
                value = following
        if value and key in feature_keys:
            rest = lines[index + (1 if inline.strip() else 2):]
            tags = takewhile(lambda item: nhan_chuan(item.partition(':')[0]) not in keys, rest)
            value = '\n'.join([value, *tags])
        if value and key in cells and nhan_chuan(cells[key]) != nhan_chuan(value):
            raise ValueError(f'Nhãn {label!r} xuất hiện với hai giá trị trong khối thông số.')
        if value:
            cells[key] = value
    return cells


def nhan_nguoi_dang(footer):
    contact = next((i for i, line in enumerate(footer) if line.lower().startswith('hiện số')), len(footer))
    activity = next((i for i, line in enumerate(footer[:contact]) if NHAN_HOAT_DONG.match(line)), None)
    # Trong chữ trang, nhãn loại người đăng nằm sát trạng thái hoạt động hoặc cụm nút liên hệ.
    start = max(0, activity - 5 if activity is not None else contact - 12)
    end = min(contact, activity + 2) if activity is not None else contact
    return ' / '.join(dict.fromkeys(line for line in footer[start:end] if NHAN_NGUOI.fullmatch(line)))


def doc_truong(body, lookup):
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    start = next((i for i, line in enumerate(lines) if DAU_THONG_SO.fullmatch(line)), None)
    if start is None:
        raise ValueError('Chữ của tin hiển thị thiếu tiêu đề khối thông số.')
    related = next((i for i in range(start+1, len(lines)) if TIN_KHAC.fullmatch(lines[i])), len(lines))
    end = next((i for i in range(start+1, related) if HET_THONG_SO.fullmatch(lines[i])), related)
    cells = doc_cap_nhan(lines[start+1:end])
    fields = {}
    for field, labels in NHAN_THONG_SO.items():
        fields[field] = next((cells[label] for label in map(nhan_chuan, labels) if label in cells), '')

    # Chỉ xuất nhãn phân loại đã kiểm. Nhãn bất ngờ cần đọc lại trước khi đưa vào git.
    for field, lookup_key in (('legal_status', 'property_legal_document'), ('house_type', 'house_type')):
        allowed = {nhan_chuan(label) for label in lookup[lookup_key].values()}
        if fields[field] and nhan_chuan(fields[field]) not in allowed:
            raise ValueError(f'Cần kiểm nhãn mới ở cột {field} trước khi xuất bảng.')

    features = fields.pop('dac_diem').splitlines()
    position = next((value for value in (fields[NHAN_VI_TRI], *features, fields['house_type'])
                     if VI_TRI.fullmatch(value)), '')
    fields[NHAN_VI_TRI] = position
    fields['price_vnd'] = gia_hien_tai(lines[:start], lines[end:related])
    fields[NHAN_NGUOI_DANG] = nhan_nguoi_dang(lines[end:related])
    fields[NHAN_THOI_GIAN] = next((line for line in lines[:start] if NHAN_GIO.fullmatch(line)), '')
    return fields


def ket_qua_truong(field, data, rendered):
    if not rendered:
        return 'chi_du_lieu' if data else 'trong'
    value = doc_gia_tri(field, rendered)
    if value is None:
        raise ValueError(f'Cần kiểm định dạng hiển thị của cột {field}.')
    if not data:
        return 'chi_trang'
    if field in SAI_SO:
        match = abs(Decimal(data) - value) <= SAI_SO[field]
    else:
        match = nhan_chuan(data) == value
    return 'khop' if match else 'lech'


def dong_doi_chieu(data, saved, lookup):
    row = {key: data[key] for key in ('list_id', 'city', 'district')}
    row.update({key: saved[key] for key in ('trang_thai', 'mo_luc')})
    try:
        fields = doc_truong(saved['chu'], lookup) if saved['trang_thai'] == 'hien_thi' else {}
        for field in COT_SO:
            value = fields.get(field, '')
            row[f'{field}_du_lieu'] = data[field]
            row[f'{field}_trang'] = value
            row[f'{field}_ket_qua'] = ket_qua_truong(field, data[field], value)
    except (ValueError, ArithmeticError) as error:
        raise ValueError(f'Tin {data["list_id"]}: {error}') from error
    row['is_main_street_du_lieu'] = data['is_main_street']
    row[NHAN_VI_TRI] = fields.get(NHAN_VI_TRI, '')
    row['is_broker_du_lieu'] = data['is_broker']
    row[NHAN_NGUOI_DANG] = fields.get(NHAN_NGUOI_DANG, '')
    row[NHAN_THOI_GIAN] = fields.get(NHAN_THOI_GIAN, '')
    return row


def bang_md(columns, rows):
    def line(values):
        cells = [str(value).replace('|', r'\|').replace('\n', ' ') if value != '' else '(trống)'
                 for value in values]
        return '| ' + ' | '.join(cells) + ' |'

    return '\n'.join([line(columns), line(['---'] * len(columns)), *(line(row) for row in rows)])


def tile(counts):
    hit = counts['khop']
    total = hit + counts['lech']
    return f'{hit}/{total} ({hit / total:.2%})' if total else '0/0 (không tính được)'


def viet_bao_cao(rows, seed, kiem_ma):
    days = sorted({r['mo_luc'][:10] for r in rows if r['mo_luc']})
    missing_dates = sum(not r['mo_luc'] for r in rows)
    states = Counter((r['city'], r['trang_thai']) for r in rows)
    by_city = [(city, *(states[city, status] for status in TRANG_THAI)) for city in CO_MAU]
    by_city.append(('Tổng', *(sum(states[city, status] for city in CO_MAU) for status in TRANG_THAI)))
    counts = {field: Counter(r[f'{field}_ket_qua'] for r in rows) for field in COT_SO}
    counts['Chung'] = sum(counts.values(), Counter())
    rates = [(field, *(c[key] for key in NHOM_SO), tile(c)) for field, c in counts.items()]
    mismatches = [(r['list_id'], f, r[f'{f}_du_lieu'], r[f'{f}_trang'], r[NHAN_THOI_GIAN])
                  for r in rows for f in COT_SO if r[f'{f}_ket_qua'] == 'lech']
    visible = [r for r in rows if r['trang_thai'] == 'hien_thi']
    position = Counter((r['is_main_street_du_lieu'], r['house_type_du_lieu'], r[NHAN_VI_TRI]) for r in visible)
    seller = Counter((r['is_broker_du_lieu'], r[NHAN_NGUOI_DANG]) for r in visible)
    sections = [
        '# Đối chiếu với tin gốc trên Nhà Tốt',
        f'Ngày mở trang đã ghi nhận theo giờ Việt Nam: {", ".join(days) or "chưa có"}. '
        f'Seed `{seed}`. Mẫu {len(rows)} tin. Số tin thiếu thời điểm mở: {missing_dates}.',
        '## Trạng thái theo thành phố',
        bang_md(('Thành phố', *TRANG_THAI), by_city),
        '## Tỷ lệ khớp theo trường',
        'Bảng đếm kết quả trên toàn mẫu. Tin không có chữ trang để so được tính vào '
        '`chi_du_lieu` hoặc `trong` tùy trường. Tỷ lệ khớp bằng số ô `khop` chia cho '
        'tổng số ô `khop` và `lech`.',
        bang_md(('Trường', *NHOM_SO, 'Tỷ lệ khớp'), rates),
        '## Các tin có giá trị lệch',
        bang_md(('Mã tin', 'Trường', 'Dữ liệu', 'Trang', 'Nhãn thời gian'), mismatches)
        if mismatches else 'Không có giá trị lệch.',
        '## Nhãn vị trí của tin còn hiển thị',
        bang_md(('is_main_street', 'house_type', 'Nhãn trên trang', 'Số tin'),
                [(*keys, n) for keys, n in sorted(position.items())]),
        '## Nhãn người đăng của tin còn hiển thị',
        bang_md(('is_broker', 'Nhãn trên trang', 'Số tin'), [(*keys, n) for keys, n in sorted(seller.items())]),
    ]
    if kiem_ma:
        sections += ['## Tin kiểm mã phòng vệ sinh ngoài mẫu',
                     bang_md(('Mã tin', 'Trạng thái', 'toilets', 'Nhãn trên trang'), [kiem_ma])]
    elif any(row['trang_thai'] == 'hien_thi' and row['toilets_du_lieu'] == '7' for row in rows):
        sections += ['## Nhãn phòng vệ sinh của tin trong mẫu có mã 7',
                     bang_md(('Mã tin', 'toilets', 'Nhãn trên trang'), [
                         (row['list_id'], '7', row['toilets_trang']) for row in rows
                         if row['trang_thai'] == 'hien_thi' and row['toilets_du_lieu'] == '7'
                     ])]
    return '\n\n'.join(sections) + '\n'


def so_khop():
    seed, source, found = doc_mau_da_mo()
    lookup = doc_json(FILE_BANG_TRA)['nhan']
    rows = [dong_doi_chieu(data, saved, lookup) for data, saved in found]
    kiem_ma = None
    if not any(data['toilets'] == '7' and saved['trang_thai'] == 'hien_thi' for data, saved in found):
        if not FILE_TIN_KIEM_MA.is_file():
            raise RuntimeError('Chưa có tin kiểm mã ngoài mẫu. Chạy chon --kiem-ma-toilets để chọn tin.')
        list_id = doc_json(FILE_TIN_KIEM_MA)['list_id']
        path = THU_MUC_CHU / f'{list_id}.json'
        if not path.is_file():
            raise RuntimeError(f'Chưa có tệp chữ của tin kiểm mã {list_id}.')
        saved = doc_json(path)
        fields = doc_truong(saved['chu'], lookup) if saved['trang_thai'] == 'hien_thi' else {}
        kiem_ma = (list_id, saved['trang_thai'], source[list_id]['toilets'], fields.get('toilets', ''))
    markdown = viet_bao_cao(rows, seed, kiem_ma)
    KET_QUA.mkdir(parents=True, exist_ok=True)
    csv_path = KET_QUA / 'doi-chieu.csv'
    report_path = KET_QUA / 'ty-le-khop.md'
    with NamedTemporaryFile(mode='w', encoding='utf-8-sig', newline='', dir=KET_QUA,
                            suffix='.part', delete=False) as output:
        temp_csv = Path(output.name)
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with NamedTemporaryFile(mode='w', encoding='utf-8', dir=KET_QUA, suffix='.part', delete=False) as output:
        temp_report = Path(output.name)
        output.write(markdown)
    temp_csv.replace(csv_path)
    temp_report.replace(report_path)
    print(f'Đã đối chiếu {len(rows)} tin. Kết quả nằm ở {KET_QUA}.')


def main():
    stdout_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='lenh', required=True)
    selection = commands.add_parser('chon', help='Chọn mẫu cố định gồm 40 tin')
    selection.add_argument('--kiem-ma-toilets', action='store_true', help='Chọn một tin kiểm mã ngoài mẫu khi cần')
    browser = commands.add_parser('mo-trang', help='Mở tin bằng Chromium có cửa sổ')
    mode = browser.add_mutually_exclusive_group()
    mode.add_argument('--gioi-han', type=int, choices=range(1, 41), metavar='N',
                      help='Chỉ xét N tin đầu trong mẫu')
    mode.add_argument('--nhap-tay', metavar='TỆP_HOẶC_THƯ_MỤC', help='Nhập chữ đã sao chép từ trình duyệt')
    browser.add_argument('--ma-tin', default='', help='Mã tin nếu tên tệp chữ dùng tên khác')
    browser.add_argument('--chrome-profile', metavar='TEN', help='Dùng tab Chrome đã được cấp quyền CDP trong profile này')
    browser.add_argument('--thu-lai', metavar='MA_TIN', help='Đọc lại đúng tin có bản lưu cần sửa')
    browser.add_argument('--url-cuoi', default='', help='URL cuối của tin nhập tay')
    browser.add_argument('--tieu-de', default='', help='Tiêu đề của tin nhập tay')
    browser.add_argument('--mo-luc', default='', help='Thời điểm mở tin nhập tay theo ISO 8601')
    browser.add_argument('--trang-thai', choices=TRANG_THAI, default='hien_thi')
    commands.add_parser('so-khop', help='Đối chiếu offline và ghi bảng kết quả')
    args = parser.parse_args()
    if args.lenh == 'chon':
        chon_tin_kiem_ma() if args.kiem_ma_toilets else chon()
        return 0
    if args.lenh == 'so-khop':
        so_khop()
        return 0
    if args.nhap_tay:
        nhap_tay(args)
        return 0
    return mo_trang(args.gioi_han, args.chrome_profile, args.thu_lai)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(2) from None
