#!/usr/bin/env python3
"""Dựng trang tĩnh sitenotecc.com vào thư mục _site/.

Chạy: python3 build.py [--preview]
  --preview: hiện cả bài có ngày đăng trong tương lai (để anh xem trước).
Không cần thư viện ngoài. GitHub Actions chạy lại mỗi sáng để bài mới tự hiện đúng ngày.
"""
import html, json, os, re, shutil, sys, unicodedata
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, '_site')
SITE = 'https://sitenotecc.com'
VN = timezone(timedelta(hours=7))
NOW = datetime.now(VN)
PREVIEW = '--preview' in sys.argv

SHOP = '/dang-ky/'  # trang đăng ký trên chính sitenotecc.com
MAY_CHU = 'https://script.google.com/macros/s/AKfycbyliWlcDRLfeXxYPNK1Sm4p81Dbu2sky34iD8-AdiM23XrvZHSrToqMuSLrhrxR1O3jvA/exec'
FB = 'https://www.facebook.com/profile.php?id=61597671902713'
YT = 'https://www.youtube.com/channel/UCauI-uJtUb3J-vColF3mBog'
TT = 'https://www.tiktok.com/@site.note.cc'
PRESALE_END = datetime(2027, 1, 10, 23, 59, 59, tzinfo=VN)
# Ngày mở do thuộc tính MO_<mã> trên trang bán ghi đè (từ 26/12/2026 không còn mã nào)
MO_OVERRIDE = {}

HP_NAMES = {
    'HP01': 'Người giám sát trên công trường', 'HP02': 'Đọc bản vẽ và hồ sơ dự án',
    'HP03': 'An toàn và tổng mặt bằng', 'HP04': 'Trắc đạc và công tác đất',
    'HP05': 'Cọc và nền móng', 'HP06': 'Tầng hầm', 'HP07': 'Cốt thép, cốp pha, bê tông',
    'HP08': 'Nhà cao tầng', 'HP09': 'Hoàn thiện', 'HP10': 'Cơ điện',
    'HP11': 'Hồ sơ, khối lượng, thanh toán', 'HP12': 'Lộ trình nghề',
}


def e(s):
    return html.escape(str(s), quote=True)


def slug(s):
    s = s.replace('đ', 'd').replace('Đ', 'D')
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    s = re.sub(r'[^a-zA-Z0-9]+', '-', s).strip('-').lower()
    return s[:70].rstrip('-')


def vnd(x):
    return f'{x:,}'.replace(',', '.') + 'đ'


def dmy(d):
    return d.strftime('%d/%m/%Y')


def strip_br(s):
    return re.sub(r'\s*<br>\s*', ' ', s)


# ---------------------------------------------------------------- layout
NAV = [('/', 'Trang chủ'), ('/bai-viet/', 'Bài viết'), ('/video/', 'Video'), ('/cong-cu/', 'Công cụ tính'),
       ('/goi/', 'Các gói học'), ('/tro-choi/tat-ca/', 'Trò chơi'), ('/hoi-nghe/', 'Tư vấn nghề'),
       ('/ve-site-note-cc/', 'Về chúng tôi')]


