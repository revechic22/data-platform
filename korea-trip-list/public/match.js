// Pure helpers shared by the Worker and tests: parse input, score Kakao results.
import { soundCoverage } from './hangul.js';
import { koQuery, metres } from './dict.js';

/** Minimal RFC 4180 CSV parser (handles quotes, commas and newlines in fields). */
export function parseCsv(text) {
  const rows = [];
  let row = [], field = '', inQuotes = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (inQuotes) {
      if (c === '"') {
        if (text[i + 1] === '"') { field += '"'; i++; } else inQuotes = false;
      } else field += c;
    } else if (c === '"') inQuotes = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n' || c === '\r') {
      if (c === '\r' && text[i + 1] === '\n') i++;
      row.push(field); rows.push(row); row = []; field = '';
    } else field += c;
  }
  if (field !== '' || row.length) { row.push(field); rows.push(row); }
  return rows.filter(r => r.some(v => v.trim() !== ''));
}

/** Extract a place name from a Google Maps URL, or null. Short links (maps.app.goo.gl) cannot be read offline. */
export function nameFromGoogleUrl(url) {
  const m = /\/maps\/(?:place|search)\/([^/@?]+)/.exec(url || '');
  if (!m) return null;
  try {
    const name = decodeURIComponent(m[1].replace(/\+/g, ' ')).trim();
    return name && !/^-?\d+(\.\d+)?,\s*-?\d+(\.\d+)?$/.test(name) ? name : null;
  } catch { return null; }
}

/**
 * Turn a Google Takeout "Saved" CSV (Title, Note, URL[, Tags, Comment]) or pasted lines
 * into [{name, note}] items.
 */
