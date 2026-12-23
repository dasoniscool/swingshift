// Fetching files for the web version. A dropped or stalled connection picks up where it stopped instead of starting over.
const at = f => { const h = window.__HASH?.[f]; return 'public/' + f + (h ? '?v=' + h : ''); }, nap = ms => new Promise(r => setTimeout(r, ms));
export async function grab(f, on) {
  let parts = [], have = 0, size = 0; for (let miss = 0; ; ) {
    const stop = new AbortController(); let timer; const alive = () => { clearTimeout(timer); timer = setTimeout(() => stop.abort(), 20000); }; alive();
    try {
      const r = await fetch(at(f), { signal: stop.signal, ...(have && { headers: { Range: `bytes=${have}-` } }) }); if (r.status === 404) throw Object.assign(new Error(f + ' is missing'), { final: true }); if (!r.ok) throw new Error('HTTP ' + r.status); if (have && r.status !== 206) { parts = []; have = 0; }
      const len = +r.headers.get('content-length') || 0; size = window.__SIZE?.[f] || (r.headers.get('content-encoding') ? 0 : have + len); const rd = r.body.getReader(); for (;;) { const { done, value } = await rd.read(); if (done) break; alive(); miss = 0; parts.push(value); have += value.length; on?.(have, size); } clearTimeout(timer); if (size && have < size) throw new Error('cut off'); break;
    } catch (e) { clearTimeout(timer); if (e.final || ++miss > 8) throw e; on?.(have, size, true); await nap(Math.min(500 * 2 ** miss, 8000)); }
  } const o = new Uint8Array(have); let i = 0; for (const p of parts) { o.set(p, i); i += p.length; } return o;
}
// the models travel squeezed: bytes sorted by their place in each number, then deflated
export async function unsqueeze(b) { const s = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()), n = s.length >> 2, o = new Uint8Array(s.length); for (let p = 0; p < 4; p++) { let v = 0; for (let i = 0, q = p * n; i < n; i++) o[i * 4 + p] = v = v + s[q + i] & 255; } return o; }
// While someone is still in the menu, the maps they have not opened yet come in quietly, one after the other
export async function ahead(list, idle) { for (const f of list) { while (!idle()) await nap(1500); try { const r = await fetch(at(f), { priority: 'low' }); await r.arrayBuffer(); } catch { return; } } }
