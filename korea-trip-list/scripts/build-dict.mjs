// Build an English -> Korean place-name dictionary from Korea Tourism Organization open data
// (data.go.kr 15101753 English, 15101578 Korean; both "이용허락범위 제한 없음").
// The English and Korean databases are separate, so places are paired by coordinates and sound.
//
// Usage: DATA_GO_KR_KEY=... node scripts/build-dict.mjs [--types 76,78,79,82,75] [--max-pages N]
// Output: data/en-ko-dict.json  [{ en, ko, x, y, type, dist, how }]
import { writeFile, mkdir, readFile } from 'node:fs/promises';
import { soundCoverage } from '../public/hangul.js';

const KEY = process.env.DATA_GO_KR_KEY;
if (!KEY) { console.error('Set DATA_GO_KR_KEY (data.go.kr 일반 인증키, Decoding)'); process.exit(1); }
const arg = (name, dflt) => { const i = process.argv.indexOf(`--${name}`); return i > 0 ? process.argv[i + 1] : dflt; };
// 76 관광지, 78 문화시설, 79 쇼핑, 82 음식점, 75 레포츠, 77 교통. Lodging and events are left out.
const TYPES = arg('types', '76,78,79,82,75,77').split(',');
const MAX_PAGES = Number(arg('max-pages', 200));
const ROWS = 1000;
const CACHE = 'data/cache';

async function fetchPage(service, type, page) {
  const file = `${CACHE}/${service}-${type}-${page}.json`;
  try { return JSON.parse(await readFile(file, 'utf8')); } catch {}
  const u = new URL(`https://apis.data.go.kr/B551011/${service}/areaBasedList2`);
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
    if (attempt >= 3) throw new Error(`${service} type ${type} page ${page}: HTTP ${res.status} ${text.slice(0, 300)}`);
    await new Promise(r => setTimeout(r, 2000 * attempt));
  }
}

async function fetchAll(service, type) {
  const out = [];
  for (let page = 1; page <= MAX_PAGES; page++) {
    const body = await fetchPage(service, type, page);
    let items = body.items?.item || [];
    if (!Array.isArray(items)) items = [items];
    out.push(...items);
    if (out.length >= Number(body.totalCount) || !items.length) break;
  }
  return out
    .map(i => ({ id: i.contentid, type: String(i.contenttypeid || type), title: (i.title || '').trim(), addr: i.addr1 || '', x: Number(i.mapx), y: Number(i.mapy) }))
    .filter(i => i.title && i.x && i.y);
}

// Metres between two WGS84 points (good enough at city scale).
const dist = (a, b) => {
  const dy = (a.y - b.y) * 111_320, dx = (a.x - b.x) * 111_320 * Math.cos((a.y * Math.PI) / 180);
  return Math.round(Math.hypot(dx, dy));
};

// Grid of ~110 m cells so nearby Korean places are found without comparing every pair.
const cell = p => `${Math.floor(p.y * 1000)}:${Math.floor(p.x * 1000)}`;
function gridOf(items) {
  const g = new Map();
  for (const it of items) { const k = cell(it); if (!g.has(k)) g.set(k, []); g.get(k).push(it); }
  return g;
}
function near(grid, p, r = 2) {
  const cy = Math.floor(p.y * 1000), cx = Math.floor(p.x * 1000), out = [];
  for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) out.push(...(grid.get(`${cy + dy}:${cx + dx}`) || []));
  return out;
}

// Some English titles carry the Korean name: "Myeongdong Kyoja (명동교자)".
const hangulIn = t => (/\(([^)]*[가-힣][^)]*)\)/.exec(t) || [])[1]?.trim();
const cleanEn = t => t.replace(/\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();

function pair(en, grid) {
  const inline = hangulIn(en.title);
  const cands = near(grid, en).map(ko => ({ ko, d: dist(en, ko), cov: soundCoverage(cleanEn(en.title), ko.title) }));
  if (inline) {
    const same = cands.find(c => c.ko.title.replace(/\s/g, '') === inline.replace(/\s/g, ''));
    return { ko: inline, kx: same?.ko, d: same?.d ?? null, how: 'inline' };
  }
  // Same spot and sounds alike, or the only place of that type right there.
  const scored = cands
    .filter(c => c.d <= 250)
    .map(c => ({ ...c, s: c.cov * 2 + (c.ko.type === en.type ? 0.5 : 0) - c.d / 250 }))
    .sort((a, b) => b.s - a.s);
  const best = scored[0];
  if (!best) return null;
  const sameTypeNear = scored.filter(c => c.ko.type === en.type && c.d <= 40);
  if (best.cov >= 0.6 && best.d <= 250) return { ko: best.ko.title, kx: best.ko, d: best.d, how: 'sound' };
  if (sameTypeNear.length === 1 && sameTypeNear[0].d <= 15) return { ko: sameTypeNear[0].ko.title, kx: sameTypeNear[0].ko, d: sameTypeNear[0].d, how: 'spot' };
  return null;
}

await mkdir(CACHE, { recursive: true });
const dict = [], misses = [];
for (const type of TYPES) {
  const [en, ko] = [await fetchAll('EngService2', type), await fetchAll('KorService2', type)];
  // Korean places of every listed type, so a cafe filed as 쇼핑 in one DB and 음식점 in the other still pairs.
  console.log(`type ${type}: ${en.length} English, ${ko.length} Korean`);
  dict.push({ type, en, ko });
}
const allKo = dict.flatMap(d => d.ko);
const grid = gridOf(allKo);
const out = [];
for (const { en } of dict) {
  for (const e of en) {
    const p = pair(e, grid);
    if (p) out.push({ en: cleanEn(e.title), ko: p.ko, x: e.x, y: e.y, type: e.type, dist: p.d, how: p.how });
    else misses.push({ en: e.title, x: e.x, y: e.y, type: e.type });
  }
}
await mkdir('data', { recursive: true });
await writeFile('data/en-ko-dict.json', JSON.stringify(out));
await writeFile('data/en-ko-misses.json', JSON.stringify(misses));
const by = out.reduce((s, r) => (s[r.how] = (s[r.how] || 0) + 1, s), {});
console.log(`paired ${out.length} of ${out.length + misses.length}`, by);