def page(path, title, desc, body, *, jsonld=None, og_img='/static/og.png', extra_head=''):
    url = SITE + path
    nav = ''.join(f'<a href="{h}"{" class=on" if (h == path or (h != "/" and path.startswith(h))) else ""}>{t}</a>'
                  for h, t in NAV)
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ''
    full_title = title if 'Site Note CC' in title else f'{title} | Site Note CC'
    doc = f'''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Site Note CC">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og_img}">
<meta name="theme-color" content="#13345a">
<link rel="icon" href="/static/favicon.png">
<link rel="stylesheet" href="/static/style.css?v=12">
<script src="/static/dem.js?v=4" defer></script>
{ld}{extra_head}
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="/"><img src="/static/logo-64.png" alt="" width="36" height="36"><span>SITE NOTE <b>• CC</b></span></a>
<nav>{nav}</nav>
<a class="btn sm" href="{SHOP}">Đăng ký học</a>
</div></header>
<main>
{body}
</main>
<footer><div class="wrap">
<div><b>Site Note CC</b><br>Hành trang cho tân kỹ sư xây dựng.<br>Bài học thực tế, ngắn gọn, làm được ngay ở công trường.</div>
<div><b>Theo dõi</b><br><a href="{FB}" rel="noopener">Facebook</a> · <a href="{YT}" rel="noopener">YouTube</a> · <a href="{TT}" rel="noopener">TikTok</a></div>
<div><b>Thông tin</b><br><a href="/ve-site-note-cc/">Về Site Note CC</a> · <a href="/chinh-sach/">Chính sách mua và xem</a> · <a href="/hoi-nghe/">Tư vấn nghề</a></div>
</div><div class="wrap copy">© {NOW.year} Site Note CC</div></footer>
</body>
</html>
'''
    dest = os.path.join(OUT, path.lstrip('/'))
    if path.endswith('/'):
        dest = os.path.join(dest, 'index.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, 'w', encoding='utf-8') as f:
        f.write(doc)
    if path != '/404.html':
        SITEMAP.append(url)


SITEMAP = []


# ---------------------------------------------------------------- ảnh công trường, clip
# Ảnh của anh Quý, đã che tên công ty và mặt người. Mỗi ảnh có bản lớn <tên>.jpg và bản nhỏ 3:2 <tên>-nho.jpg trong static/anh.
ANH = json.load(open(os.path.join(ROOT, 'content', 'anh.json'), encoding='utf-8'))


def anh(ten, chu='', dau=False):
    a = ANH['anh'][ten]
    w, h = a['kt']
    return (f'<figure class="anh{" dau" if dau else ""}"><img src="/static/anh/{ten}.jpg" alt="{e(a["alt"])}" width="{w}" height="{h}"'
            f'{"" if dau else " loading=lazy"}>{f"<figcaption>{e(chu)}</figcaption>" if chu else ""}</figure>')


def anh_nho(ten):
    return f'<img class="hinh" src="/static/anh/{ten}-nho.jpg" alt="" width="640" height="427" loading="lazy">'


def chen_anh(than):
    """{{anh:tên|chú thích}} trong bài viết tay."""
    return re.sub(r'\{\{anh:([^|}]+)\|([^}]*)\}\}', lambda m: anh(m[1], m[2]), than)


# Clip đã đăng trên kênh. "mo" là giờ công khai; clip chưa tới giờ thì chưa hiện, bản dựng mỗi sáng tự thêm.
# "clip" là đoạn 6 giây không tiếng trong static/clip/lap. "xem" là số lượt đo được cộng TikTok và YouTube, làm tròn xuống.
VIDEO = json.load(open(os.path.join(ROOT, 'content', 'video.json'), encoding='utf-8'))
for _v in VIDEO:
    _v['luc'] = datetime.fromisoformat(_v['mo']).replace(tzinfo=VN)
VIDEO.sort(key=lambda v: v['luc'], reverse=True)
DA_DANG = [v for v in VIDEO if v['luc'] <= NOW or PREVIEW]
XEM_NHIEU = sorted((v for v in DA_DANG if v.get('xem')), key=lambda v: -v['xem'])
VIDEO_JS = '<script src="/static/video.js?v=1" defer></script>'


def o_clip(v):
    xem = f'<span class="xem">Hơn {v["xem"]:,} lượt xem</span>'.replace(',', '.') if v.get('xem') else f'<span class="ngay">{dmy(v["luc"])}</span>'
    return (f'<a class="o-clip" href="https://www.youtube.com/shorts/{e(v["id"])}" data-yt="{e(v["id"])}" rel="noopener">'
            f'<span class="khung"><video muted loop playsinline preload="none" poster="/static/clip/lap/{v["clip"]}.jpg" src="/static/clip/lap/{v["clip"]}.mp4" tabindex="-1" aria-hidden="true"></video></span>'
            f'<b>{e(v["ten"])}</b>{xem}</a>')


def nhom_clip(nhom):
    ds = [v for v in DA_DANG if v['nhom'] == nhom and v not in XEM_NHIEU]
    sap = [v for v in VIDEO if v['nhom'] == nhom and v not in DA_DANG]
    toi = f'<p class="sap">Clip tiếp theo: <b>{e(sap[-1]["ten"])}</b>, lên lúc {sap[-1]["luc"]:%H:%M} ngày {dmy(sap[-1]["luc"])}</p>' if sap else ''
    return (f'<div class="day-clip">{"".join(o_clip(v) for v in ds)}</div>' if ds else '') + toi


def build_video(arts):
    tct = [a for a in arts if a['kind'] == 'tct']
    page('/video/', 'Video công trường: clip thật, tin nóng, thực hành',
         'Clip ngắn từ công trường thật, chuyện nóng trong nghề xây dựng và demo cầm tay chỉ việc của Site Note CC.',
         f'''<section class="wrap"><h1>Video</h1>
<p class="lead">Bấm vào clip để xem trọn, có tiếng.</p>
<h2>Được xem nhiều nhất</h2><div class="day-clip lon">{"".join(o_clip(v) for v in XEM_NHIEU)}</div>
<h2>Tin nóng trong nghề</h2>{nhom_clip("nong")}
<h2>Từ công trường thật</h2>{nhom_clip("that")}
<h2>Demo Cầm tay chỉ việc</h2><p>Mỗi clip làm một việc cụ thể trên Excel hoặc Microsoft Project. <a href="{CAM_TAY_URL}">Xem các gói Cầm tay chỉ việc ›</a></p>{nhom_clip("cam-tay")}
<h2>Tin công trường</h2><p>Tập mới lúc 19:00 thứ Hai, thứ Tư, thứ Sáu, Chủ nhật trên <a href="{YT}" rel="noopener">kênh YouTube</a>. Bản đọc của các tập đầu:</p>
<div class="cards">{"".join(article_card(a) for a in tct)}</div>
<div class="kenh"><b>Theo dõi để không lỡ clip mới</b><a class="btn sm" href="{YT}" rel="noopener">YouTube</a><a class="btn sm" href="{TT}" rel="noopener">TikTok</a><a class="btn sm" href="{FB}" rel="noopener">Facebook</a></div>
{gift_box("video")}</section>{VIDEO_JS}''')


def gift_box(src, title='Nhận miễn phí: mẫu Biên bản nghiệm thu công việc (Word)'):
    return f'''<aside class="gift">
<div class="gift-ic">🎁</div>
<div><b>{e(title)}</b>
<p>Để lại tên và email, Site Note CC gửi ngay file mẫu điền sẵn ví dụ. Mỗi tuần thêm một ghi chép công trường ngắn, bỏ theo dõi lúc nào cũng được.</p>
<a class="btn" href="{SHOP}?p=qua&src=web-{e(src)}" rel="noopener">Nhận quà miễn phí</a></div>
</aside>'''


# ---------------------------------------------------------------- lesson parser
ICON_RE = re.compile(r'^[a-z]+(?: \d+)?\s*\|\s*')


def parse_lesson(text):
    meta, blocks, cur = {}, [], None
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith('@'):
            k, _, v = line[1:].partition(' ')
            meta[k] = v.strip()
        elif line.startswith('## '):
            cur = {'type': line[3:].strip(), 'items': [], 'say': [], 'ok': [], 'bad': []}
            blocks.append(cur)
        elif cur is None or not line.strip() or line.startswith('//'):
            continue
        elif line.startswith('> '):
            cur['say'].append(line[2:].strip())
        elif line.startswith('- '):
            cur['items'].append(line[2:].strip())
        elif line.startswith('+ '):
            cur['ok'].append(re.sub(r'\s*@\d+$', '', line[2:].strip()))
        elif line.startswith('x '):
            cur['bad'].append(re.sub(r'\s*@\d+$', '', line[2:].strip()))
        elif re.match(r'^[a-zA-Z]+:', line):
            k, _, v = line.partition(':')
            cur[k.strip()] = v.strip()
    return meta, blocks


def clean_item(s):
    return ICON_RE.sub('', s)


def render_blocks(blocks):
    out, toc = [], []
    for i, b in enumerate(blocks):
        t = b['type']
        say = ''.join(f'<p>{e(p)}</p>' for p in [' '.join(b['say'])] if p)
        if t == 'title':
            if i == 0:
                out.append(say)
                continue
            h = strip_br(b.get('title', ''))
            kicker = b.get('kicker', '')
            hid = slug(h)
            toc.append((hid, f'{kicker}: {h}' if kicker else h))
            out.append(f'<h2 id="{hid}">{e(h)}</h2>')
            if b.get('sub'):
                out.append(f'<p class="lead">{e(b["sub"])}</p>')
            # lời đọc ở slide tiêu đề thường chỉ nhắc lại tiêu đề
            continue
        if t == 'quote':
            out.append(f'<blockquote><b>{e(b.get("text", ""))}</b>'
                       + (f'<br><span>{e(b["sub"])}</span>' if b.get('sub') else '') + '</blockquote>' + say)
            continue
        if t == 'outro':
            continue
        head = f'<h3>{e(b["heading"])}</h3>' if b.get('heading') else ''
        body = ''
        if t == 'dodont':
            body = (f'<div class="dd"><div class="ok"><b>{e(b.get("okTitle", "Nên"))}</b><ul>'
                    + ''.join(f'<li>{e(x)}</li>' for x in b['ok'])
                    + f'</ul></div><div class="bad"><b>{e(b.get("badTitle", "Không nên"))}</b><ul>'
                    + ''.join(f'<li>{e(x)}</li>' for x in b['bad']) + '</ul></div></div>')
        elif t == 'org':
            body = (f'<div class="org"><div class="org-top">{e(b.get("top", ""))}</div><div class="org-row">'
                    + ''.join(f'<div><b>{e(x.split(":", 1)[0])}</b><ul>'
                              + ''.join(f'<li>{e(y.strip())}</li>' for y in x.split(':', 1)[1].split(';'))
                              + '</ul></div>' for x in b['items'] if ':' in x) + '</div></div>')
        elif t == 'bars':
            leg = [x.strip() for x in b.get('legend', '').split(';')]
            rows = ''
            for x in b['items']:
                p = [y.strip() for y in x.split('|')]
                rows += (f'<div class="bar"><span>{e(p[0])}</span><div class="track">'
                         + ''.join(f'<i class="s{j}" style="width:{int(v)}%">{e(leg[j]) if j < len(leg) else ""} {v}%</i>'
                                   for j, v in enumerate(p[1:])) + '</div></div>')
            body = f'<div class="bars">{rows}</div>'
        elif t == 'table':
            body = ('<table><tbody>' + ''.join(
                '<tr>' + ''.join(f'<td>{e(c.strip())}</td>' for c in x.split('|')) + '</tr>' for x in b['items'])
                + '</tbody></table>')
        elif t == 'cycle':
            items = [clean_item(x) for x in b['items']]
            if b.get('center'):
                items.append(b['center'])
            body = '<ol class="steps">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ol>'
        elif t == 'slab':
            body = ''
        else:
            tag = 'ol class="steps"' if t == 'steps' else 'ul class="check"' if t in ('summary', 'docs') else 'ul'
            items = [clean_item(x) for x in b['items']]
            if items:
                body = f'<{tag}>' + ''.join(f'<li>{e(x)}</li>' for x in items) + f'</{tag.split()[0]}>'
        cap = f'<p class="cap">{e(b["caption"])}</p>' if b.get('caption') else ''
        out.append(f'<section class="blk">{head}{body}{cap}</section>{say}')
    return '\n'.join(out), toc


# ---------------------------------------------------------------- data
def load_products():
    # "an": true = đã dẹp, không hiện ở đâu trên web (giữ dòng để đối chiếu đơn cũ)
    P = {k: v for k, v in json.load(open(os.path.join(ROOT, 'content', 'products.json'), encoding='utf-8')).items() if not v.get('an')}
    for k, v in MO_OVERRIDE.items():
        if k in P:
            P[k]['mo'] = v
    for k, p in P.items():
        p['code'] = k
        p['mo_dt'] = datetime.fromisoformat(p['mo']) if p.get('mo') else None
    return P


def price_html(p):
    """Mô tả giá đúng như trang bán tính (priceOf_)."""
    mo = p['mo_dt']
    if p.get('presale'):
        return (f'<span class="price">{vnd(p["presale"])}</span> <span class="was">{vnd(p["price"])}</span>'
                f'<small>Giá mở bán {vnd(p["presale"])} đến hết 10/01/2027, sau đó {vnd(p["price"])}.</small>'
                if NOW <= PRESALE_END else f'<span class="price">{vnd(p["price"])}</span>')
    if p.get('giaMo') or p.get('uuDai'):
        start = (p.get('giaMo') or p['price']) - (p.get('uuDai') or 0)
        end14 = mo + timedelta(days=14) if mo else None
        if mo and NOW < end14:
            return (f'<span class="price">{vnd(start)}</span> <span class="was">{vnd(p["price"])}</span>'
                    f'<small>Giá mở bán {vnd(start)} trong 14 ngày đầu (từ {dmy(mo)} đến {dmy(end14 - timedelta(days=1))}), '
                    f'sau đó {vnd(p["price"])}.</small>')
    return f'<span class="price">{vnd(p["price"])}</span>'


def status_html(p):
    mo = p['mo_dt']
    if mo and NOW < mo:
        return f'<span class="tag soon">Mở bán 07:00 ngày {dmy(mo)}</span>'
    return '<span class="tag on">Đang mở bán</span>'


def gnum(k):
    return int(k[1:]) if re.match(r'^G\d+$', k) else 99


# Năm chặng nghề (anh chốt 30/12/2026): cả gói Lý thuyết lẫn gói Cầm tay chỉ việc đều chia theo chặng.
# CHANG là bốn chặng đã có gói. CHANG_SAU là chặng 5, mới giới thiệu, chưa có gói.
LT = json.load(open(os.path.join(ROOT, 'content', 'lo-trinh.json'), encoding='utf-8'))
CHANG = LT['chang']
CHANG_SAU = LT['sau']


def la_c(c):
    return bool(re.match(r'^C(\d|XV)', c))


def nen_cua(c):
    """Mã gói Lý thuyết cùng số với gói Cầm tay chỉ việc: C2 -> G2, CXV -> XV."""
    return 'XV' if c == 'CXV' else 'G' + c[1:]


def chang_cua(c):
    """Số chặng của một mã gói; 0 = dùng ở mọi chặng."""
    c = nen_cua(c) if la_c(c) else c
    return next((x['so'] for x in CHANG if c in x['nen'] + x['them']), 0)


def ten_chang(x):
    return f'Chặng {x["so"]} · {x["ten"]}'


GROUPS = [(ten_chang(x), [c for c in x['nen'] + x['them'] if c != 'HV']) for x in CHANG] + ([('Dùng ở mọi chặng', LT['moi_chang'])] if LT['moi_chang'] else [])

# Hai nhóm gói (anh chốt 26/12/2026): gói mã G… và XV là "Lý thuyết", gói mã C… là "Cầm tay chỉ việc".
# Công tắc: content/nhom-goi.json, "bat": true. Khi tắt, hoặc chưa có gói C nào tới giờ mở ("mo" trong products.json), trang không đổi gì.
# Gói C tự chuyển từ "Sắp mở" sang "Đang mở bán" ở lần dựng đầu tiên sau giờ mở. Chỉ thêm mã vào "cam_tay" khi anh đã duyệt gói đó.
# "cam_tay": danh sách [tiêu đề nhóm con, [mã gói]], mã phải có trong products.json và ảnh xem thử static/xem-thu/<mã>-0N.jpg.
NHOM = json.load(open(os.path.join(ROOT, 'content', 'nhom-goi.json'), encoding='utf-8'))
with open(os.path.join(ROOT, 'content', 'products.json'), encoding='utf-8') as _f:
    _MO_C = {c: datetime.fromisoformat(p['mo']) for c, p in json.load(_f).items() if la_c(c)}
MA_C = [c for _, codes in NHOM['cam_tay'] for c in codes if NOW >= _MO_C[c]] if NHOM['bat'] else []
NHOM_C = [(t, cs) for t, cs in [(ten_chang(x), [c for c in MA_C if chang_cua(c) == x['so']]) for x in CHANG]
          + [('Dùng ở mọi chặng', [c for c in MA_C if not chang_cua(c)])] if cs]


# Giới thiệu trước nhóm Cầm tay chỉ việc khi chưa bán (content/cam-tay-sap-mo.json).
# Gói đã mở bán (MA_C) tự rời danh sách sắp mở; trang video thử vẫn giữ để các bài đã đăng không bị liên kết hỏng. "clip": [[tiêu đề, tên tệp trong static/clip, không đuôi]], chỉ thêm clip anh đã duyệt.
SAP_MO = json.load(open(os.path.join(ROOT, 'content', 'cam-tay-sap-mo.json'), encoding='utf-8'))
CAM_TAY_URL = '/goi/cam-tay-chi-viec/'
SAP_C = [g for g in SAP_MO['goi'] if g['ma'] not in MA_C] if SAP_MO['bat'] else []
TT_C = {g['ma']: g for g in SAP_MO['goi']}


def sap_mo_bat():
    return bool(SAP_C)


def short_name(p):
    return re.sub(r'^(Gói|Cầm tay chỉ việc) C?\d+ – ', '', p['name'])


def goi_path(p):
    return f'/goi/{p["code"].lower()}-{slug(short_name(p))}/'


# ---------------------------------------------------------------- bốn chặng, hai lớp
def gia_ngan(p):
    """(giá đang áp dụng hoặc giá lúc mở, giá niêm yết nếu khác), cùng cách tính với price_html."""
    mo = p['mo_dt']
    if p.get('presale') and NOW <= PRESALE_END:
        return p['presale'], p['price']
    if (p.get('giaMo') or p.get('uuDai')) and mo and NOW < mo + timedelta(days=14):
        return (p.get('giaMo') or p['price']) - (p.get('uuDai') or 0), p['price']
    return p['price'], None


def dong_goi(p):
    gia, cu = gia_ngan(p)
    n = len(p.get('lessons') or [])
    mo = p['mo_dt']
    if p['code'] == 'HV':
        link, ten, sub = SHOP + '?p=HV', 'Hội viên lộ trình 60 bài', '42 bài video, xem 12 tháng'
    else:
        link, ten, sub = goi_path(p), short_name(p), f'{n} {"video thực hành" if la_c(p["code"]) else "bài"}'
    nut = (f'<span class="tag soon">Mở {mo:%d/%m}</span>' if mo and NOW < mo else
           f'<a class="btn sm" href="{SHOP}?p={p["code"]}" aria-label="Đăng ký {e(ten)}">Đăng ký</a>')
    was = f' <s>{vnd(cu)}</s>' if cu else ''
    return (f'<li><div><a href="{link}">{e(ten)}</a><span>{sub} · <b>{vnd(gia)}</b>{was}</span></div>{nut}</li>')


def dong_sap_mo(g):
    mo = ngay_mo_c(g['ma'])
    return (f'<li><div><a href="{CAM_TAY_URL}#{g["ma"].lower()}">{e(g["ten"])}</a>'
            f'<span>{g["video"]} video thực hành · <b>{vnd(g["gia_mo"])}</b> <s>{vnd(g["gia"])}</s></span></div>'
            f'<span class="tag soon">{"Mở " + format(mo, "%d/%m") if NOW < mo else "Sắp mở"}</span></li>')


def gia_luc(p, t):
    """Giá áp dụng ở thời điểm t (cùng cách tính với priceOf_ của trang bán)."""
    if p.get('presale') and t <= PRESALE_END:
        return p['presale']
    mo = p['mo_dt']
    if (p.get('giaMo') or p.get('uuDai')) and mo and t < mo + timedelta(days=14):
        return (p.get('giaMo') or p['price']) - (p.get('uuDai') or 0)
    return p['price']


# Combo full theo chặng: khai ở lo-trinh.json ("full"), phải khớp CHANG_GOI / FULL_CHANG trong Apps Script (mã L1–L4, T1–T4).
FULL_CT_BAN = False  # True khi combo Cầm tay chỉ việc đã mở trên trang bán
FULL_CT_DU_KIEN = '20/01'
CHENH_CT = 400000  # giá niêm yết gói Cầm tay = Lý thuyết cùng số + 400k (anh duyệt 26/12)


SO_BAI_C = json.load(open(os.path.join(ROOT, 'content', 'cam-tay-so-bai.json'), encoding='utf-8'))


def ma_cam_tay(g):
    """Mã gói Cầm tay chỉ việc cùng số với gói Lý thuyết: G2 -> C2, XV -> CXV."""
    return 'CXV' if g == 'XV' else 'C' + g[1:]


def so_bai(c, P):
    """Số bài của một gói: đếm danh sách bài thật; gói Cầm tay chưa nạp thì lấy content/cam-tay-so-bai.json."""
    return len(P[c]['lessons']) if c in P and P[c].get('lessons') else SO_BAI_C[c]


def kho_chang(x, P):
    """Hàng hóa của một chặng theo hai lớp: {lt|ct: (số gói, số bài, số gói đang bán)}."""
    lt = [c for c in x['nen'] + x['them'] if c != 'HV']
    ct = [ma_cam_tay(c) for c in lt]
    return {k: (len(ds), sum(so_bai(c, P) for c in ds), sum(1 for c in ds if (c in MA_C if la_c(c) else not P[c]['mo_dt'] or NOW >= P[c]['mo_dt'])))
            for k, ds in (('lt', lt), ('ct', ct))}


def full_chang(x, P):
    """Hai combo full của một chặng: mã, số gói, giá, giá mua lẻ cộng lại, ngày mở."""
    f = x['full']
    ma = [c for c in x['nen'] + x['them'] if c != 'HV'] + f['them']
    mo = datetime.fromisoformat(f['mo_lt'])
    t = max(NOW, mo)
    nay, niem = sum(gia_luc(P[c], t) for c in ma), sum(P[c]['price'] for c in ma)
    bai = sum(so_bai(c, P) for c in ma)
    chu = f'{len(ma)} gói, {bai} bài' + (', gồm cả gói AI cho kỹ sư' if 'G25' in ma else '') + (', không gồm Hội viên' if 'HV' in x['nen'] else '')
    le = (f'{vnd(nay)} theo giá mở bán, ' if nay < niem else '') + f'{vnd(niem)} theo giá niêm yết'
    return {'n': len(ma), 'ma': ma,
            'lt': {'c': f'L{x["so"]}', 'ten': f'Full Lý thuyết chặng {x["so"]}', 'gia': f['lt'], 'le': le, 'mo': mo, 'ban': NOW >= mo,
                   'nut': f'mở {mo:%d/%m}', 'sub': chu},
            'ct': {'c': f'T{x["so"]}', 'ten': f'Full Cầm tay chỉ việc chặng {x["so"]}', 'gia': f['ct'],
                   'le': f'{vnd(niem + CHENH_CT * len(ma))} theo giá niêm yết', 'ban': FULL_CT_BAN,
                   'nut': f'mở khi đủ gói, dự kiến {FULL_CT_DU_KIEN}', 'sub': f'{len(ma)} gói, {sum(so_bai(ma_cam_tay(c), P) for c in ma)} bài thực hành, kèm {len(ma)} gói Lý thuyết cùng chủ đề'}}


def full_dong(o):
    nut = f'<a href="{SHOP}?p={o["c"]}">Đăng ký combo</a>' if o['ban'] else o['nut']
    return f'<p class="combo"><b>{o["ten"]}</b> ({o["sub"]}): <b>{vnd(o["gia"])}</b> · {nut}<br><small>Mua lẻ từng gói: {o["le"]}</small></p>'


def hai_lop(x, P, h='h3'):
    """Hai lớp gói của một chặng: Lý thuyết (nền) rồi Cầm tay chỉ việc."""
    full = full_chang(x, P)
    combo = ''
    for c in x['combo']:
        p = P[c]
        tong = sum(gia_ngan(P[g])[0] for g in COMBO_GOI.get(c, []))
        gia = gia_ngan(p)[0]
        re_hon = f', rẻ hơn mua lẻ {vnd(tong - gia)}' if tong > gia else ''
        nut = f'mở {p["mo_dt"]:%d/%m}' if NOW < p['mo_dt'] else f'<a href="{SHOP}?p={c}">Đăng ký combo</a>'
        combo += f'<p class="combo"><b>{e(p["name"])}</b>: {vnd(gia)}{re_hon} · {nut}</p>'
    them = ''
    if x['them']:
        them = (f'<details><summary>Học thêm theo việc đang làm ({len(x["them"])} gói)</summary><ul class="goi-ds">'
                + ''.join(dong_goi(P[c]) for c in x['them']) + '</ul></details>')
    co = [c for c in MA_C if chang_cua(c) == x['so']]
    sap = [g for g in SAP_C if chang_cua(g['ma']) == x['so']]
    if co or sap:
        ct = '<ul class="goi-ds">' + ''.join(dong_goi(P[c]) for c in co) + ''.join(dong_sap_mo(g) for g in sap) + '</ul>'
    else:
        ct = ('<p class="cho">Các gói Cầm tay chỉ việc của chặng này sắp mở. Bạn học lớp Lý thuyết trước để có nền.</p>')
    xem = f'<p class="cho"><a href="{CAM_TAY_URL}">Xem thử cách dạy Cầm tay chỉ việc ›</a></p>' if SAP_MO['bat'] else ''
    return f'''<div class="hai-lop">
<div class="lop lt"><p class="lop-so">Lớp 1 · Học trước</p><{h}>Lý thuyết</{h}><p class="lop-mt">Hiểu việc: nguyên tắc, cách tính, lỗi hay gặp. Đây là nền cho lớp 2.</p>
<ul class="goi-ds">{"".join(dong_goi(P[c]) for c in x["nen"])}</ul>{them}{full_dong(full["lt"])}{combo}</div>
<div class="lop ct"><p class="lop-so">Lớp 2 · Học tiếp</p><{h}>Cầm tay chỉ việc</{h}><p class="lop-mt">Tự làm được: mở máy, làm từng bước theo video. Mỗi gói kèm trọn gói Lý thuyết cùng chủ đề.</p>
{ct}{full_dong(full["ct"])}{xem}</div>
</div>'''


COMBO_GOI = {'COMBO3': ['G17', 'G18', 'G19']}


def bai_nghe():
    """Bài về lộ trình nghề: content/nghe/*.html, đầu file là chú thích giống content/mau."""
    d = os.path.join(ROOT, 'content', 'nghe')
    ds = []
    for fn in sorted(os.listdir(d)):
        with open(os.path.join(d, fn), encoding='utf-8') as f:
            raw = f.read()
        mm = re.match(r'<!--(.*?)-->\s*', raw, re.S)
        m = {k.strip(): v.strip() for k, v in (l.split(':', 1) for l in mm.group(1).strip().splitlines())}
        ds.append(dict(m, than=raw[mm.end():], path=f'/bai-viet/{m["slug"]}/'))
    return ds


def the_nghe(m):
    return (f'<a class="card art" href="{m["path"]}">{anh_nho(m["anh"])}<span class="kick">{e(m["kick"])}</span><b>{e(m["short"])}</b>'
            f'<span class="sub">{e(m["desc"])}</span></a>')


def build_nghe(P):
    ds = bai_nghe()
    for m in ds:
        x = next((c for c in CHANG if str(c['so']) == m.get('chang')), None)
        than = chen_anh(m['than']).replace('{{cac-chang}}', '<div class="cards two">' + ''.join(the_nghe(o) for o in ds if o is not m) + '</div>')
        if x:
            than = than.replace('{{chang}}', hai_lop(x, P))
        khac = ''.join(f'<li><a href="{o["path"]}">{e(o["title"])}</a></li>' for o in ds if o is not m)
        d = datetime.fromisoformat(m['date'])
        page(m['path'], m['title'], m['desc'], f'''<article class="wrap narrow post">
<p class="crumb"><a href="/bai-viet/">Bài viết</a> › Lộ trình nghề</p>
<h1>{e(m["title"])}</h1>
<p class="meta"><time datetime="{m["date"]}">{dmy(d)}</time> · {e(m["kick"])}</p>
{anh(m["anh"], dau=True)}
{than}
<p><a class="btn" href="/{"#chang-" + m["chang"] if x else ""}">{"Xem chặng này trên lộ trình" if x else "Chọn chặng của bạn"}</a></p>
{gift_box("lo-trinh-" + (m.get("chang") or "0"))}
{f"<h2>Các bài khác về lộ trình nghề</h2><ul class=more>{khac}</ul>" if x else ""}
</article>''', jsonld={'@context': 'https://schema.org', '@type': 'Article', 'headline': m['title'], 'inLanguage': 'vi',
             'datePublished': m['date'], 'author': {'@type': 'Organization', 'name': 'Site Note CC'},
             'publisher': {'@type': 'Organization', 'name': 'Site Note CC', 'logo': SITE + '/static/logo-256.png'},
             'mainEntityOfPage': SITE + m['path']}, og_img=f'/static/anh/{m["anh"]}.jpg')
    return ds


# ---------------------------------------------------------------- pages
def build_articles():
    meta = json.load(open(os.path.join(ROOT, 'content', 'lessons', 'meta.json'), encoding='utf-8'))
    arts = []
    for code in sorted(meta):
        m = meta[code]
        d = datetime.fromisoformat(m['date']).replace(hour=7, tzinfo=VN)
        if d > NOW and not PREVIEW:
            continue
        lm, blocks = parse_lesson(open(os.path.join(ROOT, 'content', 'lessons', code + '.txt'), encoding='utf-8').read())
        arts.append(dict(kind='lesson', code=code, title=lm['title'], date=d, meta=m, blocks=blocks,
                         hp=HP_NAMES.get(code[:4], ''), path=f'/bai-viet/{slug(lm["title"])}/',
                         sub=blocks[0].get('sub', '') if blocks else ''))
    tdir = os.path.join(ROOT, 'content', 'tct')
    for fn in sorted(os.listdir(tdir)):
        if not fn.endswith('.txt'):
            continue
        lm, blocks = parse_lesson(open(os.path.join(tdir, fn), encoding='utf-8').read())
        arts.append(dict(kind='tct', code=lm['id'], title=lm['title'], date=None, meta={}, blocks=blocks,
                         hp='Tin công trường', path=f'/bai-viet/{slug(lm["title"])}/',
                         sub=blocks[0].get('sub', '') if blocks else ''))
    return arts


def related_goi(text, P):
    """Gợi ý 2 gói theo từ khóa trong bài."""
    rules = [('an toàn|giàn giáo|ngã cao|JSA', ['G17', 'G10']), ('cốt thép|cốp pha|bê tông', ['G18', 'G1']),
             ('nghiệm thu|hồ sơ chất lượng|ITP', ['G1', 'G24']), ('khối lượng|thanh toán|BOQ', ['G2', 'G13']),
             ('tiến độ', ['G3', 'G15']), ('cọc|tầng hầm|hố đào|tường vây', ['G4', 'G7']),
             ('hoàn thiện|chống thấm|ốp lát|trát|sơn', ['G19', 'G1']), ('trắc đạc|cao độ|địa chất', ['G22', 'G4']),
             ('cao tầng|chu kỳ sàn|cẩu tháp', ['G8', 'G3']), ('hợp đồng|phát sinh', ['G6', 'G24']),
             ('xin việc|phỏng vấn|lộ trình|bậc thang|chỉ huy', ['XV', 'G5'])]
    for pat, codes in rules:
        if re.search(pat, text, re.I):
            return [P[c] for c in codes]
    return [P['G17'], P['G1']]


def article_page(a, P, arts):
    body_html, toc = render_blocks(a['blocks'])
    ten, chu = ANH['bai'].get(a['code'], (None, ''))
    hinh = anh(ten, chu, dau=a['kind'] == 'tct') if ten else ''
    if ten and a['kind'] == 'lesson':  # đầu bài đã có video, ảnh nằm trước mục thứ hai để cắt đoạn chữ dài
        cho = [m.start() for m in re.finditer('<h2 ', body_html)]
        i = cho[1] if len(cho) > 1 else len(body_html)
        body_html, hinh = body_html[:i] + hinh + '\n' + body_html[i:], ''
    m = a['meta']
    intro = ''
    video = ''
    if m.get('youtube'):
        video = (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{e(m["youtube"])}" '
                 f'title="{e(a["title"])}" loading="lazy" allowfullscreen></iframe></div>')
    elif a['kind'] == 'lesson':
        video = f'<p class="note">Video bài này có trên <a href="{YT}">kênh YouTube Site Note CC</a>.</p>'
    toc_html = ''
    if toc:
        toc_html = '<nav class="toc"><b>Nội dung bài</b><ol>' + ''.join(
            f'<li><a href="#{h}">{e(t)}</a></li>' for h, t in toc) + '</ol></nav>'
    rel = related_goi(a['title'] + ' ' + body_html, P)
    rel_html = '<div class="cards two">' + ''.join(goi_card(p) for p in rel) + '</div>'
    nxt = ''
    if a['meta'].get('next') or True:
        others = [x for x in arts if x is not a][:3]
        nxt = '<ul class="more">' + ''.join(f'<li><a href="{x["path"]}">{e(x["title"])}</a></li>' for x in others) + '</ul>'
    when = f'<time datetime="{a["date"].date().isoformat()}">{dmy(a["date"])}</time> · ' if a['date'] else ''
    desc = (a['sub'] + '. ' if a['sub'] else '') + (m.get('story', '')[:120] if m.get('story') else a['title'])
    body = f'''<article class="wrap narrow post">
<p class="crumb"><a href="/bai-viet/">Bài viết</a> › {e(a["hp"])}</p>
<h1>{e(a["title"])}</h1>
<p class="meta">{when}{"Bài miễn phí trong lộ trình 60 bài “Hành trang cho tân kỹ sư”" if a["kind"] == "lesson" else "Tin công trường"}</p>
{intro}{hinh}
{video}
{toc_html}
{body_html}
{gift_box(slug(a["code"]))}
<h2>Học sâu hơn</h2>
<p>Hai gói có nội dung gần nhất với bài này. Mỗi gói gồm video bài giảng, ebook PDF và biểu mẫu Excel.</p>
{rel_html}
<h2>Đọc tiếp</h2>
{nxt}
</article>'''
    ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': a['title'], 'inLanguage': 'vi',
          'publisher': {'@type': 'Organization', 'name': 'Site Note CC', 'logo': SITE + '/static/logo-256.png'},
          'author': {'@type': 'Organization', 'name': 'Site Note CC'}, 'mainEntityOfPage': SITE + a['path']}
    if a['date']:
        ld['datePublished'] = a['date'].isoformat()
    page(a['path'], a['title'], desc[:160], body, jsonld=ld, og_img=f'/static/anh/{ten}.jpg' if ten else '/static/og.png')


