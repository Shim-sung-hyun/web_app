"""HWP 5.0(한글) 문서에서 본문 글자만 뽑는다 — 표준 라이브러리만(패키지 설치 없음, 2026-12-02).
쓰는 법: python3 tools/hwp-text.py 파일.hwp > 파일.txt
드라이브 자료(지도안 등)를 정리할 때. 표는 칸 순서대로 줄줄이 나온다. 암호 건 문서·HWPX(.hwpx)는 안 됨.
"""
import struct, sys, zlib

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

def hwp_text(path):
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
    sys.stdout.write(hwp_text(sys.argv[1]) + '\n')
