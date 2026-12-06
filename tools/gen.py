import json,re,html,os,datetime
from classify import *
E=html.escape
CH='https://www.youtube.com/@SkillsSelf-growth'
FB='https://www.facebook.com/share/1DNZjZ8J2V/'
CATINFO={
'money':('المال والثروة والدخل','money'),
'success':('النجاح والتحفيز والتغيير','success'),
'stocks':('البورصة والأسهم','stocks'),
'time':('التركيز والوقت والعادات','time'),
'sales':('التسويق والمبيعات والتواصل','sales'),
'psych':('فهم النفس والتفكير','psych'),
'mgmt':('الإدارة والقيادة والوظيفة','mgmt'),
'realestate':('العقارات','realestate'),
}
COL={'money':'#f5b014','success':'#f97316','stocks':'#16a34a','time':'#0ea5e9','sales':'#ec4899','psych':'#8b5cf6','mgmt':'#0891b2','realestate':'#ca8a04'}
ORDER=['money','success','stocks','time','sales','psych','mgmt','realestate']
FIT={'المال والثروة والدخل': 4.73, 'النجاح والتحفيز والتغيير': 4.26, 'البورصة والأسهم': 5.9, 'التركيز والوقت والعادات': 4.16, 'التسويق والمبيعات والتواصل': 3.51, 'فهم النفس والتفكير': 4.88, 'الإدارة والقيادة والوظيفة': 3.99, 'العقارات': 8.24}
CBAND_CSS='.cimg{container-type:inline-size}.cband{position:absolute;top:78.3%;bottom:2.8%;left:27.5%;right:21.5%;display:flex;align-items:center;justify-content:center;background:linear-gradient(#12336f,#08204f);color:#fff;font-weight:800;font-size:15px;font-size:6cqw;line-height:1;border-radius:6px;white-space:nowrap;overflow:hidden}'
DESC={d['id']:d['desc'] for d in json.load(open('descriptions.json'))}
items=[]; seen=set()
for f,k in (('videos.json','V'),('shorts.json','S')):
    for e in json.load(open(f))['entries']:
        t=clean(e['title'])
        if e['id'] in seen: continue
        seen.add(e['id'])
        if untitled(t): continue
        items.append(dict(id=e['id'],t=t,k=k,c=cat_of(t),d=e.get('duration')))
