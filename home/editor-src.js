/* 차름 홈 글쓰기 에디터 (원본). 고친 뒤 README.txt의 '묶기' 명령으로 editor.js를 다시 만든다.
   글자를 다루는 속 부분은 Tiptap(MIT)이고, 단추와 규칙은 차름에 맞춘 것. */
import DOMPurify from 'dompurify';
import { Editor, Node, mergeAttributes } from '@tiptap/core';
import StarterKit from '@tiptap/starter-kit';
import Image from '@tiptap/extension-image';
import TextAlign from '@tiptap/extension-text-align';
import Placeholder from '@tiptap/extension-placeholder';
import { Table, TableRow, TableHeader, TableCell } from '@tiptap/extension-table';
import { TextStyle, Color } from '@tiptap/extension-text-style';

/* 사진: 크기(작게·보통·꽉 차게)를 함께 저장 */
const Photo = Image.extend({
  addAttributes() {
    return {
      ...this.parent?.(),
      size: {
        default: 'full',
        parseHTML: el => el.getAttribute('data-size') || 'full',
        renderHTML: a => ({ 'data-size': a.size }),
      },
    };
  },
}).configure({ allowBase64: true });

/* 동영상: 유튜브 주소만 받는다 */
const Video = Node.create({
  name: 'video', group: 'block', atom: true,
  addAttributes() { return { src: { default: null } }; },
  parseHTML() {
    return [{ tag: 'iframe[src]', getAttrs: el => (/^https:\/\/www\.youtube(-nocookie)?\.com\/embed\/[\w-]+/.test(el.getAttribute('src')) ? {} : false) }];
  },
  renderHTML({ HTMLAttributes }) {
    return ['iframe', mergeAttributes(HTMLAttributes, { class: 'post-video', allowfullscreen: 'true', loading: 'lazy', title: '동영상' })];
  },
});

export function youtubeEmbed(url) {
  const m = String(url).trim().match(/^https?:\/\/(?:www\.|m\.)?(?:youtu\.be\/|youtube\.com\/(?:watch\?(?:.*&)?v=|shorts\/|embed\/|live\/))([\w-]{6,20})/);
  return m ? 'https://www.youtube-nocookie.com/embed/' + m[1] : null;
}

/* 큰 사진은 긴 쪽 1600점으로 줄인다. 작은 것과 투명한 그림은 그대로 */
export async function shrinkPhoto(file, max = 1600) {
  const raw = () => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = no; r.readAsDataURL(file); });
  if (/gif|svg/.test(file.type)) return raw();
  let bmp;
  try { bmp = await createImageBitmap(file, { imageOrientation: 'from-image' }); } catch (e) { return null; }
  const k = Math.min(1, max / Math.max(bmp.width, bmp.height));
  if (k === 1 && file.size < 400000) return raw();
  const c = document.createElement('canvas');
  c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
  c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
  return /png|webp/.test(file.type) ? c.toDataURL('image/webp', .88) : c.toDataURL('image/jpeg', .86);
}

const extensions = placeholder => [
  StarterKit.configure({
    heading: { levels: [2, 3] },
    link: { openOnClick: false, autolink: true, defaultProtocol: 'https', HTMLAttributes: { target: '_blank', rel: 'noopener' } },
  }),
  TextStyle, Color,
  TextAlign.configure({ types: ['heading', 'paragraph'] }),
  Table.configure({ resizable: false }), TableRow, TableHeader, TableCell,
  Photo, Video,
  Placeholder.configure({ placeholder }),
];

export function createEditor({ element, content, placeholder, onUpdate, onSelection, onPhotos }) {
  const pick = list => [...(list || [])].filter(f => f.type.startsWith('image/'));
  return new Editor({
    element, content, extensions: extensions(placeholder || ''),
    onUpdate: ({ editor }) => onUpdate && onUpdate(editor),
    onTransaction: ({ editor }) => onSelection && onSelection(editor),
    editorProps: {
      attributes: { class: 'post-body', spellcheck: 'false', 'aria-label': '글 내용' },
      handlePaste(view, e) {
        const html = e.clipboardData?.getData('text/html');
        const f = pick(e.clipboardData?.files);
        if (f.length && !html) { onPhotos(f); return true; }
        return false;
      },
      handleDrop(view, e, slice, moved) {
        const f = pick(e.dataTransfer?.files);
        if (moved || !f.length) return false;
        const at = view.posAtCoords({ left: e.clientX, top: e.clientY });
        e.preventDefault(); onPhotos(f, at?.pos); return true;
      },
    },
  });
}

/* 소스로 쓴 글을 보통 화면으로 바꾸면 꾸밈이 사라지는지 미리 본다 */
export function losesStyle(html) {
  const d = new DOMParser().parseFromString(html, 'text/html');
  const known = new Set(['P', 'H2', 'H3', 'STRONG', 'B', 'EM', 'I', 'U', 'S', 'A', 'UL', 'OL', 'LI', 'BLOCKQUOTE', 'HR', 'BR', 'IMG', 'TABLE', 'TBODY', 'THEAD', 'TR', 'TD', 'TH', 'COLGROUP', 'COL', 'CODE', 'PRE', 'SPAN', 'IFRAME']);
  return [...d.body.querySelectorAll('*')].some(el => {
    if (!known.has(el.tagName)) return true;
    const st = (el.getAttribute('style') || '').replace(/(text-align|color|min-width|width)\s*:[^;]+;?/g, '').trim();
    return !!st;
  });
}

/* 화면에 내보내기 전 글 거르기(DOMPurify). 옛 손님 글이나 복사해 온 소스에 스크립트·가짜 입력 칸·화면 덮기가 섞여 있어도 돌지 않게 한다.
   끼워 넣는 창은 아래 사이트만. 다른 곳은 링크로 바꾼다. */
const FRAMES = /^https:\/\/(www\.youtube\.com|www\.youtube-nocookie\.com|player\.vimeo\.com|drive\.google\.com|docs\.google\.com|play-tv\.kakao\.com|tv\.kakao\.com|www\.charum\.org|shim-sung-hyun\.github\.io)\//i;
DOMPurify.addHook('uponSanitizeElement', (n, d) => {
  if (d.tagName !== 'iframe' || !n.getAttribute) return;
  const src = (n.getAttribute('src') || '').trim().replace(/^\/\//, 'https://');
  if (FRAMES.test(src)) return n.setAttribute('src', src);
  if (/^https?:\/\//i.test(src) && n.parentNode) { const a = n.ownerDocument.createElement('a'); a.href = src; a.target = '_blank'; a.rel = 'noopener'; a.textContent = '다른 사이트의 화면 보기'; n.parentNode.insertBefore(a, n); }
  n.remove();
});
DOMPurify.addHook('afterSanitizeAttributes', n => {
  if (n.tagName === 'A' && n.hasAttribute('href') && !n.getAttribute('href').startsWith('#')) { n.setAttribute('target', '_blank'); n.setAttribute('rel', 'noopener'); }
  if (n.style && /fixed|sticky/i.test(n.style.position)) n.style.position = '';
});
export function cleanHtml(html) {
  return DOMPurify.sanitize(String(html || ''), {
    USE_PROFILES: { html: true }, ADD_TAGS: ['iframe'], ADD_ATTR: ['target', 'allow', 'allowfullscreen', 'frameborder'],
    FORBID_TAGS: ['style', 'form', 'input', 'button', 'textarea', 'select', 'option', 'dialog', 'marquee'], FORBID_ATTR: ['id', 'name'],
  });
}