def article_card(a):
    when = dmy(a['date']) if a['date'] else 'Tin công trường'
    return (f'<a class="card art" href="{a["path"]}">{anh_nho(ANH["bai"][a["code"]][0]) if a["code"] in ANH["bai"] else ""}<span class="kick">{e(a["hp"])}</span>'
            f'<b>{e(a["title"])}</b>{"" if a["sub"].lower() in a["title"].lower() else "<span class=sub>" + e(a["sub"]) + "</span>"}<span class="when">{when}</span></a>')


def goi_card(p):
    n = len(p.get('lessons') or [])
    return (f'<a class="card goi" href="{goi_path(p)}"><img src="/static/xem-thu/{p["code"]}-01.jpg" alt="" loading="lazy">'
            f'<div><span class="kick">{"Gói Xin việc" if p["code"] == "XV" else "Cầm tay chỉ việc" if la_c(p["code"]) else "Gói " + p["code"][1:]}'
            f'{" · " + str(n) + " bài" if n else ""}</span><b>{e(short_name(p))}</b>{status_html(p)}</div></a>')


def ngay_mo_c(ma=None):
    """Ngày mở của một gói Cầm tay: lấy theo products.json, không có thì theo ngày chung."""
    return _MO_C.get(ma) or datetime.fromisoformat(SAP_MO['mo'])


