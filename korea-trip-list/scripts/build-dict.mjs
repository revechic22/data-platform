// Build an English -> Korean place-name dictionary from Korea Tourism Organization open data
// (data.go.kr 15101753 영문 관광정보, "이용허락범위 제한 없음").
// Almost every English title already carries the Korean name: "Gyeongbokgung Palace (경복궁)",
// so the dictionary is read straight from the English database. Titles without Korean are listed as misses.
//
// Usage: DATA_GO_KR_KEY=... node scripts/build-dict.mjs [--types 76,78,79,82,75,80] [--max-pages N]
// Output: src/data/en-ko-dict.json  { places: [[en, ko, x, y, type]] }
//         data/en-ko-misses.json
import { writeFile, mkdir, readFile } from 'node:fs/promises';
import { splitTitle } from '../public/dict.js';

const KEY = process.env.DATA_GO_KR_KEY;
if (!KEY) { console.error('Set DATA_GO_KR_KEY (data.go.kr 일반 인증키, Decoding)'); process.exit(1); }
const arg = (name, dflt) => { const i = process.argv.indexOf(`--${name}`); return i > 0 ? process.argv[i + 1] : dflt; };
// 76 관광지, 78 문화시설, 79 쇼핑, 82 음식점, 75 레포츠, 80 숙박. Festivals (85) are events, not places.
const TYPES = arg('types', '76,78,79,82,75,80').split(',');
const MAX_PAGES = Number(arg('max-pages', 200));
const ROWS = 1000;
const CACHE = 'data/cache';

async function fetchPage(type, page) {
  const file = `${CACHE}/EngService2-${type}-${page}.json`;
  try { return JSON.parse(await readFile(file, 'utf8')); } catch {}
  const u = new URL('https://apis.data.go.kr/B551011/EngService2/areaBasedList2');
  Object.entries({ serviceKey: KEY, MobileOS: 'ETC', MobileApp: 'KoreaTripList', _type: 'json', numOfRows: ROWS, pageNo: page, contentTypeId: type, arrange: 'A' })
    .forEach(([k, v]) => u.searchParams.set(k, v));
  for (let attempt = 1; ; attempt++) {
    const res = await fetch(u);
    const text = await res.text();
    let data;
    try { data = JSON.parse(text); } catch { data = null; }
    const body = data?.response?.body;
    if (res.ok && body) {
      await writeFile(file, JSON.stringify(body));
      return body;
    }
    if (attempt >= 3) throw new Error(`type ${type} page ${page}: HTTP ${res.status} ${text.slice(0, 300)}`);
    await new Promise(r => setTimeout(r, 2000 * attempt));
  }
}

async function fetchAll(type) {
  const out = [];
  for (let page = 1; page <= MAX_PAGES; page++) {
    const body = await fetchPage(type, page);
    let items = body.items?.item || [];
    if (!Array.isArray(items)) items = [items];
    out.push(...items);
    if (out.length >= Number(body.totalCount) || !items.length) break;
  }
  return out;
}

await mkdir(CACHE, { recursive: true });
const places = [], misses = [], seen = new Set();
for (const type of TYPES) {
  const items = await fetchAll(type);
  let ok = 0;
  for (const i of items) {
    const t = splitTitle(i.title || '');
    if (!t) { misses.push({ title: i.title, type }); continue; }
    const x = Number(Number(i.mapx).toFixed(5)), y = Number(Number(i.mapy).toFixed(5));
    // The same shop can be listed under two types; keep one row per name and spot.
    const id = `${t.en}|${t.ko}|${x.toFixed(3)}|${y.toFixed(3)}`;
    if (!seen.has(id)) { seen.add(id); places.push([t.en, t.ko, x, y, Number(type)]); }
    ok++;
  }
  console.log(`type ${type}: ${items.length} titles, ${ok} with Korean`);
}
await mkdir('src/data', { recursive: true });
await mkdir('data', { recursive: true });
await writeFile('src/data/en-ko-dict.json', JSON.stringify({ places }));
await writeFile('data/en-ko-misses.json', JSON.stringify(misses, null, 1));
console.log(`places ${places.length}, misses ${misses.length}`);