UNT=sum(1 for f in ('shorts.json',) for e in json.load(open(f))['entries'] if untitled(clean(e['title'])))
NV=len(json.load(open('videos.json'))['entries']); NS=len(json.load(open('shorts.json'))['entries'])
byid={i['id']:i for i in items}
cnt={c:{'V':0,'S':0} for c in ORDER}
for i in items: cnt[i['c']][i['k']]+=1
# latest per type, newest first
latestV=[i for i in items if i['k']=='V'][:4]
latestS=[i for i in items if i['k']=='S'][:4]
allS=[i for i in items if i['k']=='S']
NEWCSS='<style>.newsub{font-size:19px;font-weight:800;color:#0d2257;margin:22px 0 12px}.newsubrow{display:flex;align-items:center;justify-content:space-between;margin-top:22px}.newsubrow .newsub{margin:0}</style>'
def url(i): return f"https://www.youtube.com/watch?v={i['id']}" if i['k']=='V' else f"https://www.youtube.com/shorts/{i['id']}"
def thumb(i): return f"https://i.ytimg.com/vi/{i['id']}/mqdefault.jpg" if i['k']=='V' else f"https://i.ytimg.com/vi/{i['id']}/hqdefault.jpg"
def dur(d):
    if not d: return ''
    d=int(d); h,r=divmod(d,3600); m,s=divmod(r,60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
YT_ICON='<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2C2 8.8 2 12 2 12s0 3.2.4 4.8a2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8c.4-1.6.4-4.8.4-4.8s0-3.2-.4-4.8zM10 15V9l5.2 3z"/></svg>'
FB_ICON='<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M13.5 21v-8h2.7l.4-3.2h-3.1V7.8c0-.9.3-1.5 1.600-1.500h1.700V3.400c-.3 0-1.300-.1-2.400-.1-2.400 0-4 1.400-4 4.100v2.400H7.700V13h2.700v8z"/></svg>'
SITE='https://ausammohamed.github.io/skills-site/'
SHARE_ICON='<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M18 16.08c-.76 0-1.44.3-1.96.77L8.91 12.7c.05-.23.09-.46.09-.7s-.04-.47-.09-.7l7.05-4.11c.54.5 1.25.81 2.04.81 1.66 0 3-1.34 3-3s-1.34-3-3-3-3 1.34-3 3c0 .24.04.47.09.7L8.04 9.81C7.5 9.31 6.79 9 6 9c-1.66 0-3 1.34-3 3s1.34 3 3 3c.79 0 1.5-.31 2.04-.81l7.12 4.16c-.05.21-.08.43-.08.65 0 1.61 1.31 2.92 2.92 2.92s2.92-1.31 2.92-2.92-1.31-2.92-2.92-2.92z"/></svg>'
def shbtn(u,t,img=None,label='مشاركة',cls='',aria=None,site=None):
    c='shbtn'+((' '+cls) if cls else '')
    aria=aria or label or 'مشاركة'
    return (f'<button type="button" class="{c}" data-share data-url="{E(u)}" data-title="{E(t)}"'
      +(f' data-img="{E(img)}"' if img else '')
      +(f' data-site="{E(site)}"' if site else '')
      +f' aria-label="{E(aria)}">{SHARE_ICON}'
      +(f'<span>{E(label)}</span>' if label else '')+'</button>')
SITE_SHARE=shbtn(SITE,'مهارات النجاح | Self Growth',SITE+'assets/logo.png',None,'icon','مشاركة الموقع')
NAV=[('index.html','الرئيسية'),('categories.html','الأقسام'),('start.html','ابدأ من هنا'),('videos.html','الفيديوهات'),('shorts.html','الشورتس'),('skills.html','المهارات'),('self-growth.html','التطوير الذاتي'),('life-success.html','النجاح في الحياة'),('about.html','من نحن')]
def head(title,desc,active,path='',base=False,img=None,imgw=1200,imgh=630,ogtype='website'):
    BASE='<base href="../">' if base else ''
    CANON=SITE+path if path else SITE
    IMG=img or (SITE+'assets/og.jpg')
    nav=''.join(f'<a href="{h}"{" class=on aria-current=page" if h==active else ""}>{t}</a>' for h,t in NAV)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
{BASE}
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{CANON}">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="Self Growth">
<meta property="og:locale" content="ar_AR">
<meta property="og:url" content="{CANON}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{IMG}">
<meta property="og:image:width" content="{imgw}">
<meta property="og:image:height" content="{imgh}">
<meta property="og:image:alt" content="Self Growth - مهارات النجاح">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{IMG}">
<link rel="icon" href="assets/favicon.png">
<link rel="stylesheet" href="assets/style.css">
<style>{CBAND_CSS}</style>
<script>document.documentElement.className+=' js'</script>
</head>
<body>
<header class="top"><div class="wrap bar">
<a class="brand" href="index.html" aria-label="الرئيسية"><img src="assets/logo.png" alt="Self Growth" width="52" height="52"><span class="bname">مهارات النجاح</span></a>
<button class="burger" aria-label="القائمة" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
<nav id="nav" class="nav">{nav}</nav>
<div class="soc"><a href="{FB}" target="_blank" rel="noopener noreferrer" class="fb" aria-label="فيسبوك">{FB_ICON}</a><a href="{CH}" target="_blank" rel="noopener noreferrer" class="yt" aria-label="يوتيوب">{YT_ICON}</a>{SITE_SHARE}</div>
</div></header>
'''
def foot():
    return f'''<footer class="foot"><div class="wrap fbar">
<div class="fbrand"><img src="assets/logo.png" alt="" width="46" height="46"><strong>النجاح ... طريقك للنجاح</strong></div>
<nav class="flinks"><a href="index.html">الرئيسية</a><a href="about.html">من نحن</a><a href="faq.html">الأسئلة الشائعة</a><a href="privacy.html">سياسة الخصوصية</a></nav>
</div><p class="copy">© {datetime.date.today().year} Self Growth · مهارات النجاح</p></footer>
<script src="assets/app.js" defer></script>
<script data-goatcounter="https://skillsself.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body></html>'''
def vcard(i,badge=False,extra=False):
    inner=vcard0(i,badge)
    sh=shbtn(url(i),i['t'],thumb(i),'مشاركة',aria='مشاركة الفيديو',site=SITE)
    if i['k']=='V' and not badge and i['id'] in DESC:
        foot=f'<div class="vfoot"><a class="dlink" href="v/{i["id"]}.html">الوصف والتفاصيل</a>{sh}</div>'
        return f'<div class="vw{" extra" if extra else ""}">'+inner+foot+'</div>'
    foot=f'<div class="vfoot">{sh}</div>'
    return f'<div class="vc{" extra" if extra else ""}">'+inner+foot+'</div>'
def vcard0(i,badge=False):
    cls='vcard short' if i['k']=='S' else 'vcard'
    d=dur(i['d']) if i['k']=='V' else ''
    return (f'<a class="{cls}" href="{url(i)}" target="_blank" rel="noopener noreferrer">'
      f'<span class="th"><img src="{thumb(i)}" alt="" loading="lazy" width="{320 if i["k"]=="V" else 270}" height="{180 if i["k"]=="V" else 480}">'
      +('<span class="new">جديد</span>' if badge else '')
      +(f'<span class="dur">{d}</span>' if d else '')
      +('<span class="tag">Shorts</span>' if i['k']=='S' else '')
      +'<span class="play" aria-hidden="true"></span>'
      +('<span class="wy">▶ شاهد على يوتيوب</span>' if badge else '')
      +f'</span><span class="tt">{E(i["t"])}</span></a>')
def catcard(c):
    n,s=CATINFO[c]; v,sh=cnt[c]['V'],cnt[c]['S']
    return (f'<a class="ccard" href="cat-{c}.html" style="--c:{COL[c]}"><span class="cimg"><img src="assets/cat-{c}.jpg" alt="" loading="lazy" width="433" height="272"><span class="cnt">{v+sh} مقطع</span><span class="cband" style="font-size:{FIT.get(n,5.0):.2f}cqw">{n}</span><img class="clogo" src="assets/logo.png" alt="" width="34" height="34"></span>'
      f'<span class="cbody"><span class="cinfo"><strong>{n}</strong><small>{v} فيديو · {sh} شورت</small></span><span class="go">←</span></span></a>')
def w(name,s): open(name,'w',encoding='utf8').write(s)
TV,TS=NV,NS
feat=[('<svg viewBox="0 0 48 48" width="44" height="44" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><circle cx="22" cy="26" r="16" stroke="#e11d48"/><circle cx="22" cy="26" r="9" stroke="#f97316"/><circle cx="22" cy="26" r="3" fill="#e11d48" stroke="none"/><path d="M22 26 40 8M34 8h6v6" stroke="#0d2257"/></svg>','تحقيق التوازن<br>بين العمل والحياة'),('<svg viewBox="0 0 48 48" width="44" height="44" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M17 33c0-3-5-6-5-12a12 12 0 0 1 24 0c0 6-5 9-5 12z" fill="#fde047" stroke="#f59e0b"/><path d="M18 39h12M20 44h8" stroke="#0d2257"/><path d="M24 3v3M7 9l2 2M41 9l-2 2" stroke="#f59e0b"/></svg>','أفكار ملهمة<br>للحياة الأفضل'),('<svg viewBox="0 0 48 48" width="44" height="44" fill="none" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="28" width="8" height="14" rx="1.500" fill="#4ade80"/><rect x="20" y="20" width="8" height="22" rx="1.500" fill="#22c55e"/><rect x="34" y="10" width="8" height="32" rx="1.500" fill="#16a34a"/><path d="M6 20 20 10l8 5 14-10" stroke="#0d2257" stroke-width="3"/></svg>','تطوير المهارات<br>وبناء القدرات'),('<svg viewBox="0 0 48 48" width="44" height="44" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M14 6h20v12a10 10 0 0 1-20 0z" fill="#fbbf24" stroke="#d97706"/><path d="M14 10H7v4a7 7 0 0 0 7 7M34 10h7v4a7 7 0 0 1-7 7" stroke="#d97706"/><path d="M24 28v7M16 42h16M18 35h12v7H18z" fill="#fbbf24" stroke="#d97706"/></svg>','خطوات بسيطة<br>لتحقيق النجاح'),('<svg viewBox="0 0 48 48" width="44" height="44" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M4 18l8-6 10 4 6-2 8 4 8 2v10l-8 2" stroke="#1d4ed8"/><path d="M4 18v12l8 2 8 8 4-2 4 4 5-3-2-4" stroke="#0d2257" fill="#bfdbfe"/><path d="M22 16l6 8a4 4 0 0 1-6 5l-6-6" stroke="#1d4ed8"/></svg>','نصائح عملية<br>لتطبيقها في حياتك')]
# ---- index
h=head('Self Growth | طور مهاراتك وحقق أهدافك','محتوى ملهم ومفيد يساعدك على تطوير الذات وتحقيق التوازن بين العمل والحياة.','index.html')
h+=f'''<main>
<section class="hero"><div class="wrap herow">
<div class="htxt"><div class="hcard"><span class="hcap"><img src="assets/logo.png" alt="Self Growth" width="96" height="96"></span>
<div class="tblock"><div class="t1">مهارات النجاح</div><i class="swoosh"></i><div class="t2">تعلم <b>•</b> تطور <b>•</b> استثمر</div><div class="t3">معرفة تصنع الفرق... ومهارات تصنع النجاح</div></div>
<p class="hsub">منصة عربية متكاملة للتعلم وتطوير الذات واكتساب المهارات وبناء مستقبل أفضل.</p>
<div class="hpills"><a class="hp g" href="self-growth.html">التطوير الذاتي</a><a class="hp b" href="skills.html">المهارات</a><a class="hp p" href="cat-money.html">المال والاستثمار</a></div></div></div>
<div class="himg"><img src="assets/hero.jpg" alt="Self Growth: نجاح وتوازن في الحياة" width="635" height="475"></div>
</div></section>
<div class="wrap"><ul class="feat">{''.join(f'<li><span class="fi">{a}</span><span>{b}</span></li>' for a,b in feat)}</ul></div>
<section class="wrap newbox">{NEWCSS}<div class="newhead"><h2>جديد</h2><a class="all" href="{CH}/videos" target="_blank" rel="noopener noreferrer">← شاهد كل الجديد</a></div>
<h3 class="newsub">أحدث الفيديوهات</h3>
<div class="newgrid">{''.join(vcard(i,True) for i in latestV)}</div>
<div class="newsubrow"><h3 class="newsub">أحدث الشورتس</h3><a class="all" href="shorts.html">كل الشورتس ←</a></div>
<div class="newgrid">{''.join(vcard(i,True) for i in latestS)}</div></section>
<section class="wrap" id="cats"><h2 class="sec"><span>اكتشف مجالات التطوير</span></h2>
<div class="pills"><span>{TV} فيديو</span><span>{TS} شورت</span><span>{TV+TS} إجمالي</span></div>
<div class="cgrid">{''.join(catcard(c) for c in ORDER)}</div>
<p class="note">أرقام كل مجال تعرض المقاطع المصنفة بعناوينها، وتوجد {UNT} شورت بدون عنوان لم يتم تصنيفها بعد.</p></section>
<section class="why"><div class="wrap whyw"><div class="whytxt"><h2>لماذا Self Growth؟</h2><ul class="checks"><li>{TV+TS} مقطع: {TV} فيديو و{TS} شورت</li><li>أسلوب مبسط وسهل الفهم</li><li>مناسب لكل من يبحث عن التطوير والنجاح</li></ul><a class="btn" href="{CH}" target="_blank" rel="noopener noreferrer">انضم إلينا الآن</a></div></div><div class="whyimg" role="img" aria-label="أنت قادر على تحقيق المزيد"></div></section>
</main>'''+foot()
w('index.html',h)
# ---- cat pages
def tabs(c):
    vs=[i for i in items if i['c']==c and i['k']=='V']; ss=[i for i in items if i['c']==c and i['k']=='S']
    def grid(lst,idn,cls):
        return f'<div class="vgrid {cls}" id="{idn}">'+''.join(vcard(i,False,n>=24) for n,i in enumerate(lst))+'</div>'+(f'<div class="more"><button class="btn ghost" data-more="{idn}">عرض المزيد</button></div>' if len(lst)>24 else '')
    return vs,ss,grid
for c in ORDER:
    n,_=CATINFO[c]; vs,ss,grid=tabs(c)
    p=head(f'{n} | Self Growth',f'مقاطع {n} من قناة Self Growth على يوتيوب.','',path=f'cat-{c}.html')
    p+=f'''<main class="wrap catpage" style="--c:{COL[c]}"><nav class="crumb"><a href="index.html">الرئيسية</a> / <span>{n}</span></nav>
<div class="chead"><img src="assets/cat-{c}.jpg" alt="" width="433" height="272"><div><h1>{n}</h1><p>{len(vs)} فيديو · {len(ss)} شورت</p></div></div>
<div class="tabs" role="tablist"><button class="tab on" data-tab="v{c}" role="tab">الفيديوهات ({len(vs)})</button><button class="tab" data-tab="s{c}" role="tab">الشورتس ({len(ss)})</button></div>
<div class="panel" id="pv{c}">{grid(vs,'v'+c,'')}</div><div class="panel" id="ps{c}" hidden>{grid(ss,'s'+c,'shorts')}</div>
</main>'''+foot()
    w(f'cat-{c}.html',p)
# ---- video detail pages
import re as _re
os.makedirs('v',exist_ok=True)
def fmt(d):
    out=[]
    for line in d.split('\n'):
        line=line.strip()
        if not line: continue
        if line.startswith('#'):
            out.append('<p class="tags">'+' '.join(f'<span>{E(t)}</span>' for t in line.split())+'</p>')
        elif line.startswith('-') or line.startswith('•'):
            out.append('<p class="bl">'+E(line.lstrip('-• ').strip())+'</p>')
        else: out.append('<p>'+E(line)+'</p>')
    return ''.join(out)
for i in items:
    if i['k']!='V' or i['id'] not in DESC: continue
    n,_=CATINFO[i['c']]
    p=head(f"{i['t']} | Self Growth",DESC[i['id']].split('\n')[0][:150],'',base=True,path=f"v/{i['id']}.html",img=f"https://i.ytimg.com/vi/{i['id']}/hqdefault.jpg",imgw=480,imgh=360,ogtype='video.other')
    p+=f'''<main class="wrap vpage" style="--c:{COL[i['c']]}"><nav class="crumb"><a href="index.html">الرئيسية</a> / <a href="cat-{i['c']}.html">{n}</a> / <span>تفاصيل الفيديو</span></nav>
<article class="vdetail"><a class="vthumb" href="{url(i)}" target="_blank" rel="noopener noreferrer"><img src="https://i.ytimg.com/vi/{i['id']}/hqdefault.jpg" alt="" width="480" height="360"><span class="play on" aria-hidden="true"></span></a>
<div class="vinfo"><h1>{E(i['t'])}</h1><div class="vdesc">{fmt(DESC[i['id']])}</div>
<div class="vbtns"><a class="btn yt" href="{url(i)}" target="_blank" rel="noopener noreferrer">▶ شاهد على يوتيوب</a>{shbtn(url(i),i['t'],thumb(i),'مشاركة',cls='lg',aria='مشاركة الفيديو',site=SITE)}</div></div></article></main>'''+foot()
    open(f"v/{i['id']}.html",'w',encoding='utf8').write(p)
# ---- hubs
def hub(fn,title,sub,cats):
    p=head(f'{title} | Self Growth',sub,fn,path=fn)
    pool=[i for i in items if i['c'] in cats and i['k']=='V'][:12]
    p+=f'''<main class="wrap"><div class="phead"><h1>{title}</h1><p>{sub}</p></div>
<div class="cgrid hubgrid">{''.join(catcard(c) for c in cats)}</div>
<h2 class="sec"><span>أحدث الفيديوهات</span></h2><div class="vgrid">{''.join(vcard(i) for i in pool)}</div></main>'''+foot()
    w(fn,p)
hub('skills.html','المهارات','مهارات عملية في الوقت والتركيز، والمبيعات والتسويق، والإدارة والوظيفة، والعقارات.',['time','sales','mgmt','realestate'])
hub('self-growth.html','التطوير الذاتي','افهم نفسك وطوّر تفكيرك وابدأ التغيير من الداخل.',['psych','success'])
hub('life-success.html','النجاح في الحياة','المال والاستثمار وبناء حياة أكثر أماناً واستقراراً.',['money','stocks'])
# ---- categories page (image cards, most videos first)
def pcard(c):
    n,s=CATINFO[c]; v=cnt[c]['V']
    return (f'<a class="pcard" href="cat-{c}.html" style="--c:{COL[c]}"><img src="assets/cat-{c}.jpg" alt="{n}" loading="lazy" width="433" height="272">'
      f'<span class="pb"><span class="pn">{v} فيديو</span><span class="go">←</span></span></a>')
_p=head('الأقسام | Self Growth','اختر القسم اللي يناسبك وابدأ التعلم','categories.html')
_p+=f'''<main class="wrap"><div class="phead"><h1>الأقسام</h1><p>اختر القسم اللي يناسبك وابدأ التعلم</p></div>
<div class="pgrid">{''.join(pcard(c) for c in sorted(ORDER,key=lambda c:-cnt[c]['V']))}</div></main>'''+foot()
w('categories.html',_p)
# ---- start here page
startpicks=[i for i in items if i['id']=='m2Me4yQt6ws'][:1]
for _c in ('money','time'):
    for _i in items:
        if _i['c']==_c and _i['k']=='V' and _i['id'] in DESC:
            startpicks.append(_i); break
sp0=head('ابدأ من هنا | Self Growth','من أول فيديو: القناة دي بتقدم إيه، ومين هي موجهة له، وأول تلات فيديوهات تبدأ بيهم.','start.html',path='start.html')
sp0+='<main class="wrap"><div class="phead"><h1>ابدأ من هنا</h1><p>لو دي أول مرة تدخل القناة، السطور دي هتختصر عليك الطريق.</p></div>'
sp0+='<div class="prose"><p>القناة دي للي عايز يطوّر نفسه ويبني حياته بخطوات عملية، مش كلام تحفيز وخلاص.</p>'
sp0+='<p>فيها 8 مجالات: المال والاستثمار، البورصة والأسهم، الوقت والتركيز، المبيعات والتواصل، فهم النفس، الإدارة والوظيفة، العقارات، والنجاح.</p>'
sp0+='<p>كل فيديو فكرة واحدة تقدر تطبقها النهاردة، والشورتس فكرة أسرع في أقل من دقيقة.</p>'
sp0+='<p>ولو أول مرة، ابدأ بالتلاتة دول بالترتيب.</p></div>'
sp0+='<h2 class="sec"><span>أول تلات فيديوهات</span></h2><div class="vgrid">'
sp0+=''.join(vcard(i) for i in startpicks)
sp0+='</div><p class="note" style="text-align:center;margin-top:26px">بعد كده، افتح <a href="categories.html">الأقسام</a> واختار اللي يهمك تبدأ بيه.</p>'
sp0+='</main>'+foot()
w('start.html',sp0)

# ---- static pages
def page(fn,title,body,active=''):
    w(fn,head(f'{title} | Self Growth',title,active,path=fn)+f'<main class="wrap prose"><h1>{title}</h1>{body}</main>'+foot())
page('about.html','من نحن',f'''<p>Self Growth قناة على يوتيوب بعنوان «مهارات النجاح»، تقدم محتوى مبسطاً في تطوير الذات، والنجاح، وإدارة الوقت والتركيز، والمبيعات والتواصل، والمال والاستثمار، والعقارات.</p>
<p>هدفنا أن نقدم أفكاراً عملية بلغة سهلة تساعدك على تحقيق التوازن بين العمل والحياة. تضم القناة حالياً {TV} فيديو و{TS} شورت.</p>
<p>هذا الموقع واجهة تنظم محتوى القناة حسب المجال. كل مقطع يفتح على يوتيوب في صفحة جديدة.</p>
<p><a class="btn" href="{CH}" target="_blank" rel="noopener noreferrer">زور القناة على يوتيوب</a></p>''','about.html')
faq=[('ما هي Self Growth؟','قناة يوتيوب تقدم محتوى في تطوير الذات والنجاح وتحقيق التوازن بين العمل والحياة.'),
('أين أشاهد المقاطع؟','اضغط على أي مقطع وسيفتح على يوتيوب في صفحة جديدة.'),
('ما الفرق بين الفيديو والشورت؟','الفيديو مقطع أطول يشرح الفكرة بتفصيل. الشورت مقطع قصير رأسي بفكرة واحدة سريعة.'),
('كيف أتابع الجديد؟','اشترك في القناة على يوتيوب، أو افتح قسم «جديد» في الصفحة الرئيسية.'),
('هل محتوى البورصة والاستثمار نصيحة مالية؟','لا. محتوى الأسهم والاستثمار للتعليم والمعرفة فقط، وليس توصية بالشراء أو البيع. القرار مسؤوليتك، ويفضل استشارة مختص.'),
('هل الموقع يجمع بياناتي؟','لا. الموقع لا يطلب تسجيلاً ولا يجمع بيانات. التفاصيل في صفحة سياسة الخصوصية.')]
page('faq.html','الأسئلة الشائعة',''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faq))
page('privacy.html','سياسة الخصوصية','''<p>نحترم خصوصيتك. هذا الموقع ثابت ولا يطلب منك إنشاء حساب ولا يجمع بياناتك الشخصية، ولا يعرض نماذج اشتراك أو تعليقات.</p>
<h2>الصور والمقاطع</h2><p>تُحمّل صور المقاطع المصغرة من خوادم يوتيوب. عند الضغط على أي مقطع تنتقل إلى يوتيوب، وتسري هناك سياسة الخصوصية الخاصة بيوتيوب.</p>
<h2>إحصائيات الزيارات</h2><p>نستخدم أداة إحصائيات بسيطة تحافظ على الخصوصية (GoatCounter) لمعرفة عدد الزيارات فقط. لا تستخدم ملفات تعريف الارتباط ولا تخزّن بيانات شخصية.</p>
<h2>روابط خارجية</h2><p>يحتوي الموقع على روابط إلى يوتيوب وفيسبوك. نحن غير مسؤولين عن سياسات الخصوصية في المواقع الخارجية.</p>
<h2>محتوى الاستثمار</h2><p>المحتوى المتعلق بالأسهم والاستثمار تعليمي فقط، وليس نصيحة مالية.</p>''')
w('404.html',head('الصفحة غير موجودة | Self Growth','404','',path='404.html')+'<main class="wrap prose" style="text-align:center"><h1>الصفحة غير موجودة</h1><p><a class="btn" href="index.html">العودة للرئيسية</a></p></main>'+foot())
# ---- videos page
allV=[i for i in items if i['k']=='V']
vp=head('الفيديوهات | Self Growth',f'{len(allV)} فيديو في التطوير الذاتي والنجاح والمهارات، الأحدث أولاً.','videos.html',path='videos.html')
vp+=f'''<main class="wrap"><div class="phead"><h1>الفيديوهات</h1><p>{len(allV)} فيديو، الأحدث أولاً.</p></div>
<div class="vgrid" id="allvd">{''.join(vcard(i,False,n>=24) for n,i in enumerate(allV))}</div>'''
if len(allV)>24: vp+='<div class="more"><button class="btn ghost" data-more="allvd">عرض المزيد</button></div>'
vp+='</main>'+foot()
w('videos.html',vp)
# ---- shorts page
sp=head(f'الشورتس | Self Growth',f'{len(allS)} شورت قصير في التطوير الذاتي والنجاح والمهارات وإدارة الوقت.','shorts.html',path='shorts.html')
sp+=f'''<main class="wrap"><div class="phead"><h1>الشورتس</h1><p>{len(allS)} شورت قصير، فكرة واحدة في أقل من دقيقة.</p></div>
<div class="vgrid shorts" id="allsh">{''.join(vcard(i,False,n>=24) for n,i in enumerate(allS))}</div>'''
if len(allS)>24: sp+='<div class="more"><button class="btn ghost" data-more="allsh">عرض المزيد</button></div>'
sp+=f'<p class="note">القناة تضم {TS} شورت، منها {UNT} شورت بدون عنوان على يوتيوب (يظهر بتاريخ النشر) ولم تُعرض هنا.</p>'
sp+='</main>'+foot()
w('shorts.html',sp)
json.dump(dict(cnt=cnt,latest=[i['id'] for i in latestV+latestS],items=len(items),unt=UNT,shorts=len(allS)),open('/tmp/summary.json','w'))
print(cnt,len(items),UNT,len(allS),[i['t'][:30] for i in latestV+latestS])
