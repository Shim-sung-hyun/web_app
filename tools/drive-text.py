"""드라이브 공유 폴더에서 교과 자료 글자만 뽑기 (2026-12-07, 국어 천재교육 정리 때 만듦).
폴더를 '링크가 있는 모든 사용자'로 잠시 공유해 두면, 로그인 없이 목록을 읽고 글자만 뽑는다.

쓰는 법
  python3 tools/drive-text.py tree 폴더ID > 목록.json          # 하위 폴더까지 파일 목록(경로·id)
  python3 tools/drive-text.py get 목록.json 글폴더 [--only 지도안,핵심정리] [--kinds hwp,pdf,pptx] [--jobs 6] [--raw]
      --raw : pdf를 -layout 없이 뽑음(2단 지면 지도서는 이쪽이 읽는 차례대로 나옴 — 수학 지도서 때)
      --ocr : 글자 층이 없는 스캔 pdf와 그림(jpg·png)을 tesseract(한국어)로 읽음(2026-12-07, 과학 실험들 때)
      --keep 폴더 : 받은 원본을 버리지 않고 그 폴더에 둠(그림을 Claude가 직접 Read로 볼 때, hwp 속 그림을 꺼낼 때)
      → 글폴더/<드라이브 경로>.txt  (이미 있는 txt는 건너뜀)

  hwp  : 통째로 받아 tools/hwp-text.py 로 글자 추출(한글 3.0도, '.hwp.doc'처럼 확장자가 잘못 붙은 것도 — 속을 보고 판단)
  doc·ppt·xls·docx·xlsx : 한글 파일이 아니면 LibreOffice(soffice)로 글자로 바꿈(ppt는 pdf를 거쳐)
  pdf  : 통째로 받아 pdftotext (글자가 깨진 교과서 PDF는 OCR이 필요 — charum-curriculum의 교육과정/국어/README.md)
  pptx : 수십 MB짜리도 통째로 받지 않음 — HTTP Range로 zip 목차와 슬라이드·노트 xml만 읽음(보통 1~3%)
  jpg·png : --ocr 일 때만 tesseract. 실험 책 쪽 사진처럼 그림이 많은 것은 --keep 으로 받아 Claude가 직접 보는 편이 정확함.
  zip 등 나머지는 건너뜀.
  OCR 준비: apt-get update && apt-get install -y tesseract-ocr tesseract-ocr-kor
            (OMP_THREAD_LIMIT=1 로 돌림 — 안 그러면 여러 개를 함께 돌릴 때 쪽당 몇 분씩 걸림. 150dpi 회색, --psm 4)

원문 글은 저장소에 넣지 않는다(스크래치에 두고, 정리한 md만 저장소에).
"""
import argparse, html, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, zipfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
DL = 'https://drive.usercontent.google.com/download?id=%s&export=download&confirm=t'
RAW = False
OCR = False
KEEP = None
UA = {'User-Agent': 'Mozilla/5.0'}


def fetch(url, rng=None):
    h = dict(UA)
    if rng:
        h['Range'] = 'bytes=%d-%d' % rng
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120) as r:
        return r.read(), r.headers


# ---------- 목록 ----------
def tree(fid, path=''):
    page = fetch('https://drive.google.com/embeddedfolderview?id=' + fid)[0].decode('utf-8', 'ignore')
    out = []
    for m in re.finditer(r'id="entry-([\w-]+)".*?href="([^"]+)".*?flip-entry-title">([^<]*)', page, re.S):
        eid, href, title = m.group(1), m.group(2), html.unescape(m.group(3))
        p = path + '/' + title if path else title
        if '/folders/' in href:
            out += tree(eid, p)
        else:
            out.append({'id': eid, 'path': p})
    return out


