// Romanized Korean <-> Hangul helpers for matching English place names to Kakao's Korean names.
// Forward: Revised Romanization, syllable by syllable (no sound-change rules; compare loosely).
// Reverse: split a romanized word into syllables and rebuild Hangul candidates, best guesses first.

const INITIALS = ['g', 'kk', 'n', 'd', 'tt', 'r', 'm', 'b', 'pp', 's', 'ss', '', 'j', 'jj', 'ch', 'k', 't', 'p', 'h'];
const MEDIALS = ['a', 'ae', 'ya', 'yae', 'eo', 'e', 'yeo', 'ye', 'o', 'wa', 'wae', 'oe', 'yo', 'u', 'wo', 'we', 'wi', 'yu', 'eu', 'ui', 'i'];
const FINALS = ['', 'k', 'k', 'k', 'n', 'n', 'n', 't', 'l', 'k', 'm', 'l', 'l', 'l', 'p', 'l', 'm', 'p', 'p', 't', 't', 'ng', 't', 't', 'k', 't', 'p', 't'];

/** Hangul -> Revised Romanization (lowercase, other characters dropped). */
export function romanize(text) {
  let out = '';
  for (const ch of text || '') {
    const c = ch.charCodeAt(0) - 0xac00;
    if (c >= 0 && c < 11172) {
      out += INITIALS[Math.floor(c / 588)] + MEDIALS[Math.floor((c % 588) / 28)] + FINALS[c % 28];
    } else if (/[a-z0-9]/i.test(ch)) out += ch.toLowerCase();
  }
  return out;
}

// Loose form: spellings people actually use (Daelim/Daerim, Kyobo/Gyobo, Pusan/Busan) collapse together.
export function loose(s) {
  return (s || '').toLowerCase().replace(/[^a-z0-9]/g, '').replace(/(.)\1+/g, '$1')
    .replace(/ch/g, 'j').replace(/sh/g, 's').replace(/ee/g, 'i').replace(/oo/g, 'u')
    .replace(/eu/g, '').replace(/eo/g, 'o').replace(/u/g, 'o') // 월드 woldeu ~ world, 정식 jeongsik ~ Jungsik
    .replace(/l/g, 'r').replace(/k/g, 'g').replace(/t/g, 'd').replace(/p/g, 'b').replace(/(.)\1+/g, '$1');
}

/** 0..1 similarity of two strings by longest common subsequence over the longer length. */
export function similarity(a, b) {
  if (!a || !b) return 0;
  const m = a.length, n = b.length;
  let prev = new Array(n + 1).fill(0);
  for (let i = 1; i <= m; i++) {
    const cur = [0];
    for (let j = 1; j <= n; j++) cur[j] = a[i - 1] === b[j - 1] ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]);
    prev = cur;
  }
  return prev[n] / Math.max(m, n);
}

// --- reverse: romanized word -> Hangul guesses ---
// Initial consonant spellings, including common non-RR ones (k for ㄱ, l for ㄹ, sh for ㅅ).
const R_INITIAL = [
  ['kk', 1, 0], ['tt', 4, 0], ['pp', 8, 0], ['ss', 10, 0], ['jj', 13, 0], ['ch', 14, 0],
  ['g', 0, 0], ['k', 0, 0.3], ['k', 15, 0.4], ['n', 2, 0], ['d', 3, 0], ['t', 3, 0.5], ['t', 16, 0.2],
  ['r', 5, 0], ['l', 5, 0.1], ['m', 6, 0], ['b', 7, 0], ['p', 7, 0.5], ['p', 17, 0.2],
  ['sh', 9, 0.2], ['s', 9, 0], ['j', 12, 0], ['h', 18, 0], ['', 11, 1.5],
];
const R_MEDIAL = MEDIALS.map((m, i) => [m, i]).concat([['oo', 13], ['ee', 20], ['wo', 14], ['yeo', 6]]);
// Final consonants worth guessing: ㄱ ㄴ ㄹ ㅁ ㅂ ㅅ ㅇ.
const R_FINAL = [['', 0, 0], ['ng', 21, 0.3], ['k', 1, 0.3], ['g', 1, 0.4], ['n', 4, 0.3], ['l', 8, 0.3], ['m', 16, 0.3], ['p', 17, 0.4], ['b', 17, 0.6], ['t', 19, 0.6]];

const syl = (i, m, f) => String.fromCharCode(0xac00 + i * 588 + m * 28 + f);

/** Best Hangul guesses for one romanized word ("seomyeon" -> ["서면", ...]). */
export function toHangul(word, max = 3) {
  const w = (word || '').toLowerCase().replace(/[^a-z]/g, '');
  if (!w || w.length > 24) return [];
  // best[pos] = list of {text, cost}; keep a few per position.
  const best = Array.from({ length: w.length + 1 }, () => []);
  best[0] = [{ text: '', cost: 0 }];
  for (let pos = 0; pos < w.length; pos++) {
    if (!best[pos].length) continue;
    for (const [ri, ii, ic] of R_INITIAL) {
      if (!w.startsWith(ri, pos)) continue;
      const p1 = pos + ri.length;
      for (const [rm, mi] of R_MEDIAL) {
        if (!w.startsWith(rm, p1)) continue;
        const p2 = p1 + rm.length;
        for (const [rf, fi, fc] of R_FINAL) {
          if (!w.startsWith(rf, p2)) continue;
          const end = p2 + rf.length;
          // A vowel-initial syllable after the first one usually means the split was wrong.
          const cost = 1 + (pos === 0 && ii === 11 ? 0.2 : ic) + fc;
          for (const prev of best[pos]) best[end].push({ text: prev.text + syl(ii, mi, fi), cost: prev.cost + cost });
        }
      }
    }
    for (let e = pos + 1; e <= w.length; e++) {
      if (best[e].length > 6) best[e] = best[e].sort((a, b) => a.cost - b.cost).slice(0, 6);
    }
  }
  const seen = new Set();
  return best[w.length].sort((a, b) => a.cost - b.cost).filter(x => !seen.has(x.text) && seen.add(x.text)).slice(0, max).map(x => x.text);
}

