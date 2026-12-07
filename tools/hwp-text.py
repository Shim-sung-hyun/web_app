"""한글 문서에서 본문 글자만 뽑는다 — HWP 5.0은 표준 라이브러리만(2026-12-02), HWP 3.0도(2026-12-07).
쓰는 법: python3 tools/hwp-text.py 파일.hwp > 파일.txt
         python3 tools/hwp-text.py 파일.hwp --images 그림폴더   # 문서 속 그림도 꺼냄(HWP 5.0)
드라이브 자료(지도안 등)를 정리할 때. 표는 칸 순서대로 줄줄이 나온다. 암호 건 문서·HWPX(.hwpx)는 안 됨.
- 확장자가 아니라 파일 속을 보고 판단한다 — '이름.hwp.doc'처럼 확장자가 잘못 붙은 한글 파일도 그대로 읽힘.
- HWP 3.0(옛 한글 3.0, 1990년대): LibreOffice(soffice)로 본문을 열고, 글상자 속 글은 파일을 직접 풀어
  조합형 글자를 꺼내 덧붙인다(「글상자에서 꺼낸 글」 아래). 글상자 글은 순서가 뒤바뀌거나 다른 글이 섞일 수 있음.
  soffice가 없으면 글상자에서 꺼낸 글만 나온다(apt-get install -y libreoffice-writer).
"""
import os, re, shutil, struct, subprocess, sys, tempfile, zlib

