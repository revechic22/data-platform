// Read counts (public, numbers only): /api/stats  -> {experiment: {view, use, ...}, ...}
export const config = { runtime: "edge" };
export default async function handler(req) {
  const url = process.env.KV_REST_API_URL, tok = process.env.KV_REST_API_READ_ONLY_TOKEN || process.env.KV_REST_API_TOKEN;
  const h = { Authorization: `Bearer ${tok}` };
  const all = (await (await fetch(`${url}/smembers/lab:all`, { headers: h })).json()).result || [];
  const out = {};
  for (const e of all) {
    const r = (await (await fetch(`${url}/hgetall/lab:${e}`, { headers: h })).json()).result || [];
    out[e] = Object.fromEntries(r.reduce((acc, v, i) => (i % 2 ? acc[acc.length - 1].push(Number(v)) : acc.push([v]), acc), []));
  }
  return new Response(JSON.stringify(out), { headers: { "content-type": "application/json", "cache-control": "no-store" } });
}
