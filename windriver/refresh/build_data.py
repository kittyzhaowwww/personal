#!/usr/bin/env python3
"""Rebuild data.json (and the built-in snapshot in index.html) from fresh Semrush results.

The passcode comes from the WR_DASH_PASSCODE environment variable; only encrypted
data (data.enc.json, and the snapshot inside index.html) is ever written for publishing.

Usage (from the repository root, or any folder):
    python3 windriver/refresh/build_data.py [YYYY-MM-DD]
    python3 windriver/refresh/build_data.py --embed-only   (after editing data.json or the template by hand)

Input: refresh/csv/<name>.csv, one per entry in refresh/requests.json, each holding the
raw semicolon-separated text Semrush's execute_report returned for that request.
Only the "search" and "ai" sections of data.json are replaced; "meta" and "research"
(the hand-checked research snapshot) are kept exactly as they are.
Exits with an error and changes nothing if any file is missing or looks wrong.
"""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crypt  # noqa: E402  (passcode encryption; needs WR_DASH_PASSCODE)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, 'refresh', 'csv')
EMBED_ONLY = '--embed-only' in sys.argv
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
TODAY = ARGS[0] if ARGS else dt.date.today().isoformat()


def num(v):
    v = v.strip()
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v


def rows(name, positional=False):
    path = os.path.join(CSV, name + '.csv')
    with open(path, encoding='utf-8') as f:
        lines = [l.rstrip('\r\n') for l in f if l.strip()]
    if len(lines) < 2:
        sys.exit(f'{name}: no data rows')
    head = lines[0].split(';')
    out = []
    for l in lines[1:]:
        cells = l.split(';')
        if positional:
            out.append([num(c) for c in cells])
        else:
            out.append({h.strip(): (c.strip() if h.strip() in ('Domain', 'Keyword', 'Url', 'target', 'Intent') else num(c)) for h, c in zip(head, cells)})
    return out


def need(cond, msg):
    if not cond:
        sys.exit('Check failed: ' + msg)


data_path = os.path.join(ROOT, 'data.json')
PW = crypt.passcode()
data = crypt.load_data(PW)


def write_page(data):
    # Publish only ciphertext: data.enc.json and the encrypted snapshot inside index.html.
    # data.json stays local (git-ignored) as the plain working copy.
    with open(data_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    env = crypt.encrypt(data, PW)
    with open(crypt.ENC, 'w', encoding='utf-8') as f:
        json.dump(env, f)
    template = open(os.path.join(ROOT, 'refresh', 'template.html'), encoding='utf-8').read()
    need('/*__SNAPSHOT__*/' in template, 'template placeholder')
    snap = json.dumps(crypt.encrypt(data, PW), separators=(',', ':'))
    with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(template.replace('/*__SNAPSHOT__*/', snap))


if EMBED_ONLY:
    # After hand edits to data.json or the template: rebuild index.html only; no Semrush data touched.
    write_page(data)
    print('OK: data.enc.json and index.html rebuilt (encrypted)')
    sys.exit(0)

# ---- Search & pricing (Semrush part) ----
SITES = [('Wind River Chimes', 'wr'), ('Woodstock Chimes', 'wd'), ('ChimeTime', 'ct'), ('Astarin', 'as')]
sites, top = [], {}
for brand, c in SITES:
    if not os.path.exists(os.path.join(CSV, 'seo_' + c + '.csv')):
        # New brand with no pull yet: keep its current row and skip its keywords.
        sites += [x for x in data['search']['sites'] if x['brand'] == brand]
        continue
    r = rows('seo_' + c)[0]
    need(isinstance(r.get('Organic Traffic'), int), f'seo_{c} organic traffic')
    sites.append({'brand': brand, 'domain': r['Domain'], 'organic_keywords': r['Organic Keywords'], 'organic_traffic': r['Organic Traffic'],
                  'organic_cost': r['Organic Cost'], 'adwords_keywords': r['Adwords Keywords']})
    kws = rows('kw_' + c)
    need(len(kws) >= 5, f'kw_{c} has too few keywords')
    top[brand] = [{'keyword': k['Keyword'], 'position': k['Position'], 'search_volume': k['Search Volume'], 'traffic': k['Traffic'], 'url': k['Url']} for k in kws]
data['search'].update({'saved_on': TODAY, 'sites': sites, 'top_keywords': top})

# ---- AI visibility ----
ai = data['ai']
DOM = {'Wind River Chimes': 'wr', 'Woodstock Chimes': 'wd', 'ChimeTime': 'ct', 'Astarin': 'as'}
for d in ai['domains']:
    r = rows('ai_dom_' + DOM[d['brand']], positional=True)[0]
    # columns: domain, rank, organic kw, organic traffic, organic cost, paid kw, AI overview keywords, AI overview positions
    need(len(r) >= 8 and isinstance(r[6], int) and isinstance(r[7], int), 'ai_dom_' + DOM[d['brand']])
    d.update({'domain': str(r[0]), 'organic_keywords': r[2], 'organic_traffic': r[3], 'serp_ai_overview_keywords': r[6], 'serp_ai_overview_positions': r[7]})
ai['authority'] = [{'target': r['target'], 'ascore': r['ascore'], 'backlinks_num': r['backlinks_num'], 'domains_num': r['domains_num']} for r in rows('ai_authority')]
ai['brand_searches'] = [{'keyword': r['Keyword'], 'search_volume': r['Search Volume']} for r in rows('ai_brand_search')]
ai['key_searches'] = [{'keyword': r['Keyword'], 'search_volume': r['Search Volume']} for r in rows('ai_terms')]
SERP = [('windchimes', 'wind chimes'), ('best', 'best wind chimes'), ('memorial', 'memorial wind chimes'), ('deeptone', 'deep tone wind chimes'),
        ('large', 'large wind chimes'), ('personalized', 'personalized wind chimes'), ('usa', 'wind chimes made in usa'), ('corinthian', 'corinthian bells wind chimes')]
serp = {}
for c, kw in SERP:
    rs = rows('ai_s_' + c)
    need(all('Position Type' in r for r in rs), 'ai_s_' + c + ' columns')
    serp[kw] = [{'position': r['Position'], 'position_type': r['Position Type'], 'domain': r['Domain'], 'url': r['Url']} for r in rs]
ai['serp_results'] = serp
ai['saved_on'] = TODAY
_t = dt.date.fromisoformat(TODAY)
nxt = dt.date(_t.year + (_t.month == 12), _t.month % 12 + 1, 1)  # refresh runs on the 1st of each month
ai['next_refresh'] = nxt.isoformat()
data['search']['next_refresh'] = nxt.isoformat()

# ---- Write data.json (local), data.enc.json and the encrypted snapshot in index.html ----
write_page(data)
print(f'OK: data.json and index.html rebuilt, saved_on {TODAY}, next refresh {nxt}')
print('Wind River organic visits:', sites[0]['organic_traffic'], '| AI cited:', ai['domains'][0]['serp_ai_overview_positions'])