def read_cfb(data):
    ss = 1 << struct.unpack_from('<H', data, 30)[0]
    mss = 1 << struct.unpack_from('<H', data, 32)[0]
    n_fat, dir_start, _, mini_cut, minifat_start, n_minifat, difat_start, n_difat = struct.unpack_from('<IIIIIIII', data, 44)
    difat = list(struct.unpack_from('<109I', data, 76))
    sec = lambda i: data[512 + i * ss: 512 + (i + 1) * ss]
    d = difat_start
    for _ in range(n_difat):
        blk = sec(d); vals = struct.unpack('<%dI' % (ss // 4), blk)
        difat += vals[:-1]; d = vals[-1]
    fat = []
    for s in difat[:n_fat]:
        fat += struct.unpack('<%dI' % (ss // 4), sec(s))
    def chain(start):
        out, s, guard = [], start, 0
        while s < 0xFFFFFFFA and guard < 10**6:
            out.append(s); s = fat[s]; guard += 1
        return out
    dirdata = b''.join(sec(s) for s in chain(dir_start))
    entries = []
    for i in range(len(dirdata) // 128):
        e = dirdata[i * 128:(i + 1) * 128]
        nl = struct.unpack_from('<H', e, 64)[0]
        name = e[:max(nl - 2, 0)].decode('utf-16le', 'ignore')
        typ = e[66]; start, size = struct.unpack_from('<II', e, 116)
        entries.append((name, typ, start, size))
    root = entries[0]
    ministream = b''.join(sec(s) for s in chain(root[2])) if root[2] < 0xFFFFFFFA else b''
    minifat = []
    if n_minifat:
        for s in chain(minifat_start):
            minifat += struct.unpack('<%dI' % (ss // 4), sec(s))
    def stream(name):
        for n, t, start, size in entries:
            if n == name and t == 2:
                if size < mini_cut:
                    out, s = [], start
                    while s < 0xFFFFFFFA:
                        out.append(ministream[s * mss:(s + 1) * mss]); s = minifat[s]
                    return b''.join(out)[:size]
                return b''.join(sec(s) for s in chain(start))[:size]
        return None
    return stream

EXT = {1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23}

def para_text(b):
    out, i = [], 0
    n = len(b) // 2
    while i < n:
        c = struct.unpack_from('<H', b, i * 2)[0]
        if c in EXT:
            if c == 9: out.append('\t')
            i += 8; continue
        if c in (10, 13): out.append('\n')
        elif c >= 32: out.append(chr(c))
        i += 1
    return ''.join(out).encode('utf-16-le', 'surrogatepass').decode('utf-16-le', 'replace')

def hwp3_dig(data):
    """HWP 3.0 파일을 직접 풀어 조합형 한글 줄을 꺼냄(글상자 글 포함). 깨진 줄은 KS 완성형 비율로 거름."""
    u = b''
    for off in range(30, 3000):
        try:
            u = zlib.decompressobj(-15).decompress(data[off:])
            if len(u) > 1000: break
        except Exception:
            pass
    if len(u) < 1000: u = data
    keep = '·…“”‘’○●□■◎△▲①②③④⑤※→～℃'
    def ks(c):
        try: return len(c.encode('euc-kr')) == 2  # 완성형 2350자(그 밖은 자모 8바이트로 나옴)
        except UnicodeEncodeError: return False
    lines = []
    for st in (1, 0):
        out = []
        for i in range(st, len(u) - 1, 2):
            w = u[i] | (u[i + 1] << 8)
            if w >= 0x8000:
                try: c = bytes([w >> 8, w & 255]).decode('johab')
                except UnicodeDecodeError: c = '\0'
                out.append(c if ('가' <= c <= '힣' or c in keep) else '\0')
            elif 32 <= w < 127: out.append(chr(w))
            elif w == 13: out.append('\n')
            else: out.append('\0')
        for run in re.split(r'[\0\n]+', ''.join(out)):
            h = [c for c in run if '가' <= c <= '힣']
            if len(h) >= 3 and sum(map(ks, h)) / len(h) >= 0.95 and len(h) / max(1, len(run.replace(' ', ''))) > 0.4:
                r = run.strip()
                if r not in lines: lines.append(r)
    return lines


def hwp3_text(path):
    body = ''
    if shutil.which('soffice'):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, 'a.hwp'); shutil.copy(path, src)
            subprocess.run(['soffice', '-env:UserInstallation=file://' + d + '/u', '--headless',  # 따로 프로필 — 여러 개를 함께 돌려도 됨
                            '--convert-to', 'txt:Text (encoded):UTF8', '--outdir', d, src],
                           capture_output=True, timeout=180)
            t = os.path.join(d, 'a.txt')
            if os.path.exists(t): body = open(t, encoding='utf-8', errors='ignore').read().lstrip('\ufeff').strip()
    flat = re.sub(r'\s', '', body)
    extra = [l for l in hwp3_dig(open(path, 'rb').read()) if re.sub(r'\s', '', l) not in flat]
    if extra:
        body += ('\n\n' if body else '') + '[글상자에서 꺼낸 글]\n' + '\n'.join(extra)
    return body


def hwp_images(path, outdir):
    """HWP 5.0 문서 속 그림(BinData)을 꺼냄. 꺼낸 수를 돌려줌."""
    stream = read_cfb(open(path, 'rb').read())
    comp = bool(struct.unpack_from('<I', stream('FileHeader'), 36)[0] & 1)
    os.makedirs(outdir, exist_ok=True); n = 0
    for i in range(1, 500):
        for e in ('jpg', 'jpeg', 'png', 'bmp', 'gif', 'wmf', 'emf', 'tif'):
            b = stream('BIN%04X.%s' % (i, e))
            if b is None: continue
            if comp:
                try: b = zlib.decompress(b, -15)
                except zlib.error: pass
            open(os.path.join(outdir, '%02d.%s' % (i, e)), 'wb').write(b); n += 1
    return n


def kind(path):
    head = open(path, 'rb').read(32)
    if head.startswith(b'HWP Document File V3'): return 3
    if head.startswith(b'\xd0\xcf\x11\xe0'): return 5
    return 0


def hwp_text(path):
    k = kind(path)
    if k == 3: return hwp3_text(path)
    if k != 5: raise ValueError('한글 파일이 아님(HWPX·암호 문서도 안 됨): ' + path)
    data = open(path, 'rb').read()
    stream = read_cfb(data)
    fh = stream('FileHeader')
    compressed = bool(struct.unpack_from('<I', fh, 36)[0] & 1)
    texts, k = [], 0
    while True:
        s = stream('Section%d' % k)
        if s is None: break
        if compressed: s = zlib.decompress(s, -15)
        p = 0
        while p + 4 <= len(s):
            h = struct.unpack_from('<I', s, p)[0]; p += 4
            tag, size = h & 0x3FF, h >> 20
            if size == 0xFFF:
                size = struct.unpack_from('<I', s, p)[0]; p += 4
            if tag == 67:
                t = para_text(s[p:p + size]).strip()
                if t: texts.append(t)
            p += size
        k += 1
    return '\n'.join(texts)

if __name__ == '__main__':
    if '--images' in sys.argv:
        i = sys.argv.index('--images')
        print(hwp_images(sys.argv[1], sys.argv[i + 1]), '개 꺼냄')
    else:
        sys.stdout.write(hwp_text(sys.argv[1]) + '\n')
