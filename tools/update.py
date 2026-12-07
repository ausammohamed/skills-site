#!/usr/bin/env python3
"""متابعة قناة يوتيوب واقتراح فيديوهات جديدة لقسم «خريطة مشروعك».

القاعدة الأساسية: السكربت ده **بيقترح بس**. بيقرأ فيد القناة، يلاقي
الفيديوهات اللي لسه مش على الموقع، ويطبع لكل واحد اقتراح: ينفع يدخل نشاط
إيه. مفيش أي تعديل على الموقع، ولا بناء، ولا commit، ولا push، غير لما
صاحب الموقع يوافق على فيديو معيّن بأمر صريح.

الاستخدام:
  python3 tools/update.py
      اقتراحات بس. آمن تماماً، مبيغيّرش أي ملف.

  python3 tools/update.py --apply q9byN_nQOfw
      بعد الموافقة على فيديو واحد أو أكتر: يضيفهم للبيانات ويعيد بناء
      الموقع محلياً في مجلد البناء. برضه مفيش commit ولا push.

  python3 tools/update.py --apply <id> --new-activity "المطاعم والكافيهات" --slug restaurants
      لو الفيديو بيفتح نشاط جديد، وبعد موافقة صاحب الموقع على اسم النشاط.

ملاحظة: الفيديو اللي مش لاقي له نشاط موجود، السكربت مبيحاولش يخترع له
نشاط. بيقوله «محتاج قرار» وبيستنى.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import mapgen  # noqa: E402

ATOM = '{http://www.w3.org/2005/Atom}'
YT = '{http://www.youtube.com/xml/schemas/2015}'
MEDIA = '{http://search.yahoo.com/mrss/}'


def load_json(name):
    with open(os.path.join(HERE, name), encoding='utf8') as f:
        return json.load(f)


def save_json(name, data):
    with open(os.path.join(HERE, name), 'w', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')


def feed_entries():
    channel_id = load_json('videos.json').get('channel_id')
    url = f'https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        xml = r.read()
    root = ET.fromstring(xml)
    out = []
    for e in root.findall(f'{ATOM}entry'):
        vid = e.findtext(f'{YT}videoId')
        title = (e.findtext(f'{ATOM}title') or '').strip()
        desc = (e.findtext(f'{MEDIA}group/{MEDIA}description') or '').strip()
        pub = e.findtext(f'{ATOM}published') or ''
        if vid:
            out.append({'id': vid, 'title': title, 'desc': desc, 'published': pub})
    return out


def known_ids():
    return {e['id'] for e in load_json('videos.json')['entries']}


def proposals():
    m = mapgen.load()
    known = known_ids()
    fresh = [e for e in feed_entries() if e['id'] not in known]
    rows = []
    for e in fresh:
        target = mapgen.classify(e['title'], e['desc'])
        rows.append({'video': e, 'target': target,
                     'label': mapgen.target_label(m, target)})
    return rows


def report(rows):
    if not rows:
        print('مفيش فيديوهات جديدة على القناة. مفيش حاجة محتاجة موافقة.')
        return
    print(f'لقيت {len(rows)} فيديو جديد على القناة. مفيش حاجة هتتضاف غير بموافقتك:\n')
    for n, r in enumerate(rows, 1):
        v = r['video']
        print(f"{n}. {v['title']}")
        print(f"   https://youtu.be/{v['id']}")
        if r['target']['kind'] == 'new':
            if mapgen.is_business(v['title'], v['desc']):
                print('   الاقتراح: مالوش نشاط موجود، ومحتاج قرارك: نعمل نشاط جديد؟ اسمه إيه؟')
            else:
                print('   الاقتراح: مش داخل القسم (محتواه تطوير ذات/مال/بورصة، مش نشاط تجاري).')
        else:
            print(f"   الاقتراح: {r['label']}")
        print()
    print('للموافقة على واحد أو أكتر:')
    print('  python3 tools/update.py --apply ' + ' '.join(r['video']['id'] for r in rows[:1]))
    print('ولو نشاط جديد: زوّد --new-activity "اسم النشاط" --slug english-slug')


def build_local():
    """يبني الموقع محلياً في مجلد مؤقت. مفيش git هنا خالص."""
    tmp = os.path.join(ROOT, '_build')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    for f in ('gen.py', 'classify.py', 'mapgen.py', 'map.json', 'map_videos.json', 'map_texts.json',
              'descriptions.json', 'videos.json', 'shorts.json'):
        shutil.copy(os.path.join(HERE, f), tmp)
    subprocess.run([sys.executable, 'gen.py'], cwd=tmp, check=True)
    for f in os.listdir(tmp):
        if f.endswith('.html'):
            shutil.copy(os.path.join(tmp, f), ROOT)
    for d in ('v', 'm'):
        src = os.path.join(tmp, d)
        if os.path.isdir(src):
            shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
            shutil.copytree(src, os.path.join(ROOT, d))
    shutil.rmtree(tmp, ignore_errors=True)
    print('تم البناء محلياً. مفيش commit ولا push — راجع المعاينة الأول.')


def apply(ids, new_activity=None, slug=None):
    rows = {r['video']['id']: r for r in proposals()}
    missing = [i for i in ids if i not in rows]
    if missing:
        print('الفيديوهات دي مش في الفيد الجديد: ' + ', '.join(missing))
        return 1
    m = mapgen.load()
    videos = load_json('videos.json')
    descs = load_json('descriptions.json')
    snap = mapgen.load_videos()
    added = []
    for vid in ids:
        r = rows[vid]
        v = r['video']
        target = r['target']
        if target['kind'] == 'new':
            if not new_activity or not slug:
                print(f"{v['title']}: محتاج --new-activity \"الاسم\" --slug slug قبل ما يتضاف.")
                continue
            mapgen.add_activity(m, new_activity, slug)
            target = {'kind': 'activity', 'key': slug}
        if not mapgen.add_video(m, vid, target):
            print(f"{v['title']}: متضافش (مكانه مش موجود).")
            continue
        videos['entries'].insert(0, {'id': vid, 'title': v['title'], 'duration': None})
        snap[vid] = {'t': v['title'], 'd': None}
        descs.append({'i': len(descs) + 1, 'id': vid, 'title': v['title'], 'desc': v['desc']})
        added.append(vid)
    if not added:
        return 1
    mapgen.save(m)
    mapgen.save_videos(snap)
    save_json('videos.json', videos)
    save_json('descriptions.json', descs)
    print('اتضاف: ' + ', '.join(added))
    build_local()
    return 0


def main():
    ap = argparse.ArgumentParser(description='اقتراح فيديوهات جديدة لقسم خريطة مشروعك')
    ap.add_argument('--apply', nargs='+', metavar='ID', help='أضف الفيديوهات دي بعد الموافقة')
    ap.add_argument('--new-activity', help='اسم نشاط جديد (بالعربي) لو الفيديو بيفتح نشاط')
    ap.add_argument('--slug', help='معرّف إنجليزي للنشاط الجديد')
    a = ap.parse_args()
    if a.apply:
        return apply(a.apply, a.new_activity, a.slug)
    report(proposals())
    return 0


if __name__ == '__main__':
    sys.exit(main())