// English words in place names, in the Korean Kakao uses. Attached ones join the word before (서울 + 숲 = 서울숲).
const EN_KO = {
  palace: ['궁', true], temple: ['사', true], market: ['시장', true], 'fish market': ['시장', true], beach: ['해수욕장', true],
  park: ['공원', true], 'national park': ['국립공원', true], village: ['마을', true], 'hanok village': ['한옥마을', true],
  'culture village': ['문화마을', true], 'mural village': ['벽화마을', true], island: ['도', true], forest: ['숲', true],
  tower: ['타워', true], station: ['역', true], stream: ['천', true], bridge: ['대교', true], fountain: ['분수', false],
  fortress: ['', true], waterfall: ['폭포', true], cave: ['굴', true], gate: ['문', true], mountain: ['산', true],
  museum: ['박물관', false], 'art museum': ['미술관', false], 'museum of art': ['미술관', false], library: ['도서관', false],
  'department store': ['백화점', false], 'traditional market': ['시장', true], street: ['거리', false], gil: ['길', true],
  'hangang park': ['한강공원', true], hangang: ['한강', false], airport: ['공항', true], cafe: ['', false], coffee: ['', false],
  restaurant: ['', false], 'main': ['본점', false], branch: ['점', true],
};
const EN_KEYS = Object.keys(EN_KO).sort((a, b) => b.length - a.length);

/**
 * Korean search queries for an English name, best guess first:
 * "Seomyeon Market" -> ["서면시장", ...], "Garosu-gil" -> ["가로수길", ...].
 */
export function koreanQueries(name, max = 2) {
  let rest = ` ${(name || '').toLowerCase().replace(/[-']/g, ' ').replace(/[^a-z0-9 ]/g, ' ')} `;
  // Mark known English words, keep the order of words.
  const parts = [];
  const tokens = rest.trim().split(/\s+/);
  for (let i = 0; i < tokens.length;) {
    const key = EN_KEYS.find(k => tokens.slice(i, i + k.split(' ').length).join(' ') === k);
    if (key) { parts.push({ ko: EN_KO[key][0], attach: EN_KO[key][1] }); i += key.split(' ').length; }
    else { parts.push({ word: tokens[i] }); i++; }
  }
  // Each romanized word gets up to 2 guesses; combine the first guesses, then vary one word at a time.
  const guesses = parts.map(p => (p.word ? (/^\d+$/.test(p.word) ? [p.word] : toHangul(p.word, 2)) : [p.ko]));
  if (guesses.some(g => !g.length)) return []; // an English word we cannot read (e.g. "Moonlight"): give up
  const build = pick => {
    let s = '';
    parts.forEach((p, i) => {
      const w = guesses[i][pick[i]] ?? guesses[i][0];
      if (!w || (p.ko !== undefined && s.endsWith(w))) return; // Gyeongbokgung Palace: 궁 is already there
      s += (p.attach || p.word || !s ? '' : ' ') + w;
    });
    return s.trim();
  };
  const out = [build(parts.map(() => 0))];
  parts.forEach((p, i) => { if (guesses[i].length > 1) out.push(build(parts.map((_, j) => (j === i ? 1 : 0)))); });
  return [...new Set(out)].filter(q => q.length >= 2).slice(0, max);
}

/** The romanized-Korean part of an English name, loosened: "Seomyeon Market" -> loose("seomyeon"). */
export function romanCore(name) {
  let t = ` ${(name || '').toLowerCase().replace(/[-']/g, ' ').replace(/[^a-z0-9 ]/g, ' ')} `;
  for (const k of EN_KEYS) t = t.replace(new RegExp(` ${k} `, 'g'), ' ');
  return loose(t);
}

/**
 * How well a Korean place name sounds like the English name (0..1): the best-matching stretch of the
 * place name, lowered when the place name is much longer (화성 is not 화성융릉과건릉).
 */
export function soundCoverage(name, placeName) {
  const core = romanCore(name);
  if (core.length < 3) return 0;
  const place = loose(romanize(placeName));
  if (!place) return 0;
  const win = Math.ceil(core.length * 1.3);
  let best = 0;
  for (let start = 0; start <= Math.max(0, place.length - core.length); start++) {
    best = Math.max(best, lcs(core, place.slice(start, start + win)));
    if (best === core.length) break;
  }
  return (best / core.length) * Math.pow(core.length / Math.max(core.length, place.length), 0.25);
}

function lcs(a, b) {
  let prev = new Array(b.length + 1).fill(0);
  for (let i = 1; i <= a.length; i++) {
    const cur = [0];
    for (let j = 1; j <= b.length; j++) cur[j] = a[i - 1] === b[j - 1] ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]);
    prev = cur;
  }
  return prev[b.length];
}