def sap_mo_tag(co_ngay=True, ma=None):
    mo = ngay_mo_c(ma)
    return f'<span class="tag soon">Sắp mở{" " + dmy(mo) if co_ngay and NOW < mo else " bán"}</span>'


def sap_mo_the(goi=None):
    return '<div class="cards">' + ''.join(
        f'<a class="card" href="{CAM_TAY_URL}#{g["ma"].lower()}"><span class="kick">Cầm tay chỉ việc</span><b>{e(g["ten"])}</b>'
        f'<span class="sub">{g["video"]} video thực hành, khoảng {g["phut"]} phút, kèm trọn gói Lý thuyết cùng chủ đề</span>'
        f'<span><span class="price">{vnd(g["gia_mo"])}</span> <span class="was">{vnd(g["gia"])}</span></span>{sap_mo_tag(ma=g["ma"])}</a>'
        for g in goi or SAP_C) + '</div>'


def build_cam_tay(P):
    if not SAP_MO['bat']:
        return
    mo = datetime.fromisoformat(SAP_MO['mo'])
    khoi = ''
    for g in sorted(SAP_MO['goi'], key=lambda g: ngay_mo_c(g['ma'])):
        mo_g = ngay_mo_c(g['ma'])
        lt = P[g['ly_thuyet']]
        dang = g['ma'] in MA_C
        gia = (f'{price_html(P[g["ma"]])} {status_html(P[g["ma"]])}' if dang else
               f'<span class="price">{vnd(g["gia_mo"])}</span> <span class="was">{vnd(g["gia"])}</span> {sap_mo_tag(ma=g["ma"])}'
               f'<small>Giá mở bán {vnd(g["gia_mo"])} trong 14 ngày đầu' + (f' (từ {dmy(mo_g)} đến {dmy(mo_g + timedelta(days=13))})' if NOW < mo_g else '') + f', sau đó {vnd(g["gia"])}.</small>')
        nut = f'<p><a class="btn" href="{SHOP}?p={g["ma"]}">Đăng ký gói này</a> <a href="{goi_path(P[g["ma"]])}">Xem danh sách bài ›</a></p>' if dang else ''
        khoi += f'''<section class="blk" id="{g["ma"].lower()}"><h2>{e(g["ten"])}</h2>
<div class="buy">{gia}</div>{nut}
<p><b>Học xong, bạn tự làm được:</b></p><ul class="check">{"".join(f"<li>{e(x)}</li>" for x in g["lam_duoc"])}</ul>
<p><b>Trong gói:</b> {g["video"]} video thực hành, khoảng {g["phut"]} phút. {e(g["kem"])}</p>
<p>Kèm trọn <a href="{goi_path(lt)}">{e(lt["name"])}</a> của nhóm Lý thuyết ({len(lt["lessons"])} video, {"ebook" if lt.get("khong_excel") else "ebook và Excel"}).</p>
{f'<p class="note">{e(g["luu_y"])}</p>' if g.get("luu_y") else ""}</section>'''
    clip = ''
    if SAP_MO['clip']:
        clip = '<h2>Xem thử cách dạy</h2><p>Bốn đoạn ngắn, mỗi đoạn làm một việc cụ thể trên Excel hoặc Microsoft Project.</p><div class="clips">' + ''.join(
            f'<div><video controls playsinline preload="none" poster="/static/clip/{e(v)}.jpg" src="/static/clip/{e(v)}.mp4" aria-label="{e(t)}"></video><p class="cap">{e(t)}</p></div>'
            for t, v in SAP_MO['clip']) + '</div>'
    tinh = (f'Các gói đầu tiên mở bán {"07:00 ngày " + dmy(mo) if NOW < mo else "thời gian tới"}. Hiện chưa nhận đăng ký.' if not MA_C else
            'Các gói đã mở bán có nút Đăng ký ngay bên dưới.' + (' Gói ghi "Sắp mở" chưa nhận đăng ký.' if SAP_C else ''))
    page(CAM_TAY_URL, 'Cầm tay chỉ việc: học theo từng bước trên một công việc cụ thể',
         'Các gói Cầm tay chỉ việc cho sinh viên và tân kỹ sư xây dựng: khối lượng, tiến độ trên MS Project, chi phí, BIM, bản vẽ shop, hoàn thiện, AI.',
         f'''<section class="wrap narrow post">
<p class="crumb"><a href="/goi/">Các gói học</a> › Cầm tay chỉ việc</p>
<h1>Cầm tay chỉ việc</h1>
<p class="lead">{e(NHOM["mo_ta_cam_tay"])} Bạn mở máy và làm theo từng bước trong video.</p>
<p>{tinh}</p>
{clip}{khoi}
<p class="note">Hình trong video là màn hình dựng lại, giọng đọc do máy tạo (AI). Số liệu là ví dụ để học.</p>
<p>Muốn học ngay phần nguyên tắc và cách tính? <a href="/goi/">Xem các gói Lý thuyết</a>.</p>
<p class="note">Có câu hỏi về các gói này? <a href="{SHOP}?p=HOI">Hỏi tại đây</a></p>
{gift_box("cam-tay-chi-viec")}</section>''')


