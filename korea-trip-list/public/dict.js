// English -> Korean place-name dictionary helpers, shared by the builder script, the Worker and tests.
// Data source: Korea Tourism Organization English tourism info (data.go.kr 15101753).
// Stored form: { places: [[en, ko, x, y, type]] }. Indexes are built in memory by makeIndex().

const HANGUL = /[가-힣]/;
const LATIN = /[A-Za-z]/;

/**
 * Split a KTO English title into its English and Korean names.
 * "Gyeongbokgung Palace (경복궁)" -> { en: 'Gyeongbokgung Palace', ko: '경복궁' }
 * "Andong Gaemoksa Temple (개목사(안동))" -> ko '개목사(안동)'; "추암조각공원 (Chuam Sculpture Park)" is swapped.
 */
export function splitTitle(title) {
  const t = (title || '').trim();
  const close = t.slice(-1), open = { ')': '(', ']': '[' }[close];
  if (!open) return null;
  let depth = 0, start = -1;
  for (let i = t.length - 1; i >= 0; i--) {
    if (t[i] === close) depth++;
    else if (t[i] === open && --depth === 0) { start = i; break; }
  }
  if (start <= 0) return null;
  const inner = t.slice(start + 1, -1).trim(), outer = t.slice(0, start).trim();
  if (HANGUL.test(inner) && LATIN.test(outer)) return { en: tidyEn(outer), ko: inner };
  if (HANGUL.test(outer) && LATIN.test(inner) && !HANGUL.test(inner)) return { en: tidyEn(inner), ko: outer };
  return null;
}
const tidyEn = s => s.replace(/\[[^\]]*\]/g, ' ').replace(/\s+/g, ' ').trim();

