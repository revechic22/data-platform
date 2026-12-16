// Pure helpers shared by the Worker and tests: parse input, score Kakao results.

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

const norm = s => (s || '').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');

/**
 * Rank Kakao keyword-search documents for one item.
 * Returns { best, candidates, confidence: 'high'|'check'|'none' }.
 */
export function rankCandidates(item, docs) {
  if (!docs || !docs.length) return { best: null, candidates: [], confidence: 'none' };
  const hints = areaHints(`${item.name} ${item.note || ''}`);
  const q = norm(item.name);
  const scored = docs.map((d, i) => {
    let s = 10 - i * 2; // Kakao's own order matters most
    const addr = `${d.road_address_name || ''} ${d.address_name || ''}`;
    if (hints.length) s += hints.some(h => addr.includes(h)) ? 6 : -6;
    const pn = norm(d.place_name);
    if (q && pn && (pn.includes(q) || q.includes(pn))) s += 8; // Latin brand names or Korean input
    return { d, s };
  }).sort((a, b) => b.s - a.s);
  const [top, second] = scored;
  const clear = !second || top.s - second.s >= 6;
  const confidence = docs.length === 1 || clear ? 'high' : 'check';
  return { best: toPlace(top.d), candidates: scored.slice(0, 3).map(x => toPlace(x.d)), confidence };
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
