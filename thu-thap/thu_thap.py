"""Thu thap tin nha o ban tai TP.HCM va Ha Noi tu API cong khai cua Cho Tot (Nha Tot).

Cac lenh, chay theo thu tu:
  dem       Dem so tin cua tung quan, huyen. Ghi du-lieu/dem-tin-theo-quan.json.
  thu-thu   Pha 1: thu thu khoang 100 tin rai deu theo quan va vi tri trang.
  bang-tra  Dung bang tra tu ma sang nhan tu du lieu da thu, goi API chi tiet cho ma con thieu.
  thu-du    Pha 2: thu du theo tung quan. Chay lai thi bo qua quan da xong.

Chay tu thu muc do an: python -I thu-thap/thu_thap.py dem
"""
import argparse
import json
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I khong tu them thu muc script
from chotot import (API_WINDOW, CITIES, DETAIL_URL, DU_LIEU, FILE_BANG_TRA, FILE_DEM, PAGE,
                    REGIONS_URL, THO, VN_TZ, Blocked, Client, now_ms, raw_files, read_jsonl,
                    sanitize, save_unknown, stdout_utf8, write_jsonl)

CAT_FIELDS = ['house_type', 'property_legal_document', 'furnishing_sell', 'direction']
MULTI_FIELD = 'pty_characteristics'
NUMERIC_FIELDS = ['size', 'living_size', 'width', 'length', 'floors', 'rooms', 'toilets']


def is_urban(name):
    return name.startswith('Quận') or name.startswith('Thành phố')


def now_iso():
    return datetime.now(VN_TZ).isoformat(timespec='seconds')


# ---------- dem ----------

def cmd_dem(args):
    c = Client('dem', args.delay)
    try:
        regions = c.get(REGIONS_URL, note='danh sach quan, huyen')
        by_code = {}
        for block in regions.get('regions', []):
            for code, info in block.items():
                by_code[int(code)] = info
        result = {'thoi_diem': now_iso(), 'cities': {}}
        for city, code in CITIES.items():
            city_total = c.listing(code, limit=1, note=f'{city} tong').get('total', 0)
            areas = []
            for item in by_code[code]['area']:
                (a_code, name), = item.items()
                t = c.listing(code, int(a_code), limit=1, note=f'{city} {name}').get('total', 0)
                areas.append({'area_v2': int(a_code), 'name': name, 'total': t,
                              'nhom': 'noi-thanh' if is_urban(name) else 'ngoai-thanh'})
                print(f'{city} {name}: {t}')
            result['cities'][city] = {
                'region_v2': code, 'total_api': city_total,
                'tong_cac_quan': sum(a['total'] for a in areas), 'areas': areas}
            print(f'== {city}: API bao {city_total}, tong cac quan {result["cities"][city]["tong_cac_quan"]}')
        FILE_DEM.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
    finally:
        c.close()
    print(f'{c.count} request')


# ---------- thu-thu ----------

def pick_areas(areas, rng, n_inner, n_outer, min_total):
    ok = [a for a in areas if a['total'] >= min_total]
    inner = [a for a in ok if a['nhom'] == 'noi-thanh']
    outer = [a for a in ok if a['nhom'] == 'ngoai-thanh']
    got_outer = min(n_outer, len(outer))
    n_in = min(len(inner), n_inner + (n_outer - got_outer))
    chosen = rng.sample(outer, got_outer) + rng.sample(inner, n_in)
    return sorted(chosen, key=lambda a: a['area_v2'])


