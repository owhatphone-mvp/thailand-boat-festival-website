// VIP Pass seller stats for /my/<name>: how many paid VIP Passes came through /go/<name>.
// Returns counts only, never buyer details. The Luma key lives in the Netlify env var LUMA_TBF_KEY.
const EVENT_ID = 'evt-08TLKnKqEGEcBhl';
const TTL_MS = 5 * 60 * 1000;
let cache = null; // { at, counts }

async function loadCounts(key) {
  const counts = {};
  let cursor = '';
  for (let page = 0; page < 40; page++) {
    const q = new URLSearchParams({ event_api_id: EVENT_ID, approval_status: 'approved', pagination_limit: '100' });
    if (cursor) q.set('pagination_cursor', cursor);
    const r = await fetch(`https://public-api.luma.com/v1/event/get-guests?${q}`, {
      headers: { 'x-luma-api-key': key, accept: 'application/json', 'user-agent': 'tbf-site/1.0 (M Vision)' }
    });
    if (!r.ok) throw new Error(`luma ${r.status}`);
    const d = await r.json();
    for (const e of d.entries || []) {
      const g = e.guest || e;
      const src = String(g.utm_source || '').toLowerCase();
      if (!src) continue;
      const paid = (g.event_tickets || []).filter((t) => t.is_captured && t.amount > 0).length;
      if (paid) counts[src] = (counts[src] || 0) + paid;
    }
    if (!d.has_more) return counts;
    cursor = d.next_cursor;
  }
  throw new Error('too many pages');
}

export async function handler(event) {
  const out = (statusCode, body) => ({
    statusCode,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(body)
  });
  const code = String(event.queryStringParameters?.code || '').toLowerCase();
  if (!/^[a-z0-9_-]{1,40}$/.test(code)) return out(400, { ok: false, error: 'code' });
  const key = process.env.LUMA_TBF_KEY;
  if (!key) return out(503, { ok: false, error: 'setup' });
  let stale = false;
  if (!cache || Date.now() - cache.at > TTL_MS) {
    try {
      cache = { counts: await loadCounts(key), at: Date.now() };
    } catch (err) {
      console.error('[my-stats]', err.message);
      if (!cache) return out(502, { ok: false, error: 'source' });
      stale = true;
    }
  }
  return out(200, { ok: true, code, paid: cache.counts[code] || 0, updatedAt: cache.at, stale });
}