def build_goi(P):
    def khoi(groups, lop):
        out = ''
        for title, codes in groups:
            x = next((c for c in CHANG if ten_chang(c) == title), None)
            out += (f'<h3 id="{lop}-{x["so"] if x else 0}">{e(title)}</h3>' + (f'<p class="chang-mt">{e(x["cau"])} ({x["nam"]}).</p>' if x else '')
                    + '<div class="cards">' + ''.join(goi_card(P[c]) for c in codes) + '</div>')
        return out

    kho = {x['so']: kho_chang(x, P) for x in CHANG}
    tong = {k: tuple(sum(v[k][i] for v in kho.values()) for i in range(3)) for k in ('lt', 'ct')}

    def o_kho(n, bai, ban, neo=None):
        so = f'{n} gói · {bai} bài'
        tt = (f'<span class="k-ban">Đang bán {ban} gói</span>' if ban else '') + (f'<span class="k-sap">Sắp mở {n - ban} gói</span>' if n > ban else '')
        return f'<td>{f"""<a href="#{neo}">{so}</a>""" if neo else f"<b>{so}</b>"}<small>{tt}</small></td>'

    def ct_sap(n):
        c, g = [m for m in MA_C if chang_cua(m) == n], [g for g in SAP_C if chang_cua(g['ma']) == n]
        the = '<div class="cards">' + ''.join(goi_card(P[m]) for m in c) + '</div>' if c else ''
        x = next(x for x in CHANG if x['so'] == n)
        cho = [m for m in map(ma_cam_tay, (k for k in x['nen'] + x['them'] if k != 'HV')) if m not in c and m not in [s['ma'] for s in g]]
        cho = (f'<details class="sap-ds"{"" if c or g else " open"}><summary>Sắp mở {"thêm " if c or g else ""}{len(cho)} gói, {sum(so_bai(m, P) for m in cho)} bài</summary><ul>'
               + ''.join(f'<li>{e(short_name(P[nen_cua(m)]))} <span>{so_bai(m, P)} bài</span></li>' for m in cho) + '</ul></details>') if cho else ''
        return the + (sap_mo_the(g) if g else '') + cho

    bang = ('<div class="cuon"><table class="hai-chieu kho"><thead><tr><th>Chặng nghề</th><th class="lt">Lớp 1 · Lý thuyết<small>Hiểu việc, làm nền</small></th>'
            '<th class="ct">Lớp 2 · Cầm tay chỉ việc<small>Tự làm được từng bước</small></th></tr></thead><tbody>'
            + ''.join(f'<tr><td><b>{e(ten_chang(x))}</b><small>{x["nam"]}</small></td>'
                      + o_kho(*kho[x['so']]['lt'], f'ly-thuyet-{x["so"]}') + o_kho(*kho[x['so']]['ct'], f'cam-tay-{x["so"]}') + '</tr>' for x in CHANG)
            + f'<tr><td><b>{e(ten_chang(CHANG_SAU))}</b><small>{CHANG_SAU["nam"]}</small></td><td colspan="2"><span class="cho">Sẽ giới thiệu sau</span></td></tr>'
            + f'<tr class="tong"><td><b>Tổng cộng</b><small>{tong["lt"][0] + tong["ct"][0]} gói · {tong["lt"][1] + tong["ct"][1]} bài</small></td>{o_kho(*tong["lt"])}{o_kho(*tong["ct"])}</tr>'
            + '</tbody></table></div>')
    ly_thuyet = (f'<section class="lop-dau lt" id="ly-thuyet"><p class="lop-so">Lớp 1 · Học trước</p><h2>{e(NHOM["ten_ly_thuyet"])}</h2>'
                 f'<p>{e(NHOM["mo_ta_ly_thuyet"])} Lớp này là nền cho Cầm tay chỉ việc.</p></section>' + khoi(GROUPS, 'ly-thuyet'))
    cam_tay = ''
    if NHOM_C or SAP_MO['bat']:
        cam_tay = (f'<section class="lop-dau ct" id="cam-tay"><p class="lop-so">Lớp 2 · Học tiếp</p><h2>{e(NHOM["ten_cam_tay"])}</h2>'
                   f'<p>{e(NHOM["mo_ta_cam_tay"])} Mỗi gói kèm trọn gói Lý thuyết cùng chủ đề.'
                   + (f' <a href="{CAM_TAY_URL}">Xem video thử ›</a>' if SAP_MO['bat'] else '') + '</p></section>'
                   + ''.join(f'<h3 id="cam-tay-{x["so"]}">{e(ten_chang(x))}</h3>{ct_sap(x["so"])}' for x in CHANG)
                   + khoi([t for t in NHOM_C if t[0] == 'Dùng ở mọi chặng'], 'cam-tay'))
    def o_full(o):
        nut = f'<a href="{SHOP}?p={o["c"]}">Đăng ký</a>' if o['ban'] else o['nut'][0].upper() + o['nut'][1:]
        return f'<td><b class="price">{vnd(o["gia"])}</b><small>{o["sub"]}</small><small>Mua lẻ: {o["le"]}</small><small>{nut}</small></td>'
    ca_chang = ('<h2 id="ca-chang">Mua trọn một chặng</h2><p>Học hết các gói của một chặng thì mua combo rẻ hơn mua lẻ từng gói.</p>'
                '<div class="cuon"><table class="hai-chieu ca-chang"><thead><tr><th>Chặng nghề</th><th class="lt">Full Lý thuyết</th><th class="ct">Full Cầm tay chỉ việc</th></tr></thead><tbody>'
                + ''.join(f'<tr><td><b>{e(ten_chang(x))}</b></td>{o_full(full_chang(x, P)["lt"])}{o_full(full_chang(x, P)["ct"])}</tr>' for x in CHANG)
                + '</tbody></table></div>')
    sections = bang + ca_chang + ly_thuyet + cam_tay
    combos = [P[c] for c in ['COMBO3', 'STHV', 'STXV', 'SOTAY', 'HV'] if c in P]
    rows = ''.join(f'<tr><td>{e(p["name"])}</td><td>{LT["combo_cho"].get(p["code"], "")}</td><td>{price_html(p)}</td><td>{status_html(p)}</td></tr>' for p in combos)
    body = f'''<section class="wrap">
<h1>Các gói học</h1>
<p class="lead">Có hai loại gói. Lý thuyết giúp bạn hiểu việc. Cầm tay chỉ việc giúp bạn tự làm ra được. Cả hai đều chia theo chặng nghề, nên bạn chỉ cần tìm đúng chặng của mình.</p>
<p class="kho-tong"><b>Tất cả {tong["lt"][0] + tong["ct"][0]} gói, {tong["lt"][1] + tong["ct"][1]} bài:</b> {tong["lt"][0]} gói Lý thuyết ({tong["lt"][1]} bài) và {tong["ct"][0]} gói Cầm tay chỉ việc ({tong["ct"][1]} bài). Hiện đang bán {tong["lt"][2] + tong["ct"][2]} gói, các gói còn lại sắp mở. Gói Hội viên 60 bài và Sổ tay 60 bài là sản phẩm riêng, không tính vào số này.</p>
<p class="note">Chưa rõ mình ở chặng nào? <a href="/">Xem năm chặng của nghề</a>. Bấm vào từng gói để xem thử 5 trang đầu ebook và danh sách bài.</p>
{sections}
<h2>Combo, Sổ tay và Hội viên</h2>
<div class="cuon"><table class="price-table"><thead><tr><th>Sản phẩm</th><th>Chặng</th><th>Giá</th><th>Tình trạng</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">Giá và ngày mở bán trên trang đăng ký là chính xác nhất. Thanh toán bằng chuyển khoản QR, hệ thống tự xác nhận và gửi tài liệu qua Gmail. Xem <a href="/chinh-sach/">chính sách mua và xem</a>.</p>
<p><a class="btn" href="{SHOP}">Đến trang đăng ký</a></p>
<p class="note">Còn phân vân? <a href="{SHOP}?p=HOI">Hỏi trước khi mua</a></p>
</section>'''
    page('/goi/', 'Các gói học cho kỹ sư xây dựng', 'Gói video, ebook và biểu mẫu Excel cho kỹ sư hiện trường: hồ sơ nghiệm thu, khối lượng, tiến độ, biện pháp thi công, an toàn, BIM, đấu thầu, AI.', body)

    for title, codes in NHOM_C + GROUPS:
        for c in codes:
            p = P[c]
            lessons = ''.join(f'<li>{e(x)}</li>' for x in p.get('lessons') or [])
            imgs = ''.join(f'<a href="/static/xem-thu/{c}-0{i}.jpg" target="_blank"><img src="/static/xem-thu/{c}-0{i}.jpg" alt="Trang {i} ebook {e(short_name(p))}" loading="lazy"></a>' for i in range(1, 6))
            n = len(p.get('lessons') or [])
            tt, ct = TT_C.get(c) or {}, la_c(c)
            kx = p.get('khong_excel'); tl = 'ebook PDF' if kx else 'ebook PDF và biểu mẫu Excel'
            gioi = (f'{n} video thực hành, mỗi video làm một việc cụ thể trên {tt.get("phan_mem", "Excel")}. Kèm hướng dẫn PDF, tệp mẫu và trọn gói Lý thuyết cùng chủ đề.' if ct else
                    f'{n} bài: mỗi bài có video giảng giải, ebook PDF có hình vẽ và bảng tra. Gói này không có biểu mẫu Excel.' if kx else
                    f'{n} bài: mỗi bài có video giảng giải, ebook PDF và biểu mẫu Excel kèm theo.')
            them = ''
            if ct:
                lt = P[nen_cua(c)]
                them = ((f'<h2>Học xong, bạn tự làm được</h2><ul class="check">{"".join(f"<li>{e(x)}</li>" for x in tt["lam_duoc"])}</ul><p><b>Tài liệu kèm theo:</b> {e(tt["kem"])}</p>' + (f'<p class="note">{e(tt["luu_y"])}</p>' if tt.get('luu_y') else '') if tt else '')
                        + f'<p>Kèm trọn <a href="{goi_path(lt)}">{e(lt["name"])}</a> của nhóm Lý thuyết. Bạn đã mua gói đó? Khi đăng ký, nhập mã đơn cũ để chỉ trả phần thêm.</p>'
                        '<p class="note">Hình trong video là màn hình dựng lại, giọng đọc do máy tạo (AI). Số liệu là ví dụ để học.</p>')
                imgs = imgs.replace('alt="Trang ', 'alt="Hình ').replace(' ebook ', ' trong video ')
            xem = ('<h2>Hình trong video</h2>' if ct else '<h2>Xem thử 5 trang đầu ebook</h2>')
            mo_ta = f'{short_name(p)}: {gioi}' if ct else f'{short_name(p)}: {n} bài video, {tl} cho kỹ sư xây dựng. Xem thử ebook và danh sách bài.'
            body = f'''<section class="wrap">
<p class="crumb"><a href="/goi/">Các gói học</a> › {e(NHOM["ten_cam_tay"] if la_c(c) else NHOM["ten_ly_thuyet"])} › {e(title)}</p>
<div class="goi-head">
<div><h1>{e(p["name"])}</h1>
<p class="lead">{gioi}</p>
<div class="buy">{price_html(p)} {status_html(p)}</div>
<p><a class="btn" href="{SHOP}?p={c}">Đăng ký gói này</a></p>
<p class="note">Còn phân vân? <a href="{SHOP}?p=HOI">Hỏi trước khi mua</a></p>
<ul class="check small"><li>Xem video 12 tháng kể từ ngày mua</li><li>{'Ebook' if kx else 'Ebook và Excel'} tải về giữ mãi</li><li>Tự động gửi qua Gmail sau khi chuyển khoản</li></ul></div>
<img class="cover" src="/static/xem-thu/{c}-01.jpg" alt="{"Hình trong video" if ct else "Bìa ebook"} {e(short_name(p))}">
</div>
<h2>Danh sách bài</h2>
<ol class="lessons">{lessons}</ol>{them}
{xem}
<p class="note">Bấm vào ảnh để xem cỡ lớn.</p>
<div class="pages">{imgs}</div>
{gift_box("goi-" + c.lower(), "Chưa sẵn sàng mua? Nhận mẫu Biên bản nghiệm thu công việc miễn phí")}
</section>'''
            ld = {'@context': 'https://schema.org', '@type': 'Course', 'name': p['name'], 'inLanguage': 'vi',
                  'description': f'{n} bài video, {tl} cho kỹ sư xây dựng.',
                  'provider': {'@type': 'Organization', 'name': 'Site Note CC', 'sameAs': SITE}}
            page(goi_path(p), p['name'], mo_ta, body, jsonld=ld, og_img=f'/static/xem-thu/{c}-01.jpg')


