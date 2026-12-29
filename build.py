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
NAV = [('/', 'Trang chủ'), ('/bai-viet/', 'Bài viết'), ('/cong-cu/', 'Công cụ tính'),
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
<link rel="stylesheet" href="/static/style.css?v=7">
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
    P = json.load(open(os.path.join(ROOT, 'content', 'products.json'), encoding='utf-8'))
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


GROUPS = [
    ('Gói nền cho kỹ sư hiện trường', ['G1', 'G2', 'G3', 'G4', 'G5', 'G6']),
    ('Combo Tân kỹ sư: cho người mới ra trường', ['G17', 'G18', 'G19']),
    ('Gói nghề và chuyên sâu', ['G7', 'G8', 'G9', 'G10', 'G11', 'G12', 'G13', 'G14', 'G15', 'G16']),
    ('Gói chuyên đề nâng cao', ['G20', 'G21', 'G22', 'G23', 'G24', 'G25']),
    ('Kết cấu, thiết bị và công trình đặc biệt', ['G26', 'G27', 'G28', 'G29', 'G35', 'G37', 'G38', 'G39']),
    ('Chi phí, quản lý và hồ sơ', ['G30', 'G31', 'G32', 'G33', 'G34', 'G36', 'G40', 'G41', 'G42']),
    ('Đi làm', ['XV']),
]

# Hai nhóm gói (anh chốt 26/12/2026): gói mã G… và XV là "Lý thuyết", gói mã C… là "Cầm tay chỉ việc".
# Công tắc: content/nhom-goi.json, "bat": true. Khi tắt, hoặc chưa có gói C nào, trang không đổi gì.
# "cam_tay": danh sách [tiêu đề nhóm con, [mã gói]], mã phải có trong products.json và ảnh xem thử static/xem-thu/<mã>-0N.jpg.
NHOM = json.load(open(os.path.join(ROOT, 'content', 'nhom-goi.json'), encoding='utf-8'))
NHOM_C = [(t, codes) for t, codes in NHOM['cam_tay'] if codes] if NHOM['bat'] else []


# Giới thiệu trước nhóm Cầm tay chỉ việc khi chưa bán (content/cam-tay-sap-mo.json).
# Tự ẩn khi nhóm C bật bán thật (NHOM_C). "clip": [[tiêu đề, tên tệp trong static/clip, không đuôi]], chỉ thêm clip anh đã duyệt.
SAP_MO = json.load(open(os.path.join(ROOT, 'content', 'cam-tay-sap-mo.json'), encoding='utf-8'))
CAM_TAY_URL = '/goi/cam-tay-chi-viec/'


def sap_mo_bat():
    return SAP_MO['bat'] and not NHOM_C


def short_name(p):
    return re.sub(r'^Gói C?\d+ – ', '', p['name'])


def goi_path(p):
    return f'/goi/{p["code"].lower()}-{slug(short_name(p))}/'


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
{intro}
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
    page(a['path'], a['title'], desc[:160], body, jsonld=ld)


def article_card(a):
    when = dmy(a['date']) if a['date'] else 'Tin công trường'
    return (f'<a class="card art" href="{a["path"]}"><span class="kick">{e(a["hp"])}</span>'
            f'<b>{e(a["title"])}</b>{"" if a["sub"].lower() in a["title"].lower() else "<span class=sub>" + e(a["sub"]) + "</span>"}<span class="when">{when}</span></a>')


def goi_card(p):
    n = len(p.get('lessons') or [])
    return (f'<a class="card goi" href="{goi_path(p)}"><img src="/static/xem-thu/{p["code"]}-01.jpg" alt="" loading="lazy">'
            f'<div><span class="kick">{"Gói Xin việc" if p["code"] == "XV" else "Cầm tay chỉ việc" if p["code"].startswith("C") else "Gói " + p["code"][1:]}'
            f'{" · " + str(n) + " bài" if n else ""}</span><b>{e(short_name(p))}</b>{status_html(p)}</div></a>')


def sap_mo_tag(co_ngay=True):
    mo = datetime.fromisoformat(SAP_MO['mo'])
    return f'<span class="tag soon">Sắp mở{" " + dmy(mo) if co_ngay and NOW < mo else " bán"}</span>'


def sap_mo_the():
    return '<div class="cards">' + ''.join(
        f'<a class="card" href="{CAM_TAY_URL}#{g["ma"].lower()}"><span class="kick">Cầm tay chỉ việc</span><b>{e(g["ten"])}</b>'
        f'<span class="sub">{g["video"]} video thực hành, khoảng {g["phut"]} phút, kèm trọn gói Lý thuyết cùng chủ đề</span>'
        f'<span><span class="price">{vnd(g["gia_mo"])}</span> <span class="was">{vnd(g["gia"])}</span></span>{sap_mo_tag()}</a>'
        for g in SAP_MO['goi']) + '</div>'


def build_cam_tay(P):
    if not sap_mo_bat():
        return
    mo = datetime.fromisoformat(SAP_MO['mo'])
    cuoi = mo + timedelta(days=13)
    khoi = ''
    for g in SAP_MO['goi']:
        lt = P[g['ly_thuyet']]
        khoi += f'''<section class="blk" id="{g["ma"].lower()}"><h2>{e(g["ten"])}</h2>
<div class="buy"><span class="price">{vnd(g["gia_mo"])}</span> <span class="was">{vnd(g["gia"])}</span> {sap_mo_tag()}
<small>Giá mở bán {vnd(g["gia_mo"])} trong 14 ngày đầu (từ {dmy(mo)} đến {dmy(cuoi)}), sau đó {vnd(g["gia"])}.</small></div>
<p><b>Học xong, bạn tự làm được:</b></p><ul class="check">{"".join(f"<li>{e(x)}</li>" for x in g["lam_duoc"])}</ul>
<p><b>Trong gói:</b> {g["video"]} video thực hành, khoảng {g["phut"]} phút. {e(g["kem"])}</p>
<p>Kèm trọn <a href="{goi_path(lt)}">{e(lt["name"])}</a> của nhóm Lý thuyết ({len(lt["lessons"])} video, ebook và Excel).</p>
{f'<p class="note">{e(g["luu_y"])}</p>' if g.get("luu_y") else ""}</section>'''
    clip = ''
    if SAP_MO['clip']:
        clip = '<h2>Xem thử cách dạy</h2><p>Bốn đoạn ngắn, mỗi đoạn làm một việc cụ thể trên Excel hoặc Microsoft Project.</p><div class="clips">' + ''.join(
            f'<div><video controls playsinline preload="none" poster="/static/clip/{e(v)}.jpg" src="/static/clip/{e(v)}.mp4" aria-label="{e(t)}"></video><p class="cap">{e(t)}</p></div>'
            for t, v in SAP_MO['clip']) + '</div>'
    ngay = f'07:00 ngày {dmy(mo)}' if NOW < mo else 'thời gian tới'
    page(CAM_TAY_URL, 'Cầm tay chỉ việc: học theo từng bước trên một công việc cụ thể',
         'Ba gói Cầm tay chỉ việc cho sinh viên và tân kỹ sư xây dựng: khối lượng và thanh toán, tiến độ trên MS Project, ngân sách và chi phí.',
         f'''<section class="wrap narrow post">
<p class="crumb"><a href="/goi/">Các gói học</a> › Cầm tay chỉ việc</p>
<h1>Cầm tay chỉ việc</h1>
<p class="lead">{e(NHOM["mo_ta_cam_tay"])} Bạn mở máy và làm theo từng bước trong video.</p>
<p>Ba gói đầu tiên mở bán {ngay}. Hiện chưa nhận đăng ký.</p>
{clip}{khoi}
<p class="note">Hình trong video là màn hình dựng lại, giọng đọc do máy tạo (AI). Số liệu là ví dụ để học.</p>
<p>Muốn học ngay phần nguyên tắc và cách tính? <a href="/goi/">Xem các gói Lý thuyết</a>.</p>
<p class="note">Có câu hỏi về ba gói này? <a href="{SHOP}?p=HOI">Hỏi tại đây</a></p>
{gift_box("cam-tay-chi-viec")}</section>''')


def build_goi(P):
    def khoi(groups, h):
        return ''.join(f'<{h}>{e(title)}</{h}><div class="cards">' + ''.join(goi_card(P[c]) for c in codes) + '</div>'
                       for title, codes in groups)
    ly_thuyet = f'<h2 id="ly-thuyet">{e(NHOM["ten_ly_thuyet"])}</h2><p>{e(NHOM["mo_ta_ly_thuyet"])}</p>' + khoi(GROUPS, 'h3')
    if sap_mo_bat():
        sections = (f'<h2 id="cam-tay">{e(NHOM["ten_cam_tay"])}</h2><p>{e(NHOM["mo_ta_cam_tay"])} '
                    f'<a href="{CAM_TAY_URL}">Xem video thử và nội dung ba gói đầu tiên ›</a></p>' + sap_mo_the() + ly_thuyet)
    else:
        sections = khoi(GROUPS, 'h2') if not NHOM_C else (
            f'<h2 id="cam-tay">{e(NHOM["ten_cam_tay"])}</h2><p>{e(NHOM["mo_ta_cam_tay"])}</p>' + khoi(NHOM_C, 'h3') + ly_thuyet)
    combos = [P[c] for c in ['FULL', 'COMBO3', 'COMBO10', 'COMBO17', 'FULL16', 'HV', 'SOTAY', 'STHV', 'STXV'] if c in P]
    rows = ''.join(f'<tr><td>{e(p["name"])}</td><td>{price_html(p)}</td><td>{status_html(p)}</td></tr>' for p in combos)
    body = f'''<section class="wrap">
<h1>Các gói học</h1>
<p class="lead">Mỗi gói là một chủ đề đi sâu: video bài giảng, ebook PDF có sơ đồ và ví dụ, biểu mẫu Excel dùng được ngay. Bấm vào từng gói để xem thử 5 trang đầu ebook và danh sách bài.</p>
{sections}
<h2>Combo, Thẻ năm và Hội viên</h2>
<table class="price-table"><thead><tr><th>Sản phẩm</th><th>Giá</th><th>Tình trạng</th></tr></thead><tbody>{rows}</tbody></table>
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
            body = f'''<section class="wrap">
<p class="crumb"><a href="/goi/">Các gói học</a> › {e(title)}</p>
<div class="goi-head">
<div><h1>{e(p["name"])}</h1>
<p class="lead">{n} bài: mỗi bài có video giảng giải, ebook PDF và biểu mẫu Excel kèm theo.</p>
<div class="buy">{price_html(p)} {status_html(p)}</div>
<p><a class="btn" href="{SHOP}?p={c}">Đăng ký gói này</a></p>
<p class="note">Còn phân vân? <a href="{SHOP}?p=HOI">Hỏi trước khi mua</a></p>
<ul class="check small"><li>Xem video 12 tháng kể từ ngày mua</li><li>Ebook và Excel tải về giữ mãi</li><li>Tự động gửi qua Gmail sau khi chuyển khoản</li></ul></div>
<img class="cover" src="/static/xem-thu/{c}-01.jpg" alt="Bìa ebook {e(short_name(p))}">
</div>
<h2>Danh sách bài</h2>
<ol class="lessons">{lessons}</ol>
<h2>Xem thử 5 trang đầu ebook</h2>
<p class="note">Bấm vào ảnh để xem cỡ lớn.</p>
<div class="pages">{imgs}</div>
{gift_box("goi-" + c.lower(), "Chưa sẵn sàng mua? Nhận mẫu Biên bản nghiệm thu công việc miễn phí")}
</section>'''
            ld = {'@context': 'https://schema.org', '@type': 'Course', 'name': p['name'], 'inLanguage': 'vi',
                  'description': f'{n} bài video, ebook PDF và biểu mẫu Excel cho kỹ sư xây dựng.',
                  'provider': {'@type': 'Organization', 'name': 'Site Note CC', 'sameAs': SITE}}
            page(goi_path(p), p['name'], f'{short_name(p)}: {n} bài video, ebook PDF và biểu mẫu Excel cho kỹ sư xây dựng. Xem thử ebook và danh sách bài.', body, jsonld=ld, og_img=f'/static/xem-thu/{c}-01.jpg')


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
]


def game_cards():
    return '<div class="cards">' + ''.join(
        f'<a class="card game" href="{g["path"]}"><img src="{g["path"]}{g["img"]}" alt="Hình trong game {e(g["ten"])}" width="1200" height="630" loading="lazy">'
        f'<b>{e(g["ten"])}</b><span class="sub">{e(g["mo_ta"])}</span></a>' for g in GAMES) + '</div>'


def build_games():
    page('/tro-choi/tat-ca/', 'Trò chơi cho kỹ sư xây dựng',
         'Năm game miễn phí cho kỹ sư xây dựng: một đời kỹ sư, an toàn công trường, phong thủy nhà ở, lắp cốt thép và cốp pha. Chơi ngay trên điện thoại.',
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


def build_static_pages(P, arts):
    lessons = [a for a in arts if a['kind'] == 'lesson']
    tct = [a for a in arts if a['kind'] == 'tct']
    latest = sorted(lessons, key=lambda a: a['date'], reverse=True)[:6]
    feat = ''.join(goi_card(P[c]) for c in ['G1', 'G17', 'G18', 'G3', 'G8', 'G25'])
    tools = ''.join(f'<a class="card tool" href="/cong-cu/{s}/"><b>{e(t)}</b><span class="sub">{e(d)}</span></a>' for s, t, d, _ in TOOLS)
    body = f'''<section class="hero"><div class="wrap">
<div><p class="kick">Hành trang cho tân kỹ sư xây dựng</p>
<h1>Ra công trường không bỡ ngỡ</h1>
<p class="lead">Ghi chép thực tế từ các quản lý dự án xây dựng nhiều năm kinh nghiệm: hồ sơ nghiệm thu, khối lượng, tiến độ, an toàn, biện pháp thi công. Học bằng video ngắn, ebook có sơ đồ và biểu mẫu Excel dùng được ngay.</p>
<div class="choices">
<a href="/bai-viet/"><b>Học miễn phí</b><span>Bài viết và video trong lộ trình 60 bài</span></a>
<a href="/cong-cu/"><b>Công cụ tính</b><span>Thép, bê tông, gạch, sơn, tiến độ</span></a>
<a href="/goi/"><b>Các gói học</b><span>Xem thử ebook trước khi mua</span></a>
<a href="/hoi-nghe/"><b>Tư vấn nghề</b><span>Hỏi miễn phí, trả lời qua email mỗi tối</span></a>
</div></div>
<img src="/static/logo-256.png" alt="Site Note CC" width="200" height="200" class="hero-logo">
</div></section>
<section class="wrap"><h2>Bài mới</h2><div class="cards">{"".join(article_card(a) for a in latest)}</div>
<p><a href="/bai-viet/">Xem tất cả bài viết ›</a></p></section>
<section class="wrap"><h2>Vừa chơi vừa học nghề</h2>{game_cards()}</section>
<section class="wrap"><h2>Công cụ tính miễn phí</h2><div class="cards">{tools}</div></section>
{f'<section class="wrap"><h2>Cầm tay chỉ việc</h2><p>{e(NHOM["mo_ta_cam_tay"])}</p>{sap_mo_the()}<p><a href="{CAM_TAY_URL}">Xem video thử và nội dung ba gói ›</a></p></section>' if sap_mo_bat() else ""}
<section class="wrap"><h2>Gói học nổi bật</h2><div class="cards">{feat}</div><p><a href="/goi/">Xem cả 43 gói ›</a></p></section>
<section class="wrap">{gift_box("trang-chu")}</section>
<section class="wrap why"><h2>Vì sao học ở Site Note CC</h2><div class="cards">
<div class="card"><b>Đi từ việc thật</b><span class="sub">Mỗi bài bám việc ở công trường: biện pháp, số liệu, biểu mẫu, lỗi hay gặp.</span></div>
<div class="card"><b>Xem thử trước khi mua</b><span class="sub">Mỗi gói cho xem 5 trang đầu ebook và đủ danh sách bài.</span></div>
<div class="card"><b>Giá cho sinh viên</b><span class="sub">Gói vào nghề từ 299.000đ, xem video 12 tháng, ebook và Excel giữ mãi.</span></div>
</div></section>'''
    ld = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Site Note CC', 'url': SITE,
          'logo': SITE + '/static/logo-256.png', 'sameAs': [FB, YT, TT]}
    page('/', 'Site Note CC – Hành trang cho tân kỹ sư xây dựng',
         'Bài học thực tế cho sinh viên xây dựng và kỹ sư mới ra trường: hồ sơ nghiệm thu, khối lượng, tiến độ, an toàn, biện pháp thi công, công cụ tính miễn phí.',
         body, jsonld=ld)

    groups = ''
    for hp in sorted({a['code'][:4] for a in lessons}):
        items = [a for a in lessons if a['code'][:4] == hp]
        groups += f'<h3>{e(HP_NAMES.get(hp, hp))}</h3><div class="cards">' + ''.join(article_card(a) for a in items) + '</div>'
    page('/bai-viet/', 'Bài viết cho kỹ sư xây dựng mới ra trường',
         'Bài học miễn phí trong lộ trình “Hành trang cho tân kỹ sư” và Tin công trường: giám sát, bản vẽ, an toàn, cọc, tầng hầm, bê tông, hoàn thiện.',
         f'''<section class="wrap"><h1>Bài viết</h1>
<p class="lead">Bài miễn phí trong lộ trình 60 bài “Hành trang cho tân kỹ sư”, mỗi bài kèm video. Bài mới lên đều theo lịch.</p>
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


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, 'static'), os.path.join(OUT, 'static'))
    with open(os.path.join(ROOT, 'tools', 'dang-ky.html'), encoding='utf-8') as f:
        dk = f.read().replace('@@SHOP@@', MAY_CHU)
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
    P = load_products()
    arts = build_articles()
    for a in arts:
        article_page(a, P, arts)
    build_cam_tay(P)
    build_goi(P)
    build_tools(P)
    build_games()
    build_mau()
    build_static_pages(P, arts)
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
