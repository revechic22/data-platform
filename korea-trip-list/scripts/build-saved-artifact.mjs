// Build one self-contained HTML file of public/saved.html (parser inlined) for a phone test link.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
const html = readFileSync(new URL('../public/saved.html', import.meta.url), 'utf8');
const lib = readFileSync(new URL('../public/saved-parse.js', import.meta.url), 'utf8').replace(/^export /gm, '');
const importLine = /^import \{[^}]+\} from '\/saved-parse\.js';$/m;
if (!importLine.test(html)) throw new Error('import line not found');
const search = '<meta name="claude:search" content="휴대폰용 도구: 네이버지도·카카오맵 저장 목록에서 복사한 글을 붙여넣으면 장소 이름과 주소를 뽑아 표로 만들고, 질문과 함께 복사해 Claude나 ChatGPT에 붙여넣게 해 줍니다. 큰 버튼의 3단계 화면입니다.">';
const out = html.replace(importLine, () => lib).replace('</title>', '</title>\n' + search);
mkdirSync(new URL('../dist/', import.meta.url), { recursive: true });
writeFileSync(new URL('../dist/saved-artifact.html', import.meta.url), out);
console.log('dist/saved-artifact.html', out.length, 'bytes');
