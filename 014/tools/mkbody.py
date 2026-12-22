# 014 아픈 곳 그림: 몸 지도 4장(media/actions/mom-face·mom-teeth·mom-front·mom-back.webp)에 빨간 표시를 그려
# media/actions/mom-<부위>-c.webp 15장을 만든다(2026-12-04). 성기·엉덩이는 옷 위 그 자리에 표시만(선생님 뜻).
# 몸 지도를 다시 받으면 아래 자리(512×512 기준 x, y, 반지름)를 고치고 돌림: python3 014/tools/mkbody.py
# 하나만: python3 014/tools/mkbody.py pal
import sys
from PIL import Image, ImageDraw
P = {  # 부위: (바탕, x, y, 반지름)
 'meori': ('face', 256, 92, 62), 'nun': ('face', 180, 258, 38), 'gwi': ('face', 116, 270, 38), 'ko': ('face', 255, 296, 36),
 'ip': ('face', 255, 350, 40), 'i': ('teeth', 258, 356, 58),
 'mok': ('front', 254, 116, 30), 'bae': ('front', 256, 210, 40), 'pal': ('front', 188, 218, 32), 'son': ('front', 148, 274, 32),
 'dari': ('front', 228, 400, 36), 'bal': ('front', 208, 466, 32), 'seonggi': ('front', 257, 310, 30),
 'deung': ('back', 256, 172, 48), 'eongdeongi': ('back', 256, 296, 40)}
for k, (b, x, y, r) in P.items():
    if sys.argv[1:] and k not in sys.argv[1:]: continue
    im = Image.open(f'media/actions/mom-{b}.webp').convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg   # 투명한 원본도 흰 바탕으로
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    d.ellipse((x-r, y-r, x+r, y+r), fill=(230, 40, 40, 70), outline=(214, 30, 30, 255), width=max(5, r//6))
    out = Image.alpha_composite(im, o).convert('RGB')
    if b in ('front', 'back'):   # 온몸은 칸에서 작아서 표시 둘레를 키움(몸의 어디인지 보일 만큼 넉넉히 340px)
        S = 340; cx = 256; cy = min(max(y, S // 2), 512 - S // 2); out = out.crop((cx - S // 2, cy - S // 2, cx + S // 2, cy + S // 2))
    out.resize((384, 384), Image.LANCZOS).save(f'media/actions/mom-{k}-c.webp', quality=84)
    print(k, end=' ')