TOOLS = [
    ('trong-luong-thep', 'Tính trọng lượng cốt thép', 'Nhập đường kính, chiều dài và số thanh, ra số kg từng dòng và tổng, kèm số cây 11,7 m.', 'G18'),
    ('khoi-luong-be-tong', 'Tính khối lượng bê tông và số xe bồn', 'Cộng nhiều cấu kiện, cộng hao hụt, ra số m³ cần đặt và số chuyến xe bồn.', 'G18'),
    ('gach-xay-tuong', 'Tính số gạch xây và vữa', 'Diện tích tường trừ cửa, cỡ gạch, chiều dày mạch: ra số viên và m³ vữa.', 'G19'),
    ('gach-lat-va-son', 'Tính gạch lát nền và sơn tường', 'Số viên, số hộp gạch lát và số lít sơn cho một phòng hoặc một tầng.', 'G19'),
    ('ngay-hoan-thanh', 'Tính ngày hoàn thành theo ngày làm việc', 'Ngày bắt đầu, số ngày làm việc, ngày nghỉ trong tuần và ngày lễ: ra ngày kết thúc.', 'G3'),
]


GAMES = [
    {'path': '/tro-choi/', 'img': 'og-game.png', 'ten': 'Kỹ sư du ký',
     'mo_ta': '18 màn theo đời một kỹ sư: soi bản vẽ, ép cọc, giữ chu kỳ tầng, trực bão, đấu thầu.'},
    {'path': '/tro-choi/an-toan/', 'img': 'og-ve-nha-an-toan.png', 'ten': 'Về nhà an toàn',
     'mo_ta': '21 màn về an toàn công trường: đồ bảo hộ, vật rơi, giàn giáo, cẩu, điện, hố đào, sơ cứu.'},
    {'path': '/tro-choi/nha-thuan-huong/', 'img': 'og-game.png', 'ten': 'Nhà thuận hướng',
     'mo_ta': '24 màn để hiểu ngôn ngữ phong thủy của chủ nhà: la bàn, hướng cửa, đặt bếp, động thổ.'},
    {'path': '/tro-choi/lap-thep/', 'img': 'og-game.png', 'ten': 'Lắp thép đúng bản vẽ',
     'mo_ta': '4 màn đọc bản vẽ rồi tự tay lắp cốt thép cột, vách, dầm, sàn, đúng trình tự ngoài công trường.'},
    {'path': '/tro-choi/lap-cop-pha/', 'img': 'og-game.png', 'ten': 'Lắp cốp pha',
     'mo_ta': '2 màn lên khuôn cột, dầm, sàn: cốp pha ván với giàn Ringlock, rồi cốp pha nhôm.'},
    {'path': '/tro-choi/xay-trat/', 'img': 'og-game.png', 'ten': 'Xây trát tường',
     'mo_ta': '2 màn xây tường gạch ống có cửa và lanh tô, rồi ghém mốc, trát hai lớp, gõ tìm chỗ bộp.'},
    {'path': '/tro-choi/chong-tham/', 'img': 'og-game.png', 'ten': 'Chống thấm',
     'mo_ta': '2 màn chống thấm cổ ống, sàn vệ sinh, mái, rồi dò nguồn và sửa ba chỗ đang thấm.'},
    {'path': '/tro-choi/op-lat/', 'img': 'og-game.png', 'ten': 'Ốp lát đúng kỹ thuật',
     'mo_ta': '2 màn chia gạch, ốp lát phòng vệ sinh và phòng khách, gõ tìm viên bộp trước khi bàn giao.'},
]


def game_cards():
    return '<div class="cards">' + ''.join(
        f'<a class="card game" href="{g["path"]}"><img src="{g["path"]}{g["img"]}" alt="Hình trong game {e(g["ten"])}" width="1200" height="630" loading="lazy">'
        f'<b>{e(g["ten"])}</b><span class="sub">{e(g["mo_ta"])}</span></a>' for g in GAMES) + '</div>'


def build_games():
    page('/tro-choi/tat-ca/', 'Trò chơi cho kỹ sư xây dựng',
         'Tám game miễn phí cho kỹ sư xây dựng: một đời kỹ sư, an toàn, phong thủy, cốt thép, cốp pha, xây trát, chống thấm và ốp lát. Chơi ngay trên điện thoại.',
         f'''<section class="wrap"><h1>Trò chơi</h1>
<p class="lead">Học nghề bằng cách chơi. Miễn phí, chơi ngay trên điện thoại, không cần đăng ký.</p>
{game_cards()}{gift_box("tro-choi")}</section>''', og_img='/tro-choi/og-game.png')


def build_tools(P):
    cards = ''.join(f'<a class="card tool" href="/cong-cu/{s}/"><b>{e(t)}</b><span class="sub">{e(d)}</span></a>' for s, t, d, _ in TOOLS)
    page('/cong-cu/', 'Công cụ tính miễn phí cho kỹ sư xây dựng',
         'Năm công cụ tính nhanh dùng ở công trường: trọng lượng thép, khối lượng bê tông, gạch xây, gạch lát và sơn, ngày hoàn thành.',
         f'''<section class="wrap"><h1>Công cụ tính miễn phí</h1>
<p class="lead">Tính nhanh ngay trên điện thoại khi đang ở công trường. Không cần đăng ký, số liệu không gửi đi đâu.</p>
<div class="cards">{cards}</div>{gift_box("cong-cu")}</section>''')
    tpl_dir = os.path.join(ROOT, 'tools')
    for s, t, d, g in TOOLS:
        form = open(os.path.join(tpl_dir, s + '.html'), encoding='utf-8').read()
        body = f'''<section class="wrap narrow tool-page">
<p class="crumb"><a href="/cong-cu/">Công cụ tính</a></p>
<h1>{e(t)}</h1><p class="lead">{e(d)}</p>
{form}
{gift_box(s)}
<h2>Muốn hiểu sâu hơn?</h2><div class="cards two">{goi_card(P[g])}{goi_card(P["G2"] if g != "G2" else P["G13"])}</div>
<h2>Công cụ khác</h2><ul class="more">{"".join(f'<li><a href="/cong-cu/{s2}/">{e(t2)}</a></li>' for s2, t2, _, _ in TOOLS if s2 != s)}</ul>
</section>'''
        page(f'/cong-cu/{s}/', t, d, body, extra_head='<script src="/static/tools.js?v=1" defer></script>')


def anh_chang(x):
    a = ANH['chang'][str(x['so'])]
    return f'<img src="/static/anh/{a}.jpg" alt="{e(ANH["anh"][a]["alt"])}" width="{ANH["anh"][a]["kt"][0]}" height="{ANH["anh"][a]["kt"][1]}"{"" if x["so"] == 1 else " loading=lazy"}>'


