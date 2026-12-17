import fs from 'node:fs';
const set = JSON.parse(fs.readFileSync(process.argv[2]));
const r = await fetch(`http://localhost:${process.env.PORT||8787}/api/match`, {method:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify({items: set.map(([n])=>({name:n,note:''}))})});
const j = await r.json();
if (!r.ok) { console.log(r.status, j); process.exit(1); }
const nz = s => (s||'').replace(/\s/g,'');
let c = {high_ok:0, high_bad:0, check_ok:0, check_bad:0, none:0};
for (const [i,res] of j.results.entries()) {
  const exp = nz(set[i][1]);
  const ok = res.best && nz(res.best.name).includes(exp);
  const inCand = res.candidates?.some(x=>nz(x.name).includes(exp));
  if (res.confidence==='none') c.none++; else c[`${res.confidence}_${ok?'ok':'bad'}`]++;
  console.log(res.confidence.padEnd(5), ok?'✓':(inCand?'~':'✗'), set[i][0], '→', res.best?.name || '-', res.best?.address||'');
}
console.log(c, 'total', set.length);
