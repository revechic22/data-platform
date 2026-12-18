// Counts one event: /api/hit?e=<experiment>&a=<view|use|download>  (also works as an <img> pixel)
export const config = { runtime: "edge" };
const GIF = Uint8Array.from(atob("R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"), c => c.charCodeAt(0));
export default async function handler(req) {
  const u = new URL(req.url);
  const e = (u.searchParams.get("e") || "").replace(/[^a-z0-9-]/g, "").slice(0, 40);
  const a = (u.searchParams.get("a") || "view").replace(/[^a-z]/g, "").slice(0, 12);
  if (e && process.env.KV_REST_API_URL) {
    const day = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
    const url = process.env.KV_REST_API_URL, tok = process.env.KV_REST_API_TOKEN;
    await fetch(`${url}/pipeline`, { method: "POST", headers: { Authorization: `Bearer ${tok}` },
      body: JSON.stringify([["HINCRBY", `lab:${e}`, a, 1], ["HINCRBY", `lab:${e}:${day}`, a, 1], ["SADD", "lab:all", e]]) });
  }
  return new Response(GIF, { headers: { "content-type": "image/gif", "cache-control": "no-store", "access-control-allow-origin": "*" } });
}