/** "창덕궁과 후원 [유네스코 세계유산]" -> "창덕궁과 후원"; "조계사(서울)" -> "조계사": a name Kakao can search. */
export const koQuery = ko => (ko || '').replace(/\[[^\]]*\]/g, ' ').replace(/\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();

const norm = s => (s || '').toLowerCase().normalize('NFKD').replace(/[^a-z0-9]/g, '');
const words = s => (s || '').toLowerCase().normalize('NFKD').replace(/[^a-z0-9\s-]/g, ' ').split(/[\s-]+/).filter(Boolean);

// Words that describe the kind of place or where it is, not which place: they may differ between
// Google and KTO ("Seongsan Ilchulbong" vs "Seongsan Ilchulbong Tuff Cone", "Busan Gamcheon Culture Village").
const SOFT = new Set(`the of and in at a an
mountain mt peak palace temple shrine park national provincial beach falls waterfall cave lava tube tuff cone
village culture cultural market street road path trail gil museum art history historic historical site royal
residence tomb tombs complex fortress island observatory branch store shop shopping flagship official cafe coffee
restaurant bakery hall center centre square plaza garden memorial korea korean station terminal
seoul busan jeju incheon gyeongju suwon daegu daejeon gwangju ulsan jeonju sokcho gangneung andong yeosu
tongyeong seogwipo pohang chuncheon gyeonggi gangwon traditional ancient`.split(/\s+/));

const distinct = s => words(s).filter(w => !SOFT.has(w));

// Soft words that still must not contradict: "Haeundae Market" is not "Haeundae Beach",
// and "Lotte Mart Seoul Station" is not "Lotte Mart Busan Branch".
const CITY = new Set(`seoul busan jeju incheon gyeongju suwon daegu daejeon gwangju ulsan jeonju sokcho gangneung andong yeosu
tongyeong seogwipo pohang chuncheon`.split(/\s+/));
const KIND = {
  mountain: 'mountain', mt: 'mountain', peak: 'mountain', palace: 'palace', temple: 'temple', shrine: 'shrine',
  park: 'park', beach: 'beach', falls: 'falls', waterfall: 'falls', cave: 'cave', village: 'village', market: 'market',
  street: 'street', road: 'street', path: 'street', trail: 'street', gil: 'street', museum: 'museum', tomb: 'tomb',
  tombs: 'tomb', fortress: 'fortress', island: 'island', observatory: 'observatory', tower: 'tower', station: 'station',
  hall: 'hall', center: 'center', centre: 'center', square: 'square', plaza: 'square', garden: 'garden',
  cafe: 'cafe', coffee: 'cafe', bakery: 'bakery', restaurant: 'restaurant',
};
const setOf = (ws, f) => new Set(ws.map(f).filter(Boolean));
const disjoint = (a, b) => a.size && b.size && ![...a].some(x => b.has(x));

/** Build lookup indexes once per dictionary. */
export function makeIndex(dict) {
  const exact = new Map(), byWord = new Map();
  dict.places.forEach(([en], i) => {
    const k = norm(en);
    if (!exact.has(k)) exact.set(k, []);
    exact.get(k).push(i);
    for (const w of new Set(distinct(en))) {
      if (w.length < 3) continue;
      if (!byWord.has(w)) byWord.set(w, []);
      byWord.get(w).push(i);
    }
  });
  return { places: dict.places, exact, byWord };
}

/**
 * Korean candidates for an English place name: [{ en, ko, x, y, type, how }], best first, at most `max`.
 * 'exact': same name. 'words': every distinctive word of the query is in the KTO name (or starts one of
 * its words: Cheonjiyeon -> Cheonjiyeonpokpo), ranked by how few extra distinctive words the KTO name has;
 * 'loose' when it has any.
 * These are hints for the Kakao search, not answers: Kakao still has to find the place.
 */
export function lookup(index, name, max = 3) {
  const row = (i, how) => { const [en, ko, x, y, type] = index.places[i]; return { en, ko, x, y, type, how }; };
  const ex = index.exact.get(norm(name));
  if (ex) return ex.slice(0, max).map(i => row(i, 'exact'));
  const q = [...new Set(distinct(name))].filter(w => w.length >= 3);
  if (!q.length || q.join('').length < 5) return [];
  // Start from the rarest query word.
  const lists = q.map(w => [...(index.byWord.get(w) || []), ...prefixList(index, w)]);
  if (lists.some(l => !l.length)) return [];
  const pool = lists.reduce((a, b) => (a.length <= b.length ? a : b));
  const qw = words(name), qCity = setOf(qw, w => CITY.has(w) && w), qKind = setOf(qw, w => KIND[w]);
  const scored = [];
  for (const i of pool) {
    const all = words(index.places[i][0]);
    if (disjoint(qCity, setOf(all, w => CITY.has(w) && w))) continue;
    const pw = distinct(index.places[i][0]);
    if (!q.every(w => pw.some(p => p === w || (w.length >= 5 && p.startsWith(w))))) continue;
    const extra = pw.filter(p => !q.some(w => p === w || p.startsWith(w))).length + (disjoint(qKind, setOf(all, w => KIND[w])) ? 1 : 0);
    const softShared = words(index.places[i][0]).filter(p => SOFT.has(p) && words(name).includes(p)).length;
    scored.push({ i, s: extra * 2 - softShared, extra });
  }
  scored.sort((a, b) => a.s - b.s);
  const bestS = scored[0]?.s;
  // Keep only the closest names: "Gamcheon Culture Village" should not bring "Gamcheon Gift Shop".
  // 'loose': the KTO name adds a word the query lacks ("Cheonjiyeon Leisure" for "Cheonjiyeon Waterfall").
  return scored.filter(x => x.s <= bestS + 1).slice(0, max).map(x => row(x.i, x.extra ? 'loose' : 'words'));
}

function prefixList(index, w) {
  if (w.length < 5) return [];
  const out = [];
  for (const [k, v] of index.byWord) if (k !== w && k.startsWith(w)) out.push(...v);
  return out;
}

/** Metres between two WGS84 points (good enough at city scale). */
export function metres(x1, y1, x2, y2) {
  const dy = (y1 - y2) * 111_320, dx = (x1 - x2) * 111_320 * Math.cos((y1 * Math.PI) / 180);
  return Math.round(Math.hypot(dx, dy));
}
