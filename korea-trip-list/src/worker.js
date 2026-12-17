// Cloudflare Worker: serves the static app, matches places via Kakao Local, and counts affiliate clicks.
import { rankCandidates, applyListRegion, fallbackQueries, wantsSight, isSight, sightCoreQuery } from '../public/match.js';
import { koreanQueries } from '../public/hangul.js';
import { makeIndex, lookup, koQuery } from '../public/dict.js';
import dictData from './data/en-ko-dict.json' with { type: 'json' };

// English -> Korean names from Korea Tourism Organization open data (scripts/build-dict.mjs).
let dictIndex;
const dict = () => (dictIndex ||= makeIndex(dictData));

const MAX_ITEMS = 80;
const CONCURRENCY = 5;

// Affiliate destinations. Replace with real tracking links after joining each program.
const GO_LINKS = {
  esim: 'https://www.airalo.com/south-korea-esim',
};

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/match' && request.method === 'POST') return handleMatch(request, env);
    if (url.pathname.startsWith('/go/')) return handleGo(url, env);
    return env.ASSETS.fetch(request);
  },
};

async function handleMatch(request, env) {
  let body;
  try { body = await request.json(); } catch { return json({ error: 'bad_json' }, 400); }
  const items = Array.isArray(body.items) ? body.items.slice(0, MAX_ITEMS) : [];
  const clean = items
    .map(x => ({ name: String(x.name || '').slice(0, 120), note: String(x.note || '').slice(0, 200) }))
    .filter(x => x.name);
  let results;
  try {
    results = await mapLimit(clean, CONCURRENCY, async item => {
      const hints = env.NO_DICT || /[가-힣]/.test(item.name) ? [] : lookup(dict(), item.name);
      const firm = hints.filter(h => h.how !== 'loose');
      // Only firm hints (same English name or all its words) count as evidence when ranking.
      item = { ...item, hints: firm };
      let docs = await kakaoKeyword(item.name, env);
      // Search KTO's Korean name too: Kakao finds Korean names far more reliably than English ones.
      if (firm.length) docs = await withKorean(docs, firm, env);
      let viaFallback = false;
      for (const q of docs.length ? [] : fallbackQueries(item.name)) {
        docs = await kakaoKeyword(q, env);
        if (docs.length) { viaFallback = true; break; }
      }
      const core = wantsSight(item.name) && !docs.some(d => isSight(d, item.name)) && sightCoreQuery(item.name);
      if (core) {
        const more = await kakaoKeyword(core, env);
        if (more.some(d => isSight(d, item.name))) docs = more;
      }
      let ranked = rankCandidates({ ...item, viaFallback }, docs);
      if (ranked.confidence !== 'high' && hints.length > firm.length) {
        // Loose hints ("Cheong Wa Dae Chilgung Shrine" for "Cheong Wa Dae") only add candidates, after the others.
        docs = await withKorean(docs, hints.filter(h => h.how === 'loose'), env, true);
        ranked = rankCandidates({ ...item, viaFallback }, docs);
      }
      if (ranked.confidence !== 'high') {
        // Ask Kakao again in Korean: "Seomyeon Market" -> 서면시장. Korean hits go first.
        const ko = [];
        for (const q of koreanQueries(item.name, 2)) ko.push(...(await kakaoKeyword(q, env)).map((d, i) => ({ ...d, _rank: i + 1 })));
        if (ko.length) {
          const seen = new Set();
          const merged = [...ko, ...docs.map((d, i) => ({ ...d, _rank: i }))]
            .filter(d => !seen.has(d.id) && seen.add(d.id)).slice(0, 10);
          ranked = rankCandidates({ ...item, viaFallback: viaFallback && !ko.length }, merged);
        }
      }
      const { hints: _h, ...input } = item;
      return { input, ...ranked };
    });
  } catch (e) {
    // A failed search must not look like "place not found".
    console.error('kakao search failed', e.message);
    return json({ error: 'search_unavailable' }, 502);
  }
  results = applyListRegion(results);
  const stats = results.reduce((s, r) => (s[r.confidence]++, s), { high: 0, check: 0, none: 0 });
  count(env, 'match', [stats.high, stats.check, stats.none]);
  return json({ results, stats });
}

/** Kakao results for the hints' Korean names, put before (or after) the English-search results, no duplicates. */
async function withKorean(docs, hints, env, after = false) {
  const ko = [];
  for (const q of [...new Set(hints.slice(0, 2).map(h => koQuery(h.ko)).filter(Boolean))]) {
    ko.push(...(await kakaoKeyword(q, env)).map((d, i) => ({ ...d, _rank: i })));
  }
  if (!ko.length) return docs;
  const seen = new Set();
  const prev = docs.map((d, i) => ({ ...d, _rank: d._rank ?? i }));
  // Results from a loose hint are marked: on their own they are not enough to confirm a match.
  const merged = after ? [...prev, ...ko.map(d => ({ ...d, _rank: d._rank + prev.length, _loose: true }))] : [...ko, ...prev];
  return merged.filter(d => !seen.has(d.id) && seen.add(d.id)).slice(0, 10);
}

async function kakaoKeyword(query, env) {
  const u = `https://dapi.kakao.com/v2/local/search/keyword.json?size=5&query=${encodeURIComponent(query)}`;
  // In production the key comes from a Worker secret. In the dev container a proxy injects it instead.
  const auth = env.KAKAO_REST_KEY ? `KakaoAK ${env.KAKAO_REST_KEY}` : 'KakaoAK dev-proxy-injects';
  const res = await fetch(u, { headers: { Authorization: auth } });
  if (!res.ok) throw new Error(`kakao ${res.status}`);
  const data = await res.json();
  return data.documents || [];
}

function handleGo(url, env) {
  const key = url.pathname.slice(4);
  const dest = GO_LINKS[key];
  if (!dest) return new Response('Not found', { status: 404 });
  count(env, 'go', [1], key);
  return Response.redirect(dest, 302);
}

// Workers Analytics Engine (free tier). No personal data: event name, optional label, numbers.
function count(env, event, doubles, label = '') {
  try { env.STATS?.writeDataPoint({ blobs: [event, label], doubles, indexes: [event] }); } catch {}
}

async function mapLimit(arr, limit, fn) {
  const out = new Array(arr.length);
  let i = 0;
  await Promise.all(Array.from({ length: Math.min(limit, arr.length) }, async () => {
    while (i < arr.length) { const k = i++; out[k] = await fn(arr[k]); }
  }));
  return out;
}

const json = (obj, status = 200) => new Response(JSON.stringify(obj), {
  status, headers: { 'content-type': 'application/json; charset=utf-8' },
});