def cmd_thu_thu(args):
    dem = json.loads(FILE_DEM.read_text(encoding='utf-8'))
    rng = random.Random(args.seed)
    per_pos = {'HCM': args.moi_vi_tri_hcm, 'HN': args.moi_vi_tri_hn}
    c = Client('thu-thu', args.delay)
    unknown = {}
    plan = {'thoi_diem': now_iso(), 'seed': args.seed, 'cities': {}}
    try:
        for city, info in dem['cities'].items():
            k = per_pos[city]
            chosen = pick_areas(info['areas'], rng, 3, 2, 3 * k)
            rows, plan_city = [], []
            for a in chosen:
                n = min(a['total'], API_WINDOW)
                positions = {'dau': 0, 'giua': max(0, n // 2 - k // 2), 'cuoi': max(0, n - k)}
                for pos, o in positions.items():
                    data = c.listing(info['region_v2'], a['area_v2'], o, k,
                                     note=f'{city} {a["name"]} {pos}')
                    crawled = now_ms()
                    for i, ad in enumerate(data.get('ads', [])):
                        q = {'pha': 'thu-thu', 'city': city, 'area_v2': a['area_v2'], 'vi_tri': pos,
                             'o': o, 'limit': k, 'rank': o + i, 'total': data.get('total')}
                        rows.append(sanitize(ad, q, crawled, unknown))
                    plan_city.append({'quan': a['name'], 'area_v2': a['area_v2'], 'total': a['total'],
                                      'vi_tri': pos, 'o': o, 'so_tin': len(data.get('ads', []))})
                print(f'{city} {a["name"]} ({a["nhom"]}, {a["total"]} tin): xong')
            write_jsonl(THO / 'thu-thu' / f'{city}.jsonl', rows)
            plan['cities'][city] = plan_city
            print(f'== {city}: {len(rows)} tin')
    except Blocked as e:
        print('DUNG: bi chan.', e)
        sys.exit(2)
    finally:
        c.close()
        save_unknown(unknown)
    (DU_LIEU / 'thu-thu-ke-hoach.json').write_text(json.dumps(plan, ensure_ascii=False, indent=1),
                                                   encoding='utf-8')
    print(f'{c.count} request')


# ---------- bang-tra ----------

def split_multi(text):
    return [p.strip() for p in text.split(',') if p.strip()]


def collect_votes(ads_with_labels):
    """ads_with_labels: list (ad, {id: nhan}). Tra ve phieu bau cho tung (truong, ma)."""
    votes = defaultdict(lambda: defaultdict(Counter))
    multi = []
    for ad, labels in ads_with_labels:
        for f in CAT_FIELDS:
            if ad.get(f) is not None and labels.get(f):
                votes[f][str(ad[f])][labels[f]] += 1
        codes = ad.get(MULTI_FIELD) or []
        if codes and labels.get(MULTI_FIELD):
            parts = split_multi(labels[MULTI_FIELD])
            if len(codes) == 1 and len(parts) == 1:
                votes[MULTI_FIELD][str(codes[0])][parts[0]] += 1
            elif len(codes) == len(parts):
                multi.append(([str(x) for x in codes], parts))
    return votes, multi


def resolve(votes, multi):
    table = {f: {code: cnt.most_common(1)[0][0] for code, cnt in codes.items()}
             for f, codes in votes.items()}
    conflicts = {f: {code: dict(cnt) for code, cnt in codes.items() if len(cnt) > 1}
                 for f, codes in votes.items()}
    chars = table.setdefault(MULTI_FIELD, {})
    changed = True
    while changed:                       # suy ma con lai bang cach loai tru
        changed = False
        for codes, parts in multi:
            unknown = [x for x in codes if x not in chars]
            rest = [p for p in parts if p not in {chars[x] for x in codes if x in chars}]
            if len(unknown) == 1 and len(rest) == 1:
                chars[unknown[0]] = rest[0]
                changed = True
    return table, {f: v for f, v in conflicts.items() if v}


def all_raw_ads():
    ads = []
    for phase in ('thu-thu', 'thu-du'):
        for p in raw_files(phase):
            ads += read_jsonl(p)
    return ads


def cmd_bang_tra(args):
    ads = all_raw_ads()
    if not ads:
        sys.exit('chua co du lieu tho')
    old = json.loads(FILE_BANG_TRA.read_text(encoding='utf-8')) if FILE_BANG_TRA.exists() else {}
    detail_labels = {int(k): v for k, v in old.get('_chi_tiet', {}).items()}   # list_id -> {id: nhan}
    field_names = dict(old.get('ten_truong', {}))

    def build():
        pairs = [(ad, ad.get('_labels', {})) for ad in ads]
        by_id = {ad['list_id']: ad for ad in ads}
        pairs += [(by_id[i], lab) for i, lab in detail_labels.items() if i in by_id]
        return resolve(*collect_votes(pairs))

    def observed():
        seen = defaultdict(Counter)
        for ad in ads:
            for f in CAT_FIELDS:
                if ad.get(f) is not None:
                    seen[f][str(ad[f])] += 1
            for x in ad.get(MULTI_FIELD) or []:
                seen[MULTI_FIELD][str(x)] += 1
        return seen

    def missing(table):
        return {f: [code for code in codes if code not in table.get(f, {})]
                for f, codes in observed().items()}

    def candidate(table, f, code):
        """Chon tin de goi API chi tiet: uu tien tin chi co ma can tim la ma chua biet nhan."""
        best, best_score = None, None
        for ad in ads:
            if ad['list_id'] in detail_labels:
                continue
            if f == MULTI_FIELD:
                codes = [str(x) for x in ad.get(MULTI_FIELD) or []]
                if code not in codes:
                    continue
                score = sum(1 for x in codes if x not in table.get(f, {}))
            else:
                if str(ad.get(f)) != code:
                    continue
                score = 0
            # them diem neu tin co du cac truong so, de lay luon ten truong
            score -= 0.1 * sum(1 for n in NUMERIC_FIELDS if ad.get(n) is not None)
            if best_score is None or score < best_score:
                best, best_score = ad, score
        return best

    c = Client('bang-tra', args.delay, max_requests=args.toi_da)
    try:
        # 1 tin co du dien tich dat lan dien tich su dung, de biet nghia cua size va living_size
        if not any(n in field_names for n in ('living_size',)):
            both = [a for a in ads if a.get('living_size') and a.get('size') and a['living_size'] != a['size']
                    and a.get('width') and a.get('floors')]
            if both:
                fetch_detail(c, both[0], detail_labels, field_names)
        table, conflicts = build()
        tries = Counter()
        while c.count < args.toi_da:
            need = [(f, code) for f, codes in missing(table).items() for code in codes
                    if tries[(f, code)] < 3]
            if not need:
                break
            f, code = need[0]
            tries[(f, code)] += 1
            ad = candidate(table, f, code)
            if ad is None:
                print(f'khong con tin nao de tra {f}={code}')
                tries[(f, code)] = 3
                continue
            fetch_detail(c, ad, detail_labels, field_names)
            table, conflicts = build()
    except Blocked as e:
        print('DUNG: bi chan.', e)
    finally:
        c.close()
    table, conflicts = build()
    seen = observed()
    out = {
        'thoi_diem': now_iso(),
        'ten_truong': field_names,
        'nhan': {f: dict(sorted(v.items(), key=lambda kv: int(kv[0]))) for f, v in table.items()},
        'so_tin_theo_ma': {f: dict(sorted(v.items(), key=lambda kv: int(kv[0]))) for f, v in seen.items()},
        'thieu': {f: v for f, v in missing(table).items() if v},
        'xung_dot': conflicts,
        '_chi_tiet': {str(k): v for k, v in detail_labels.items()},
    }
    FILE_BANG_TRA.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: out[k] for k in ('ten_truong', 'nhan', 'thieu', 'xung_dot')},
                     ensure_ascii=False, indent=1))
    print(f'{c.count} request API chi tiet')