export function parseInput(text) {
  const trimmed = (text || '').replace(/^﻿/, '').trim();
  if (!trimmed) return [];
  const firstLine = trimmed.split(/\r?\n/, 1)[0].toLowerCase();
  if (firstLine.includes('title') && firstLine.includes('url')) {
    const rows = parseCsv(trimmed);
    const head = rows[0].map(h => h.trim().toLowerCase());
    const ti = head.indexOf('title'), ni = head.indexOf('note'), ui = head.indexOf('url');
    return dedupe(rows.slice(1).map(r => ({
      name: (r[ti] || '').trim() || nameFromGoogleUrl(r[ui]) || '',
      note: ni >= 0 ? (r[ni] || '').trim() : '',
    })).filter(x => x.name));
  }
  return dedupe(trimmed.split(/\r?\n/).map(l => l.trim()).filter(Boolean).map(line => {
    if (/^https?:\/\//i.test(line)) return { name: nameFromGoogleUrl(line) || '', note: '', url: line };
    return { name: line, note: '' };
  }).filter(x => x.name || x.url));
}

function dedupe(items) {
  const seen = new Set();
  return items.filter(x => {
    const k = (x.name || x.url).toLowerCase();
    if (seen.has(k)) return false;
    seen.add(k); return true;
  });
}

// English area words travellers use -> strings that appear in Kakao addresses.
export const AREA_HINTS = {
  hongdae: ['마포구'], hapjeong: ['마포구'], yeonnam: ['마포구'], mangwon: ['마포구'], sinchon: ['서대문구', '마포구'],
  myeongdong: ['중구'], euljiro: ['중구'], namdaemun: ['중구'], dongdaemun: ['중구', '종로구'], 'n seoul tower': ['용산구'],
  anguk: ['종로구'], insadong: ['종로구'], bukchon: ['종로구'], ikseondong: ['종로구'], jongno: ['종로구'], gwanghwamun: ['종로구'], samcheong: ['종로구'],
  itaewon: ['용산구'], hannam: ['용산구'], yongsan: ['용산구'],
  seongsu: ['성동구'], gangnam: ['강남구'], sinsa: ['강남구'], apgujeong: ['강남구'], cheongdam: ['강남구'], garosu: ['강남구'],
  dosan: ['강남구'], dohwa: ['마포구'], mapo: ['마포구'], samseong: ['강남구'], yeonhui: ['서대문구'], euljiro3ga: ['중구'],
  jamsil: ['송파구'], lotte: ['송파구'], yeouido: ['영등포구'], mullae: ['영등포구'],
  haeundae: ['해운대구'], gwangalli: ['수영구'], seomyeon: ['부산진구'], nampo: ['중구'], gamcheon: ['사하구'], busan: ['부산'],
  jeju: ['제주'], seogwipo: ['서귀포'], gyeongju: ['경주'], jeonju: ['전주'], incheon: ['인천'], sokcho: ['속초'],
};

export function areaHints(text) {
  const t = (text || '').toLowerCase();
  const out = new Set();
  for (const [k, v] of Object.entries(AREA_HINTS)) if (t.includes(k)) v.forEach(x => out.add(x));
  return [...out];
}

// Words Google titles add that Kakao's index usually lacks.
const GENERIC = /\b(shopping street|flagship( store)?|store|station|branch|main|company|haus|cafe|restaurant|shop)\b/gi;

/**
 * Simpler queries to try, in order, when Kakao finds nothing for the full name:
 * drop generic words, then area words (kept as ranking hints), then keep the first two words.
 */
export function fallbackQueries(name) {
  const tidy = s => s.replace(/\s+/g, ' ').trim();
  const q1 = tidy((name || '').replace(GENERIC, ' '));
  const areaWords = new RegExp(`\\b(${Object.keys(AREA_HINTS).map(k => k.replace(/ /g, '\\s')).join('|')})(-dong)?\\b`, 'gi');
  const q2 = tidy(q1.replace(areaWords, ' '));
  const q3 = q2.split(' ').slice(0, 2).join(' ');
  const out = [];
  for (const q of [q1, q2, q3]) if (q.length >= 2 && q.toLowerCase() !== (name || '').trim().toLowerCase() && !out.includes(q)) out.push(q);
  return out;
}

const SIGHT_WORDS = /\b(palace|temple|market|beach|park|village|tower|museum|forest|island|square|stream|world|mountain|falls|fortress|shrine|gate)\b/i;
// Kakao files sights under 여행 > 관광,명소 (code AT4, or blank for some); markets under 시장.
export const wantsSight = name => SIGHT_WORDS.test(name || '');
export const isSight = (d, name = '') =>
  d.category_group_code === 'AT4' || /^여행 > 관광,명소/.test(d.category_name || '') ||
  (/\bmarket\b/i.test(name) && /시장/.test(d.category_name || ''));

/** For "Jagalchi Fish Market": the name without its sight words, to search again when no sight came back. */
export function sightCoreQuery(name) {
  const core = (name || '').replace(new RegExp(SIGHT_WORDS.source, 'gi'), ' ').replace(/\b(fish|national|hanok)\b/gi, ' ').replace(/\s+/g, ' ').trim();
  return core.length >= 3 && !/^(seoul|busan|jeju|korea)$/i.test(core) ? core : null;
}

const norm = s => (s || '').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');

/**
 * Rank Kakao keyword-search documents for one item.
 * Returns { best, candidates, confidence: 'high'|'check'|'none' }.
 */
export function rankCandidates(item, docs) {
  if (!docs || !docs.length) return { best: null, candidates: [], confidence: 'none' };
  const hints = areaHints(`${item.name} ${item.note || ''}`);
  const q = norm(item.name);
  const sightWanted = wantsSight(item.name);
  const scored = docs.map((d, i) => {
    let s = 10 - (d._rank ?? i) * 2; // Kakao's own order matters most (per search when results were merged)
    const addr = `${d.road_address_name || ''} ${d.address_name || ''}`;
    if (hints.length) s += hints.some(h => addr.includes(h)) ? 6 : -6;
    const pn = norm(d.place_name);
    if (q && pn && (pn.includes(q) || q.includes(pn))) s += 8; // Latin brand names or Korean input
    // "Seoul Forest", "Jagalchi Fish Market": a sight was meant, not a shop or restaurant named after it.
    if (sightWanted && isSight(d, item.name)) s += 5;
    // "Daelim Changgo" sounds like 대림창고: the strongest sign that an English name means this place.
    const cov = soundCoverage(item.name, d.place_name);
    if (cov >= 0.75) s += Math.round(6 * cov);
    // Korea Tourism Organization's own English name for this place (see dict.js).
    const hint = hintFor(d, item.hints);
    if (hint) s += hint.strong ? (hint.named ? 8 : 0) + (hint.near ? 6 : 0) : (hint.named && hint.near ? 6 : 0);
    // 불국사 over 불국사 다보탑: the place itself beats a spot inside it.
    if (pn.length >= 2 && docs.some(o => o !== d && norm(o.place_name).length > pn.length && norm(o.place_name).startsWith(pn))) s += 3;
    return { d, s, cov, hint };
  }).sort((a, b) => b.s - a.s);
  const [top, second] = scored;
  const clear = !second || top.s - second.s >= 6;
  // e.g. 경복궁 followed by 경복궁 주차장, 경복궁 매표소: the rest are parts of the top place.
  const topName = norm(top.d.place_name);
  // Same name elsewhere (서면시장 in 부산 and in 경주) is not a part: it is a second candidate.
  const district = d => (d.address_name || '').split(' ').slice(0, 2).join(' ');
  const isPartOfTop = x => { const n = norm(x.d.place_name); return n !== topName && n.includes(topName) && district(x.d) === district(top.d); };
  const partsOfTop = topName.length >= 2 && scored.slice(1).every(isPartOfTop);
  // Sounds right and no other result sounds as right (unless it is the same place's part or a hinted branch won clearly).
  const soundsRight = top.cov >= 0.85 && !scored.slice(1).some(x => x.cov >= 0.85 && !isPartOfTop(x));
  // KTO lists this English name for a place of the same Korean name at the same spot.
  const dictConfirmed = top.hint?.strong && top.hint.named && top.hint.near && !scored.slice(1).some(x => x.hint?.strong && x.hint.named && x.hint.near && !isPartOfTop(x));
  let confidence = docs.length === 1 || clear || partsOfTop || soundsRight || dictConfirmed ? 'high' : 'check';
  // A shortened retry query (or a loose dictionary hint) can return one unrelated place; only trust it with some evidence.
  if ((item.viaFallback || top.d._loose) && confidence === 'high') {
    const addr = `${top.d.road_address_name || ''} ${top.d.address_name || ''}`;
    const evidence = (hints.length && hints.some(h => addr.includes(h))) || (sightWanted && isSight(top.d, item.name)) || top.cov >= 0.85 || dictConfirmed;
    if (!evidence) confidence = 'check';
  }
  return { best: toPlace(top.d), candidates: scored.slice(0, 3).map(x => toPlace(x.d)), confidence };
}

/**
 * Does this Kakao result look like one of the dictionary hints? strong: the hint is the same English name
 * (or all its words); named: same Korean name; near: within 1 km of KTO's coordinates.
 */
function hintFor(d, hints) {
  if (!hints?.length) return null;
  const pn = norm(d.place_name);
  let best = null;
  for (const h of hints) {
    const kn = norm(koQuery(h.ko));
    const named = !!pn && !!kn && (pn === kn || (kn.length >= 2 && pn.length >= 2 && (pn.includes(kn) || kn.includes(pn))));
    const near = d.x && d.y ? metres(Number(d.x), Number(d.y), h.x, h.y) <= 1000 : false;
    const r = { strong: h.how !== 'loose', named, near };
    const rank = x => (x.strong ? 4 : 0) + (x.named ? 2 : 0) + (x.near ? 1 : 0);
    if (!best || rank(r) > rank(best)) best = r;
  }
  return best.named || best.near ? best : null;
}

export function toPlace(d) {
  // District (구/시) narrows Naver's text search without risking zero results from a full address.
  const district = (d.address_name || '').split(' ').slice(0, 2).join(' ');
  return {
    id: d.id,
    name: d.place_name,
    address: d.road_address_name || d.address_name,
    category: (d.category_name || '').split('>').pop().trim(),
    kakaoUrl: `https://place.map.kakao.com/${d.id}`,
    naverUrl: `https://map.naver.com/p/search/${encodeURIComponent(`${district} ${d.place_name}`.trim())}`,
  };
}

/**
 * Places in one list are usually in the same few regions. For results still to be checked, prefer a
 * candidate in a region where the list's confident results are (봉은사 in 서울, not the one in 원주).
 */
export function applyListRegion(results) {
  const sido = p => (p?.address || '').split(' ')[0];
  const counts = {};
  let total = 0;
  for (const r of results) if (r.confidence === 'high') { counts[sido(r.best)] = (counts[sido(r.best)] || 0) + 1; total++; }
  if (total < 3) return results;
  const share = p => (counts[sido(p)] || 0) / total;
  return results.map(r => {
    if (r.confidence !== 'check' || share(r.best) >= 0.2) return r;
    const better = r.candidates.find(c => share(c) >= 0.3);
    return better ? { ...r, best: better, candidates: [better, ...r.candidates.filter(c => c !== better)] } : r;
  });
}