def build_static_pages(P, arts, nghe):
    lessons = [a for a in arts if a['kind'] == 'lesson']
    tct = [a for a in arts if a['kind'] == 'tct']
    latest = sorted(lessons, key=lambda a: a['date'], reverse=True)[:6]
    bac = ''.join(f'''<a href="#chang-{x["so"]}" data-c="{x["so"]}"><i>{x["so"]}</i><b>{e(x["ten"])}</b><span class="nam">{x["nam"]}</span><span class="cau">{e(x["cau"])}</span></a>''' for x in CHANG + [CHANG_SAU])
    ct = ''.join(f'''<section class="chang" id="chang-{x["so"]}" tabindex="-1" aria-label="{e(ten_chang(x))}">
<div class="chang-dau"><div><h2>{e(ten_chang(x))}</h2><p>{e(x["cau"])}. Đích: {e(x["dich"][0].lower() + x["dich"][1:])}.</p></div>{anh_chang(x)}</div>
<div class="chang-hai"><div><h3>Việc của bạn</h3><ul>{"".join(f"<li>{e(v)}</li>" for v in x["viec"])}</ul></div>
<div><h3>Làm được thế này là sang chặng sau</h3><ul class="check">{"".join(f"<li>{e(v)}</li>" for v in x["dat"])}</ul></div></div>
<h3 class="can-hoc">Gói cần học ở chặng {x["so"]}</h3>
{hai_lop(x, P, "h4")}
<p class="chang-doc"><a href="{next(m["path"] for m in nghe if m.get("chang") == str(x["so"]))}">Đọc bài: {e(next(m["short"] for m in nghe if m.get("chang") == str(x["so"])))} ›</a></p>
</section>''' for x in CHANG)
    x = CHANG_SAU
    ct += f'''<section class="chang" id="chang-{x["so"]}" tabindex="-1" aria-label="{e(ten_chang(x))}">
<div class="chang-dau"><div><h2>{e(ten_chang(x))}</h2><p>{e(x["cau"])}.</p><p>{e(x["loi"])}</p></div>{anh_chang(x)}</div>
<p><a class="btn" href="#chang-4">Xem chặng 4</a></p>
</section>'''
    clip_dau = (XEM_NHIEU + [v for v in DA_DANG if v not in XEM_NHIEU])[:6]
    tools = ''.join(f'<a class="card tool" href="/cong-cu/{s}/"><b>{e(t)}</b><span class="sub">{e(d)}</span></a>' for s, t, d, _ in TOOLS)
    body = f'''<section class="hero lo-trinh"><div class="wrap">
<h1>Nghề kỹ sư xây dựng có 5 chặng. Bạn đang ở chặng nào?</h1>
<p class="lead">Bấm vào chặng của bạn để thấy việc phải làm được và gói cần học.</p>
<nav class="bac" aria-label="Năm chặng của nghề">{bac}</nav>
</div></section>
<div class="wrap" id="cac-chang">{ct}
<p class="note">Số năm là mức thường gặp, mỗi công ty một khác. Hãy chọn theo việc bạn đang làm được. Gói <a href="{goi_path(P["G25"])}">{e(short_name(P["G25"]))}</a> dùng được ở mọi chặng. <a href="/goi/">Xem tất cả các gói ›</a></p></div>
<section class="wrap"><h2>Clip công trường</h2><div class="day-clip">{"".join(o_clip(v) for v in clip_dau)}</div>
<p><a href="/video/">Xem tất cả video ›</a></p></section>
<section class="wrap"><h2>Hiểu kỹ hơn về lộ trình nghề</h2><div class="cards nam-bai">{"".join(the_nghe(m) for m in nghe)}</div></section>
<section class="wrap"><h2>Bắt đầu miễn phí</h2><div class="cards">
<a class="card" href="/bai-viet/"><b>Bài viết và video</b><span class="sub">Các bài miễn phí trong lộ trình 60 bài</span></a>
<a class="card" href="/cong-cu/"><b>Công cụ tính</b><span class="sub">Thép, bê tông, gạch, sơn, tiến độ</span></a>
<a class="card" href="/hoi-nghe/"><b>Tư vấn nghề</b><span class="sub">Hỏi miễn phí, trả lời qua email mỗi tối</span></a>
<a class="card" href="/mau/"><b>Mẫu biểu</b><span class="sub">Biên bản nghiệm thu có ví dụ điền sẵn</span></a>
</div>{gift_box("trang-chu")}</section>
<section class="wrap"><h2>Bài mới</h2><div class="cards">{"".join(article_card(a) for a in latest)}</div>
<p><a href="/bai-viet/">Xem tất cả bài viết ›</a></p></section>
<section class="wrap"><h2>Vừa chơi vừa học nghề</h2>{game_cards()}</section>
<section class="wrap"><h2>Công cụ tính miễn phí</h2><div class="cards">{tools}</div></section>
<section class="wrap why"><h2>Vì sao học ở Site Note CC</h2><div class="cards">
<div class="card"><b>Đi từ việc thật</b><span class="sub">Mỗi bài bám việc ở công trường: biện pháp, số liệu, biểu mẫu, lỗi hay gặp.</span></div>
<div class="card"><b>Xem thử trước khi mua</b><span class="sub">Mỗi gói cho xem 5 trang đầu ebook và đủ danh sách bài.</span></div>
<div class="card"><b>Giá cho sinh viên</b><span class="sub">Gói vào nghề từ 299.000đ, xem video 12 tháng, ebook và Excel giữ mãi.</span></div>
</div></section>
<script>
(function () {{
  var box = document.getElementById('cac-chang'), ds = [].slice.call(box.querySelectorAll('.chang')), nut = [].slice.call(document.querySelectorAll('.bac a'));
  box.classList.add('mot');
  function so() {{ var m = /^#chang-([1-5])$/.exec(location.hash); return m ? m[1] : ''; }}
  function mo(n) {{
    ds.forEach(function (d) {{ d.classList.toggle('on', d.id === 'chang-' + n); }});
    nut.forEach(function (a) {{ if (a.dataset.c === n) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }});
  }}
  nut.forEach(function (a) {{ a.addEventListener('click', function (ev) {{
    ev.preventDefault(); mo(a.dataset.c); history.replaceState(null, '', a.getAttribute('href'));
    var d = document.getElementById('chang-' + a.dataset.c);
    d.focus({{ preventScroll: true }});
    if (d.getBoundingClientRect().top > innerHeight * .6) d.scrollIntoView({{ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }});
  }}); }});
  addEventListener('hashchange', function () {{ if (so()) mo(so()); }});
  mo(so() || '1');
}})();
</script>{VIDEO_JS}'''
    ld = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Site Note CC', 'url': SITE,
          'logo': SITE + '/static/logo-256.png', 'sameAs': [FB, YT, TT]}
    page('/', 'Site Note CC – Hành trang cho tân kỹ sư xây dựng',
         'Năm chặng của nghề kỹ sư xây dựng, từ tân kỹ sư, giám sát, giám sát chính, chỉ huy phó đến chỉ huy trưởng: việc phải làm được ở từng chặng và gói học phù hợp.',
         body, jsonld=ld)

    groups = ''
    for hp in sorted({a['code'][:4] for a in lessons}):
        items = [a for a in lessons if a['code'][:4] == hp]
        groups += f'<h3>{e(HP_NAMES.get(hp, hp))}</h3><div class="cards">' + ''.join(article_card(a) for a in items) + '</div>'
    page('/bai-viet/', 'Bài viết cho kỹ sư xây dựng mới ra trường',
         'Bài học miễn phí trong lộ trình “Hành trang cho tân kỹ sư” và Tin công trường: giám sát, bản vẽ, an toàn, cọc, tầng hầm, bê tông, hoàn thiện.',
         f'''<section class="wrap"><h1>Bài viết</h1>
<p class="lead">Bài về lộ trình nghề và các bài miễn phí trong lộ trình 60 bài “Hành trang cho tân kỹ sư”, bài mới lên đều theo lịch.</p>
<h2>Lộ trình nghề: năm chặng</h2><div class="cards nam-bai">{"".join(the_nghe(m) for m in nghe)}</div>
<h2>Lộ trình 60 bài: các bài miễn phí</h2>{groups}
<h2>Tin công trường</h2><div class="cards">{"".join(article_card(a) for a in tct)}</div>
<p class="note">42 bài còn lại của lộ trình dành cho Hội viên. <a href="{SHOP}?p=HV">Xem gói Hội viên</a>.</p>
{gift_box("bai-viet")}</section>''')

    page('/ve-site-note-cc/', 'Về Site Note CC',
         'Site Note CC là sổ tay công trường cho sinh viên xây dựng và kỹ sư mới ra trường, do các quản lý dự án xây dựng dân dụng và công nghiệp nhiều năm kinh nghiệm biên soạn.',
         f'''<section class="wrap narrow post">
<h1>Về Site Note CC</h1>
<p class="lead">“Site note” là cuốn sổ ghi chép ở công trường. Site Note CC gom những ghi chép đó thành bài học ngắn cho người mới vào nghề.</p>
<h2>Chúng tôi là ai</h2>
<p>Site Note CC do một nhóm quản lý dự án xây dựng dân dụng và công nghiệp biên soạn. Chúng tôi có hàng chục năm kinh nghiệm và đang làm việc tại những doanh nghiệp xây dựng thuộc nhóm đầu của Việt Nam, đi qua nhà cao tầng, tầng hầm sâu và nhà máy công nghiệp quy mô lớn.</p>
<p>Nội dung lấy từ việc thật: biện pháp thi công, hồ sơ nghiệm thu, cách tính khối lượng, cách chạy tiến độ, những lỗi hay gặp và cách tránh. Đó là những điều chúng tôi ước mình được ai đó chỉ cho từ năm đầu đi làm.</p>
<p>Chúng tôi không nêu tên dự án, công ty hay con người cụ thể. Số liệu được làm tròn hoặc đưa dạng khoảng tham khảo, để bảo vệ thông tin của các bên và để em tập trung vào cách làm.</p>
<h2>Dành cho ai</h2>
<ul class="check"><li>Sinh viên năm cuối ngành xây dựng, sắp đi thực tập hoặc đi làm</li><li>Kỹ sư mới ra trường dưới 3 năm, đang làm giám sát hiện trường</li><li>Người muốn chuyển sang QS, QA/QC, shop drawing, tiến độ</li></ul>
<h2>Học như thế nào</h2>
<ul class="check"><li><a href="/bai-viet/">Bài viết và video miễn phí</a> trong lộ trình 60 bài</li><li><a href="/cong-cu/">Công cụ tính</a> dùng ngay ở công trường</li><li><a href="/goi/">Gói học chuyên đề</a>: video, ebook PDF, biểu mẫu Excel</li></ul>
<h2>Cam kết</h2>
<ul class="check"><li>Cho xem thử ebook và danh sách bài trước khi mua</li><li>Thanh toán chuyển khoản QR, tự động xác nhận, không bao giờ hỏi mật khẩu hay mã OTP</li><li>Câu hỏi nghề của học viên được người làm nghề trả lời qua Site Note CC</li></ul>
<h2>Liên hệ</h2>
<p>Hỏi về gói, giá và cách mua ở <a href="{SHOP}?p=HOI">hộp hỏi đáp</a>.</p>
<p>Nhắn tin cho trang <a href="{FB}">Facebook Site Note CC</a> hoặc bình luận trên <a href="{YT}">kênh YouTube</a>.</p>
{gift_box("ve-chung-toi")}
</section>''')

    page('/chinh-sach/', 'Chính sách mua và xem', 'Cách thanh toán, nhận tài liệu, thời hạn xem video và các lưu ý khi mua gói học Site Note CC.',
         f'''<section class="wrap narrow post">
<h1>Chính sách mua và xem</h1>
<h2>Thanh toán</h2><p>Chọn gói trên <a href="{SHOP}">trang đăng ký</a>, điền họ tên, số điện thoại và Gmail, rồi quét mã QR để chuyển khoản. Hệ thống tự nhận tiền và xác nhận đơn trong vài phút.</p>
<h2>Nhận tài liệu</h2><p>Sau khi thanh toán, em nhận email xác nhận và quyền xem thư mục riêng trên Google Drive bằng Gmail đã đăng ký. Video có mã đơn của riêng em ở góc màn hình. Ebook PDF và biểu mẫu Excel có đóng dấu tên người mua.</p>
<h2>Thời hạn</h2><p>Video gói học xem được 12 tháng kể từ ngày mua. Ebook và biểu mẫu Excel tải về giữ mãi. Trước khi hết hạn 7 ngày, hệ thống gửi email nhắc.</p>
<h2>Đổi, trả</h2><p>Gói học là sản phẩm số giao ngay, nên không hoàn tiền và không đổi gói. Mỗi gói đều cho xem thử 5 trang đầu ebook và đủ danh sách bài để em cân nhắc trước khi mua.</p>
<h2>Bảo mật</h2><p>Site Note CC không bao giờ hỏi mật khẩu, mã OTP hay thông tin thẻ. Chỉ chuyển khoản theo mã QR hiện trên trang đăng ký.</p>
<h2>Cần hỏi thêm</h2><p>Dùng <a href="{SHOP}?p=HOI">hộp hỏi đáp</a>: câu thường gặp có trả lời ngay, câu khác được trả lời qua email trong 24 giờ.</p>
</section>''')

    # Trang đích cho link ở tiểu sử TikTok, Threads: bốn lựa chọn, không menu dài
    page('/bat-dau/', 'Bắt đầu ở Site Note CC',
         'Bốn thứ miễn phí cho sinh viên xây dựng và kỹ sư mới ra trường: mẫu biên bản nghiệm thu, suất tặng gói học, trò chơi công trường và hộp hỏi chuyện nghề.',
         f'''<section class="hero"><div class="wrap"><div>
<p class="kick">Em vừa xem clip công trường của Site Note CC?</p>
<h1>Bắt đầu từ đây</h1>
<p class="lead">Site Note CC là sổ ghi chép công trường của những người làm quản lý dự án xây dựng nhiều năm, viết lại cho sinh viên và kỹ sư mới ra trường. Bốn thứ dưới đây đều miễn phí.</p>
<div class="choices">
<a href="{SHOP}?p=qua&src=bat-dau"><b>Nhận mẫu biên bản nghiệm thu</b><span>File Word điền sẵn ví dụ, gửi qua email</span></a>
<a href="{SHOP}?p=tang&src=bat-dau"><b>Nhận một gói học tặng</b><span>30 suất cho sinh viên và kỹ sư ra trường dưới 1 năm, đổi lại một nhận xét thật sau 7 ngày</span></a>
<a href="/tro-choi/tat-ca/"><b>Chơi thử game công trường</b><span>Lắp thép, lắp cốp pha, an toàn. Chơi ngay trên điện thoại</span></a>
<a href="/hoi-nghe/"><b>Tư vấn nghề</b><span>Thực tập, xin việc, đi công trường. Người trong nghề trả lời qua email mỗi tối</span></a>
</div></div></div></section>
<section class="wrap narrow"><h2>Muốn xem thêm</h2>
<ul class="more"><li><a href="/bai-viet/">Bài viết và video miễn phí trong lộ trình 60 bài</a></li><li><a href="/cong-cu/">Công cụ tính thép, bê tông, gạch, sơn</a></li><li><a href="/goi/">Các gói học, có xem thử ebook</a></li></ul>
</section>''')

    # Hộp câu hỏi nghề miễn phí (anh duyệt 29/12/2026): dùng lại guiHoi của trang bán, cột "Mã đơn" ghi HOINGHE để phân biệt
    page('/hoi-nghe/', 'Tư vấn nghề xây dựng miễn phí',
         'Sinh viên xây dựng và kỹ sư mới ra trường gửi câu hỏi về thực tập, xin việc, đi công trường. Người trong nghề trả lời qua email mỗi tối.',
         open(os.path.join(ROOT, 'tools', 'hoi-nghe.html'), encoding='utf-8').read().replace('@@SHOP@@', MAY_CHU).replace('@@HOI@@', SHOP + '?p=HOI'))

    page('/404.html', 'Không tìm thấy trang', 'Trang không tồn tại.',
         '<section class="wrap narrow"><h1>Không tìm thấy trang</h1><p>Trang em tìm không có hoặc đã đổi địa chỉ. Quay lại <a href="/">trang chủ</a>.</p></section>')


