"""Danh gia bang CSV cua mot pha, xet co du dieu kien thu tiep hay khong.
Ghi du-lieu/danh-gia-<pha>.md.

Chay tu thu muc do an:
  python -I thu-thap/danh_gia.py thu-thu
"""
import argparse
import csv
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chotot import DU_LIEU, stdout_utf8
from dung_bang import COLUMNS

FILL_MIN = 0.60
GATE_COLS = 15
PHONE = re.compile(r'(?<!\d)(?:\+?84|0)(?:[\s.\-]?\d){8,10}(?!\d)')
PERSONAL_NAMES = {'account_id', 'account_name', 'account_oid', 'full_name', 'phone', 'seller_info',
                  'avatar', 'body', 'subject', 'street_number', 'image', 'images'}
NEAR_DUP_KEY = ('city', 'ward', 'street', 'price_vnd', 'land_area_m2', 'bedrooms')


def pct(a, b):
    return 100.0 * a / b if b else 0.0


def fill(rows, col):
    return pct(sum(1 for r in rows if r.get(col, '') != ''), len(rows))


def fmt_ty(v):
    return f'{v / 1e9:,.2f}'.replace(',', ' ').replace('.', ',')


def evaluate(phase):
    path = DU_LIEU / f'nha-o-ban-{phase}.csv'
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    steps = json.loads((DU_LIEU / f'dem-buoc-{phase}.json').read_text(encoding='utf-8'))
    groups = {c[0]: c[1] for c in COLUMNS}
    goc = [c for c, g in groups.items() if g == 'goc']
    cities = sorted({r['city'] for r in rows})
    sets = {'Tất cả': rows, **{c: [r for r in rows if r['city'] == c] for c in cities}}

    out = [f'# Đánh giá dữ liệu pha `{phase}`', '',
           f'Sinh tự động bởi `thu-thap/danh_gia.py` từ `{path.name}`, {steps.get("thoi_diem", "")}.', '']

    # dem qua tung buoc
    out += ['## Số tin qua từng bước', '', '| Bước | Số tin |', '|---|---|',
            f'| Lấy về | {steps["so_tin_lay_ve"]} |',
            f'| Bỏ trùng mã tin | {steps["bo_trung_list_id"]} |',
            f'| Bỏ tin không phải tin bán | {steps["bo_khong_phai_tin_ban"]} |',
            f'| Còn lại | {steps["con_lai"]} |']
    out += [f'| Trong đó {c} | {n} |' for c, n in steps['theo_thanh_pho'].items()]
    out.append('')

    # ti le co gia tri
    out += ['## Tỉ lệ có giá trị của từng cột', '',
            'Chỉ cột nhóm `goc` được tính vào số cột của cổng đi tiếp. Cột `suy-ra`, `phu`, `tham-do`, `meta` chỉ để tham khảo.', '',
            '| Cột | Nhóm | ' + ' | '.join(sets) + ' |', '|---|---|' + '---|' * len(sets)]
    fills = {name: {col: fill(rs, col) for col in groups} for name, rs in sets.items()}
    for col, g in groups.items():
        if g == 'meta':
            continue
        cells = []
        for name in sets:
            v = fills[name][col]
            cells.append(f'**{v:.0f}%**' if g == 'goc' and v >= FILL_MIN * 100 else f'{v:.0f}%')
        out.append(f'| `{col}` | {g} | ' + ' | '.join(cells) + ' |')
    out.append('')
    n_good = {name: sum(1 for col in goc if fills[name][col] >= FILL_MIN * 100) for name in sets}

    # gia
    def price_ok(r):
        return r['price_vnd'] not in ('', '0') and r['is_price_not_valid'] != '1'
    bad_price = {name: pct(sum(1 for r in rs if not price_ok(r)), len(rs)) for name, rs in sets.items()}
    out += ['## Giá rao bán', '', '| | Số tin | Giá không hợp lệ | Nhỏ nhất (tỷ) | Trung vị (tỷ) | Lớn nhất (tỷ) |',
            '|---|---|---|---|---|---|']
    for name, rs in sets.items():
        ps = [int(r['price_vnd']) for r in rs if price_ok(r)]
        if ps:
            out.append(f'| {name} | {len(rs)} | {bad_price[name]:.1f}% | {fmt_ty(min(ps))} | '
                       f'{fmt_ty(statistics.median(ps))} | {fmt_ty(max(ps))} |')
    out.append('')

    # trung
    keys = Counter(tuple(r[k] for k in NEAR_DUP_KEY) for r in rows)
    near = sum(n - 1 for n in keys.values() if n > 1)
    exact = steps['bo_trung_list_id']
    out += ['## Tin trùng', '',
            f'- Trùng mã tin, đã bỏ: {exact} trên {steps["so_tin_lay_ve"]} tin lấy về ({pct(exact, steps["so_tin_lay_ve"]):.1f}%).',
            f'- Gần trùng, cùng {", ".join(NEAR_DUP_KEY)}: {near} tin ({pct(near, len(rows)):.1f}%). Chưa bỏ, để bước làm sạch xử lý.', '']

    # ca nhan
    str_cols = [c for c, t in ((c[0], c[2]) for c in COLUMNS) if t == 'Object']
    phone_hits = [(r['list_id'], c) for r in rows for c in str_cols if PHONE.search(r.get(c, ''))]
    personal_cols = [c for c in rows[0].keys() if c in PERSONAL_NAMES] if rows else []
    out += ['## Trường cá nhân', '',
            f'- Cột có tên gợi tới thông tin cá nhân: {", ".join(personal_cols) or "không có"}.',
            f'- Chuỗi giống số điện thoại trong các cột chữ: {len(phone_hits)} chỗ'
            + (f', ví dụ {phone_hits[:5]}' if phone_hits else '') + '.', '']

    # phan bo
    out += ['## Phân bố mẫu', '']
    for name in cities:
        rs = sets[name]
        d = Counter(r['district'] for r in rs).most_common()
        out.append(f'- {name}: {len(d)} quận, huyện. ' + ', '.join(f'{k} {v}' for k, v in d[:12])
                   + (' …' if len(d) > 12 else ''))
    out.append(f'- Tin của môi giới: {pct(sum(1 for r in rows if r["is_broker"] == "1"), len(rows)):.0f}%.')
    days = sorted(float(r['days_listed']) for r in rows if r['days_listed'])
    if days:
        out.append(f'- Số ngày từ lúc đăng: trung vị {statistics.median(days):.0f}, '
                   f'lớn nhất {days[-1]:.0f}.')
    unk = DU_LIEU / 'truong-la.json'
    if unk.exists():
        u = json.loads(unk.read_text(encoding='utf-8'))
        out.append(f'- Trường API chưa biết, đã bỏ, chưa xem xét: {", ".join(sorted(u)) or "không có"}.')
    missing_labels = steps.get('ma_chua_co_nhan', [])
    out.append(f'- Giá trị còn ở dạng mã vì chưa có nhãn: {", ".join(missing_labels) or "không có"}.')
    out.append('')

    # cong
    dup_rate = max(pct(exact, steps['so_tin_lay_ve']), pct(near, len(rows)))
    gate = [
        (f'Số cột gốc có giá trị ở từ 60% số tin trở lên', f'Từ {GATE_COLS} trở lên',
         ', '.join(f'{k}: {v}' for k, v in n_good.items()), all(v >= GATE_COLS for v in n_good.values())),
        ('Tin có giá không hợp lệ', 'Dưới 5%', f'{bad_price["Tất cả"]:.1f}%', bad_price['Tất cả'] < 5),
        ('Tin trùng, tính cả gần trùng', 'Dưới 5%', f'{dup_rate:.1f}%', dup_rate < 5),
        ('Trường cá nhân', 'Không cần tới trường nào',
         'Không lưu' if not personal_cols and not phone_hits else 'Cần xem', not personal_cols and not phone_hits),
    ]
    out += ['## Cổng đi tiếp', '', '| Điều kiện | Ngưỡng | Kết quả | Đạt |', '|---|---|---|---|']
    out += [f'| {a} | {b} | {c} | {"Đạt" if d else "**Không đạt**"} |' for a, b, c, d in gate]
    verdict = all(g[3] for g in gate)
    out += ['', f'**Kết luận: {"qua cổng" if verdict else "chưa qua cổng"}.**', '']
    report = DU_LIEU / f'danh-gia-{phase}.md'
    report.write_text('\n'.join(out), encoding='utf-8')
    return report, verdict


def main():
    stdout_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument('phase', choices=['thu-thu', 'thu-du'])
    args = ap.parse_args()
    report, verdict = evaluate(args.phase)
    print(report.read_text(encoding='utf-8'))
    sys.exit(0 if verdict else 1)


if __name__ == '__main__':
    main()
