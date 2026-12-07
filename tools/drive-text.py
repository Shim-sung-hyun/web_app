"""드라이브 공유 폴더에서 교과 자료 글자만 뽑기 (2026-12-07, 국어 천재교육 정리 때 만듦).
폴더를 '링크가 있는 모든 사용자'로 잠시 공유해 두면, 로그인 없이 목록을 읽고 글자만 뽑는다.

쓰는 법
  python3 tools/drive-text.py tree 폴더ID > 목록.json          # 하위 폴더까지 파일 목록(경로·id)
  python3 tools/drive-text.py get 목록.json 글폴더 [--only 지도안,핵심정리] [--kinds hwp,pdf,pptx] [--jobs 6] [--raw]
      --raw : pdf를 -layout 없이 뽑음(2단 지면 지도서는 이쪽이 읽는 차례대로 나옴 — 수학 지도서 때)
      → 글폴더/<드라이브 경로>.txt  (이미 있는 txt는 건너뜀)

  hwp  : 통째로 받아 tools/hwp-text.py 로 글자 추출
  pdf  : 통째로 받아 pdftotext (글자가 깨진 교과서 PDF는 OCR이 필요 — charum-curriculum의 교육과정/국어/README.md)
  pptx : 수십 MB짜리도 통째로 받지 않음 — HTTP Range로 zip 목차와 슬라이드·노트 xml만 읽음(보통 1~3%)
  zip 등 나머지는 건너뜀.

원문 글은 저장소에 넣지 않는다(스크래치에 두고, 정리한 md만 저장소에).
"""
import argparse, html, importlib.util, io, json, os, re, subprocess, sys, tempfile, zipfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
DL = 'https://drive.usercontent.google.com/download?id=%s&export=download&confirm=t'
RAW = False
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


def one(item, outdir, hwp_text):
    ext = item['path'].rsplit('.', 1)[-1].lower()
    dst = os.path.join(outdir, item['path'] + '.txt')
    if os.path.exists(dst):
        return 'skip', item['path']
    try:
        if ext == 'pptx':
            txt, got, size = pptx_text(item['id'])
            note = '%d%%' % (100 * got // max(size, 1))
        elif ext in ('hwp', 'pdf'):
            tmp, size = whole(item['id'], '.' + ext)
            try:
                if ext == 'hwp':
                    txt = hwp_text(tmp)
                else:
                    txt = subprocess.run(['pdftotext'] + ([] if RAW else ['-layout']) + [tmp, '-'], capture_output=True, text=True).stdout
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
    g.add_argument('--kinds', default='hwp,pdf,pptx')
    g.add_argument('--jobs', type=int, default=6)
    g.add_argument('--raw', action='store_true', help='pdf를 -layout 없이(2단 지면)')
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
    global RAW
    RAW = a.raw
    hwp_text = load_hwp()
    with ThreadPoolExecutor(a.jobs) as ex:
        for st, p in ex.map(lambda i: one(i, a.outdir, hwp_text), items):
            print(st, p, flush=True)


if __name__ == '__main__':
    main()