def build_mau():
    """Trang mẫu biểu: mỗi file content/mau/<slug>.html = phần thân, đầu file là chú thích title/desc/short/updated."""
    d = os.path.join(ROOT, 'content', 'mau')
    items = []
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not fn.endswith('.html'):
            continue
        with open(os.path.join(d, fn), encoding='utf-8') as f:
            raw = f.read()
        mm = re.match(r'<!--(.*?)-->\s*', raw, re.S)
        meta = dict(l.split(':', 1) for l in mm.group(1).strip().splitlines())
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        s = fn[:-5]
        items.append((s, meta))
        body = f'''<article class="wrap narrow post">
<p class="crumb"><a href="/mau/">Mẫu biểu</a> › {e(meta["short"])}</p>
<h1>{e(meta["title"])}</h1>
{raw[mm.end():]}
{gift_box("mau-" + s, "Nhận file Word của mẫu này, đã điền sẵn ví dụ")}
</article>'''
        ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': meta['title'], 'inLanguage': 'vi',
              'dateModified': meta['updated'], 'author': {'@type': 'Organization', 'name': 'Site Note CC'},
              'publisher': {'@type': 'Organization', 'name': 'Site Note CC', 'logo': SITE + '/static/logo-256.png'},
              'mainEntityOfPage': SITE + f'/mau/{s}/'}
        page(f'/mau/{s}/', meta['title'], meta['desc'], body, jsonld=ld)
    if items:
        cards = ''.join(f'<a class="card art" href="/mau/{s}/"><b>{e(m["short"])}</b><span class="sub">{e(m["desc"])}</span></a>' for s, m in items)
        page('/mau/', 'Mẫu biểu hồ sơ công trường', 'Mẫu biên bản, nhật ký và phiếu kiểm tra cho kỹ sư hiện trường, đối chiếu theo Nghị định 207/2026/NĐ-CP, có ví dụ điền sẵn.',
             f'<section class="wrap"><h1>Mẫu biểu hồ sơ công trường</h1><p class="lead">Mỗi mẫu có phần quy định, ví dụ điền sẵn và file để tải.</p><div class="cards two">{cards}</div></section>')


def lo_trinh_dang_ky(P):
    """Dữ liệu để tools/dang-ky.html xếp các gói đang bán theo hai lớp và các chặng nghề."""
    return {
        'chang': [{'so': x['so'], 'ten': x['ten'], 'cau': x['cau'], 'nam': x['nam'], 'ma': x['nen'] + x['them'] + x['combo'],
                   'full': [{k: o[k] for k in ('c', 'ten', 'gia', 'le', 'nut', 'sub')} for o in (full_chang(x, P)['lt'], full_chang(x, P)['ct'])]} for x in CHANG],
        'sau': {k: CHANG_SAU[k] for k in ('so', 'ten', 'cau', 'nam')},
        'moi': LT['moi_chang'],
        'le': ['SOTAY', 'STHV', 'STXV'],
        'sap': [{'c': c, 't': short_name(p), 'mo': int(p['mo_dt'].timestamp() * 1000), 'n': f'{p["mo_dt"]:%d/%m}'}
                for c, p in P.items() if p['mo_dt'] and re.match(r'^(G\d+|XV|C\d+|CXV)$', c)],
        'tay': [{'c': g['ma'], 't': g['ten'], 'v': g['video'], 'g': g['gia_mo'], 'cu': g['gia'], 'mo': int(ngay_mo_c(g['ma']).timestamp() * 1000), 'n': f'{ngay_mo_c(g["ma"]):%d/%m}'}
                for g in SAP_MO['goi']] if SAP_MO['bat'] else [],
    }


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, 'static'), os.path.join(OUT, 'static'))
    with open(os.path.join(ROOT, 'tools', 'dang-ky.html'), encoding='utf-8') as f:
        dk = f.read().replace('@@SHOP@@', MAY_CHU)
    P = load_products()
    dk = dk.replace('@@LOTRINH@@', json.dumps(lo_trinh_dang_ky(P), ensure_ascii=False).replace('</', '<\\/'))
    os.makedirs(os.path.join(OUT, 'dang-ky'))
    with open(os.path.join(OUT, 'dang-ky', 'index.html'), 'w', encoding='utf-8') as f:
        f.write(dk)
    # Mỗi game là một thư mục tự chứa, tự nạp dem.js nên không qua khuôn page(); chỉ bỏ thẻ claude:search
    shutil.copytree(os.path.join(ROOT, 'tools', 'tro-choi'), os.path.join(OUT, 'tro-choi'))
    for g in GAMES:
        fp = os.path.join(OUT, g['path'].strip('/'), 'index.html')
        with open(fp, encoding='utf-8') as f:
            game = re.sub(r'<meta name="claude:search"[^>]*>\n', '', f.read())
        with open(fp, 'w', encoding='utf-8') as f:
            f.write(game)
        SITEMAP.append(SITE + g['path'])
    rootdir = os.path.join(ROOT, 'root')  # file xác minh Google Search Console, chép thẳng vào gốc trang
    for fn in os.listdir(rootdir):
        shutil.copy(os.path.join(rootdir, fn), OUT)
    arts = build_articles()
    for a in arts:
        article_page(a, P, arts)
    build_cam_tay(P)
    build_goi(P)
    build_tools(P)
    build_games()
    build_mau()
    build_video(arts)
    build_static_pages(P, arts, build_nghe(P))
    with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + ''.join(f'<url><loc>{u}</loc></url>\n' for u in SITEMAP) + '</urlset>\n')
    with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
        f.write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    with open(os.path.join(OUT, 'CNAME'), 'w') as f:
        f.write('sitenotecc.com\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    print(f'{len(SITEMAP)} trang, {len(arts)} bài, dựng lúc {NOW:%d/%m/%Y %H:%M}')


if __name__ == '__main__':
    main()
