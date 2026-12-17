// Local stand-in for the Cloudflare runtime: serves ./public and routes requests through src/worker.js.
import http from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize } from 'node:path';
import worker from './src/worker.js';

const PORT = process.env.PORT || 8787;
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css' };

const ASSETS = {
  async fetch(request) {
    const { pathname } = new URL(request.url);
    const rel = normalize(pathname === '/' ? '/index.html' : pathname).replace(/^(\.\.[/\\])+/, '');
    try {
      const body = await readFile(join('public', rel));
      return new Response(body, { headers: { 'content-type': TYPES[extname(rel)] || 'application/octet-stream' } });
    } catch { return new Response('Not found', { status: 404 }); }
  },
};

http.createServer(async (req, res) => {
  const chunks = [];
  for await (const c of req) chunks.push(c);
  const request = new Request(`http://localhost:${PORT}${req.url}`, {
    method: req.method, headers: req.headers, body: chunks.length ? Buffer.concat(chunks) : undefined,
  });
  const response = await worker.fetch(request, { ASSETS, KAKAO_REST_KEY: process.env.KAKAO_REST_KEY, NO_DICT: process.env.NO_DICT }, {});
  res.writeHead(response.status, Object.fromEntries(response.headers));
  res.end(Buffer.from(await response.arrayBuffer()));
}).listen(PORT, () => console.log(`http://localhost:${PORT}`));
