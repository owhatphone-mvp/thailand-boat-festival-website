// VIP Pass seller stats for /my/<name>: how many paid VIP Passes came through /go/<name>.
// POST: the TBF registration sync (tbf_luma_sync.py -> vip_sellers_push.py) sends {counts:{name:n}},
//       using the same shared secret as vip-invite.js. No Luma key and no buyer details reach this site.
// GET ?code=<name>: returns that seller's count only.
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';

const SECRET_SHA256 = '5d9ab61bb437295524073ef2871a4223ce4e1037573eec9ec4507bebfa0ee688';
const NAME = /^[a-z0-9_-]{1,40}$/;
const json = (status, body) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }
});

export default async (req) => {
  const store = getStore({ name: 'vip-sellers', consistency: 'strong' });

  if (req.method === 'POST') {
    const given = req.headers.get('x-vip-invite-secret') || '';
    const hash = crypto.createHash('sha256').update(given).digest('hex');
    if (!given || !crypto.timingSafeEqual(Buffer.from(hash), Buffer.from(SECRET_SHA256))) return json(401, { ok: false, error: 'auth' });
    let b; try { b = await req.json(); } catch { return json(400, { ok: false, error: 'json' }); }
    if (!b || typeof b.counts !== 'object' || !b.counts || Array.isArray(b.counts)) return json(400, { ok: false, error: 'counts' });
    const counts = {};
    for (const [k, v] of Object.entries(b.counts).slice(0, 500)) {
      if (NAME.test(k) && Number.isInteger(v) && v >= 0) counts[k] = v;
    }
    await store.setJSON('counts', { counts, at: Date.now() });
    return json(200, { ok: true, sellers: Object.keys(counts).length });
  }

  if (req.method !== 'GET') return json(405, { ok: false, error: 'method' });
  const code = (new URL(req.url).searchParams.get('code') || '').toLowerCase();
  if (!NAME.test(code)) return json(400, { ok: false, error: 'code' });
  const d = await store.get('counts', { type: 'json' });
  if (!d) return json(503, { ok: false, error: 'setup' });
  return json(200, { ok: true, code, paid: Object.hasOwn(d.counts, code) ? d.counts[code] : 0, updatedAt: d.at });
};