# ---------- 글자 뽑기 ----------
class RangeFile(io.RawIOBase):
    """zipfile이 필요한 곳만 Range로 읽게 하는 파일 흉내. 64KB 단위로 붙잡아 둠."""
    BLK = 1 << 16

    def __init__(self, url):
        self.url, self.pos, self.cache = url, 0, {}
        _, h = fetch(url, (0, 0))
        self.size = int(h['Content-Range'].split('/')[-1])
        self.got = 0

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def _blocks(self, a, b):
        need = [i for i in range(a // self.BLK, b // self.BLK + 1) if i not in self.cache]
        while need:  # 이어진 블록은 한 번에
            s = e = need.pop(0)
            while need and need[0] == e + 1:
                e = need.pop(0)
            data, _ = fetch(self.url, (s * self.BLK, min(self.size, (e + 1) * self.BLK) - 1))
            self.got += len(data)
            for i in range(s, e + 1):
                self.cache[i] = data[(i - s) * self.BLK:(i - s + 1) * self.BLK]

    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        n = min(n, self.size - self.pos)
        if n <= 0: return b''
        a, b = self.pos, self.pos + n - 1
        self._blocks(a, b)
        buf = b''.join(self.cache[i] for i in range(a // self.BLK, b // self.BLK + 1))
        off = a - (a // self.BLK) * self.BLK
        self.pos += n
        return buf[off:off + n]

    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)


def xml_text(x):
    paras = re.findall(r'<a:p>.*?</a:p>|<a:p .*?</a:p>', x, re.S)
    lines = [''.join(re.findall(r'<a:t>([^<]*)</a:t>', p)) for p in paras]
    return '\n'.join(html.unescape(l) for l in lines if l.strip())


def pptx_text(fid):
    rf = RangeFile(DL % fid)
    z = zipfile.ZipFile(rf)
    num = lambda n: int(re.search(r'(\d+)\.xml$', n).group(1))
    slides = sorted([n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', n)], key=num)
    notes = {num(n): n for n in z.namelist() if re.match(r'ppt/notesSlides/notesSlide\d+\.xml$', n)}
    out = []
    for s in slides:
        k = num(s)
        out.append('=== 슬라이드 %d ===' % k)
        out.append(xml_text(z.read(s).decode('utf-8', 'ignore')))
        if k in notes:  # 노트 번호가 슬라이드 번호와 늘 같지는 않지만 대개 같음
            t = xml_text(z.read(notes[k]).decode('utf-8', 'ignore'))
            t = '\n'.join(l for l in t.splitlines() if not l.strip().isdigit())
            if t.strip():
                out.append('[노트] ' + t)
    return '\n'.join(out), rf.got, rf.size


def load_hwp():
    spec = importlib.util.spec_from_file_location('hwptext', os.path.join(HERE, 'hwp-text.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.hwp_text


def whole(fid, suffix):
    data, _ = fetch(DL % fid)
    f = tempfile.NamedTemporaryFile(suffix=suffix, delete=False); f.write(data); f.close()
    return f.name, len(data)


def ocr_png(png):
    env = dict(os.environ, OMP_THREAD_LIMIT='1')
    return subprocess.run(['tesseract', png, '-', '-l', 'kor', '--psm', '4'], capture_output=True, text=True, env=env).stdout


def ocr_file(path, ext):
    if ext != 'pdf':
        return ocr_png(path)
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['pdftoppm', '-r', '150', '-gray', '-png', path, d + '/p'], capture_output=True)
        pages = sorted(f for f in os.listdir(d) if f.endswith('.png'))
        return '\n'.join('=== %d쪽\n%s' % (k + 1, ocr_png(os.path.join(d, f))) for k, f in enumerate(pages))


def pdf_text(path):
    txt = subprocess.run(['pdftotext'] + ([] if RAW else ['-layout']) + [path, '-'], capture_output=True, text=True).stdout
    if OCR:
        pages = max(1, txt.count('\f'))
        if len(re.sub(r'\s', '', txt)) < 40 * pages:  # 글자 층이 없는 스캔본
            txt = ocr_file(path, 'pdf')
    return txt


def office_text(path, ext, hwp_text):
    with open(path, 'rb') as f:
        head = f.read(32)
    if head.startswith(b'HWP Document File') or head.startswith(b'\xd0\xcf\x11\xe0'):  # 한글이면 한글로(Word 등은 실패 → soffice)
        try:
            return hwp_text(path)
        except Exception:
            pass
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, 'a.' + ext); shutil.copy(path, src)
        if ext in ('ppt', 'pptx', 'pps'):
            subprocess.run(['soffice', '-env:UserInstallation=file://' + d + '/u', '--headless', '--convert-to', 'pdf', '--outdir', d, src], capture_output=True, timeout=300)
            return subprocess.run(['pdftotext', '-layout', os.path.join(d, 'a.pdf'), '-'], capture_output=True, text=True).stdout
        subprocess.run(['soffice', '-env:UserInstallation=file://' + d + '/u', '--headless', '--convert-to', 'txt:Text (encoded):UTF8', '--outdir', d, src], capture_output=True, timeout=300)
        t = os.path.join(d, 'a.txt')
        return open(t, encoding='utf-8', errors='ignore').read().lstrip('\ufeff') if os.path.exists(t) else ''


def one(item, outdir, hwp_text):
    ext = item['path'].rsplit('.', 1)[-1].lower()
    dst = os.path.join(outdir, item['path'] + '.txt')
    if os.path.exists(dst):
        return 'skip', item['path']
    try:
        if ext == 'pptx':
            txt, got, size = pptx_text(item['id'])
            note = '%d%%' % (100 * got // max(size, 1))
        elif ext in ('hwp', 'pdf', 'doc', 'docx', 'ppt', 'xls', 'xlsx', 'jpg', 'jpeg', 'png'):
            if ext in ('jpg', 'jpeg', 'png') and not OCR and not KEEP:
                return 'pass', item['path']
            tmp, size = whole(item['id'], '.' + ext)
            try:
                if KEEP:
                    k = os.path.join(KEEP, item['path']); os.makedirs(os.path.dirname(k), exist_ok=True); shutil.copy(tmp, k)
                if ext == 'hwp':
                    txt = hwp_text(tmp)
                elif ext == 'pdf':
                    txt = pdf_text(tmp)
                elif ext in ('jpg', 'jpeg', 'png'):
                    if not OCR:
                        return 'kept', item['path']
                    txt = ocr_file(tmp, ext)
                else:
                    txt = office_text(tmp, ext, hwp_text)
            finally:
                os.unlink(tmp)
            note = '%dKB' % (size // 1024)
        else:
            return 'pass', item['path']
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(txt)
        return 'ok ' + note, item['path']
    except Exception as e:  # 하나가 안 돼도 나머지는 계속
        return 'FAIL %s' % e, item['path']


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    t = sub.add_parser('tree'); t.add_argument('folder')
    g = sub.add_parser('get'); g.add_argument('list'); g.add_argument('outdir')
    g.add_argument('--only', help='파일 이름에 이 말 가운데 하나가 든 것만(쉼표로)')
    g.add_argument('--kinds', default='hwp,pdf,pptx,doc,ppt', help='docx,xls,xlsx,jpg,png 도 됨')
    g.add_argument('--jobs', type=int, default=6)
    g.add_argument('--raw', action='store_true', help='pdf를 -layout 없이(2단 지면)')
    g.add_argument('--ocr', action='store_true', help='스캔 pdf·그림을 tesseract 한국어로')
    g.add_argument('--keep', help='받은 원본을 둘 폴더')
    a = ap.parse_args()
    if a.cmd == 'tree':
        json.dump(tree(a.folder), sys.stdout, ensure_ascii=False, indent=1)
        return
    items = json.load(open(a.list, encoding='utf-8'))
    kinds = a.kinds.split(',')
    items = [i for i in items if i['path'].rsplit('.', 1)[-1].lower() in kinds]
    if a.only:
        words = a.only.split(',')
        items = [i for i in items if any(w in i['path'].rsplit('/', 1)[-1] for w in words)]
    global RAW, OCR, KEEP
    RAW, OCR, KEEP = a.raw, a.ocr, a.keep
    hwp_text = load_hwp()
    with ThreadPoolExecutor(a.jobs) as ex:
        for st, p in ex.map(lambda i: one(i, a.outdir, hwp_text), items):
            print(st, p, flush=True)


if __name__ == '__main__':
    main()