def fetch_detail(c, ad, detail_labels, field_names):
    data = c.get(DETAIL_URL.format(ad['list_id']), note=f'chi tiet de lay nhan')
    labels = {}
    for item in data.get('parameters') or []:
        if isinstance(item, dict) and item.get('id'):
            if item.get('value'):
                labels[item['id']] = item['value']
            if item.get('label'):
                field_names[item['id']] = item['label']
    detail_labels[ad['list_id']] = labels


# ---------- thu-du ----------

def quotas(info, target):
    areas = info['areas']
    total = sum(a['total'] for a in areas)
    if target is None or target >= total:
        return {a['area_v2']: None for a in areas}           # None: lay het
    return {a['area_v2']: max(1, round(target * a['total'] / total)) for a in areas}


def cmd_thu_du(args):
    dem = json.loads(FILE_DEM.read_text(encoding='utf-8'))
    targets = {'HCM': args.so_tin_hcm, 'HN': args.so_tin_hn}
    c = Client('thu-du', args.delay, max_requests=args.toi_da)
    unknown = {}
    try:
        for city, info in dem['cities'].items():
            if args.thanh_pho and city != args.thanh_pho:
                continue
            q = quotas(info, targets[city])
            for a in info['areas']:
                out = THO / 'thu-du' / f'{city}-{a["area_v2"]}.jsonl'
                if out.exists() and not args.lam_lai:
                    continue
                rows, seen = [], set()
                n = min(a['total'], API_WINDOW)
                quota = q[a['area_v2']]
                if quota is None or quota >= n:
                    offsets, take_all = None, True
                else:
                    pages = max(1, math.ceil(quota / PAGE))
                    # chia danh sach thanh `pages` khoang bang nhau, lay 1 trang o giua moi khoang,
                    # de dau va cuoi danh sach duoc lay nhu nhau
                    offsets = [min(max(0, (2 * i + 1) * n // (2 * pages) - PAGE // 2), max(0, n - PAGE))
                               for i in range(pages)]
                    take_all = False
                o, idx, live_total = 0, 0, n
                while True:
                    if take_all:
                        if o >= min(live_total, API_WINDOW):
                            break
                    else:
                        if idx >= len(offsets):
                            break
                        o = offsets[idx]
                    if n == 0:
                        break
                    data = c.listing(info['region_v2'], a['area_v2'], o, PAGE, note=f'{city} {a["name"]}')
                    crawled = now_ms()
                    ads = data.get('ads', [])
                    live_total = data.get('total', live_total) or 0
                    for i, ad in enumerate(ads):
                        if ad.get('list_id') in seen:
                            continue
                        seen.add(ad.get('list_id'))
                        qd = {'pha': 'thu-du', 'city': city, 'area_v2': a['area_v2'], 'o': o,
                              'limit': PAGE, 'rank': o + i, 'total': data.get('total'),
                              'cach_lay': 'lay-het' if take_all else 'mau-deu'}
                        rows.append(sanitize(ad, qd, crawled, unknown))
                    if not ads:
                        break
                    o += PAGE
                    idx += 1
                write_jsonl(out, rows)
                print(f'{city} {a["name"]}: {len(rows)} tin / {a["total"]} '
                      f'({"lay het" if take_all else f"mau {quota}"}), {c.count} request')
    except Blocked as e:
        print('DUNG: bi chan. Cho roi chay lai voi --delay lon hon.', e)
        sys.exit(2)
    finally:
        c.close()
        save_unknown(unknown)
    print(f'{c.count} request')


def main():
    stdout_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--delay', type=float, default=3.0, help='giay nghi giua cac request (mac dinh 3)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('dem')
    p = sub.add_parser('thu-thu')
    p.add_argument('--seed', type=int, default=20261215)
    p.add_argument('--moi-vi-tri-hcm', type=int, default=4)
    p.add_argument('--moi-vi-tri-hn', type=int, default=3)
    p = sub.add_parser('bang-tra')
    p.add_argument('--toi-da', type=int, default=40, help='so request API chi tiet toi da')
    p = sub.add_parser('thu-du')
    p.add_argument('--so-tin-hcm', type=int, default=4000, help='co mau TP.HCM, chia theo ti le so tin cua quan')
    p.add_argument('--so-tin-hn', type=int, default=None, help='bo trong: lay het Ha Noi')
    p.add_argument('--thanh-pho', choices=list(CITIES))
    p.add_argument('--lam-lai', action='store_true', help='thu lai ca quan da xong')
    p.add_argument('--toi-da', type=int, default=400, help='so request toi da cua lan chay')
    args = ap.parse_args()
    {'dem': cmd_dem, 'thu-thu': cmd_thu_thu, 'bang-tra': cmd_bang_tra, 'thu-du': cmd_thu_du}[args.cmd](args)


if __name__ == '__main__':
    main()
