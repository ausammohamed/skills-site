"""خريطة مشروعك: بيانات الأنشطة + قواعد تصنيف الفيديوهات.

tools/map.json هو المصدر الوحيد للأنشطة وتوزيع الفيديوهات عليها.
gen.py يقرأه ويولّد صفحات القسم، و tools/update.py يقترح إضافات جديدة
عليه بعد موافقة صاحب الموقع، ولا ينشر أي حاجة لوحده.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MAP_PATH = os.path.join(HERE, 'map.json')

# نشاط كامل ياخد الأولوية على تصنيف المجموعات العامة
ACTIVITY_RULES = [
    ('realestate', r'شقة|شقق|عقار|عقاري|عقارات|وسيط|العمارة|عمارة|إيجار|ايجار|تمليك|سكن'),
    ('maintenance', r'صيانة|اتحاد الملاك|سباكة|كهرباء|مصعد|تشطيب|مقاول'),
]

# المجموعات جوه «كل المشاريع»
GROUP_RULES = [
    ('sales', r'سعر|السعر|بيع|البيع|مبيعات|عميل|العميل|منتج|منافس|تفاوض|إقناع|اعتراض'),
    ('marketing', r'تسويق|إعلان|اعلان|الإعلان|عملاء|جذب|ميزانية'),
    ('mgmt', r'بيزنس|بزنس|مشروع|مشاريع|إدارة|الإدارة|توسع|فرع|سيستم|مبادئ'),
    ('money', r'فلوس|فلوسك|دخل|مصروف|مرتب|رأس مال|راس المال|قبض|أصول'),
]


def load():
    with open(MAP_PATH, encoding='utf8') as f:
        return json.load(f)


def save(m):
    with open(MAP_PATH, 'w', encoding='utf8') as f:
        json.dump(m, f, ensure_ascii=False, indent=1)
        f.write('\n')


def activities(m=None):
    return (m or load())['activities']


def activity(m, slug):
    for a in m['activities']:
        if a['slug'] == slug:
            return a
    return None


def all_ids(m=None):
    out = []
    for a in activities(m):
        for g in a['groups']:
            out.extend(g['ids'])
    return out


def count(a):
    return sum(len(g['ids']) for g in a['groups'])


def classify(title, desc=''):
    """يرجّع {'kind': 'activity'|'group'|'new', 'key': slug أو مفتاح المجموعة}."""
    text = f'{title or ""}\n{desc or ""}'
    for slug, pat in ACTIVITY_RULES:
        if re.search(pat, text):
            return {'kind': 'activity', 'key': slug}
    for key, pat in GROUP_RULES:
        if re.search(pat, text):
            return {'kind': 'group', 'key': key}
    return {'kind': 'new', 'key': None}


def target_label(m, target):
    if target['kind'] == 'activity':
        a = activity(m, target['key'])
        return f"نشاط «{a['name']}»" if a else f"نشاط {target['key']}"
    if target['kind'] == 'group':
        for g in activity(m, 'all')['groups']:
            if g.get('key') == target['key']:
                return f"كل المشاريع ← {g['title']}"
    return 'نشاط جديد'


def add_video(m, vid, target):
    """يضيف الفيديو لمكانه في البيانات. مفيش حفظ هنا — save() من بره."""
    if vid in all_ids(m):
        return False
    if target['kind'] == 'activity':
        a = activity(m, target['key'])
        if not a:
            return False
        a['groups'][0]['ids'].append(vid)
        return True
    if target['kind'] == 'group':
        for g in activity(m, 'all')['groups']:
            if g.get('key') == target['key']:
                g['ids'].append(vid)
                return True
        return False
    return False


def add_activity(m, name, slug, short='', desc=''):
    if activity(m, slug):
        return False
    m['activities'].append({'slug': slug, 'name': name, 'short': short,
                            'desc': desc, 'groups': [{'title': '', 'key': '', 'ids': []}]})
    return True

# مؤشر إن الفيديو ليه علاقة بالشغل والمشاريع أصلاً
BIZ_HINT = re.compile(
    r'مشروع|مشاريع|بيزنس|بزنس|شركة|محل|متجر|معرض|مطعم|كافيه|صيدلي|عياد|'
    r'صالون|حلاق|ورشة|مصنع|مقاول|صيانة|فرع|عملاء|عميل|مبيعات|بيع|تبيع|'
    r'تسويق|إعلان|اعلان|سعر|تسعير|منافس|بضاعة|منتج|تجار|استقبال|أرباح|ارباح')


def is_business(title, desc=''):
    return bool(BIZ_HINT.search(f'{title or ""}\n{desc or ""}'))

VIDEOS_PATH = os.path.join(HERE, 'map_videos.json')


def load_videos():
    """نسخة ثابتة من بيانات فيديوهات القسم، عشان سحب القناة مبيغيّرش القسم."""
    try:
        with open(VIDEOS_PATH, encoding='utf8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_videos(d):
    with open(VIDEOS_PATH, 'w', encoding='utf8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')

TEXTS_PATH = os.path.join(HERE, 'map_texts.json')


def load_texts():
    """نصوص صندوق «الحل» لكل حلقة، مكتوبة ومراجعة قبل النشر."""
    try:
        with open(TEXTS_PATH, encoding='utf8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_texts(d):
    with open(TEXTS_PATH, 'w', encoding='utf8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
