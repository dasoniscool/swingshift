// The play link keeps itself up to date. A newer build is fetched quietly; the page reloads into it in the main menu, or between
// two rounds when the host says so (Online.hold), and comes back into the same room as the same player. Files on disk never do this.
const KEY = 'swingshift.back', TRIED = 'swingshift.tried', get = k => { try { return JSON.parse(sessionStorage.getItem(k)); } catch { return null; } }, put = (k, v) => { try { v === null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } };
export class Updater {
  // o: { map() folder of the map in use, menu() true in the main menu, told() a new version is ready }
  constructor(o) { this.o = o; this.next = null; this.busy = false; this.going = false; this.on = !!window.__WEB && !!window.__V && location.protocol.startsWith('http'); if (!this.on) return; setTimeout(() => this.look(), 8000); setInterval(() => this.look(), 60000); setInterval(() => { if (this.next && o.menu()) this.go(null); }, 1500); }
  async look() {
    if (!this.on || this.busy || this.going) return; this.busy = true; try {
      const J = await (await fetch('version.json?t=' + Date.now(), { cache: 'no-store' })).json(); if (typeof J.v !== 'string' || J.v === window.__V) { this.next = null; return; } if (this.next?.v === J.v) return; const T = get(TRIED); if (T?.v === J.v && T.n >= 2) return; // a cache on the way keeps handing out the old page
      const page = await (await fetch(location.pathname, { cache: 'no-cache' })).text(); if (!page.includes(`window.__V="${J.v}"`)) return; // not everywhere yet
      const need = Object.keys(J.files || {}).filter(f => window.__HASH[f] !== J.files[f] && (f === 'models.bin' || /^(lights|outside)\//.test(f) || f.startsWith(this.o.map() + '/'))); for (const f of need) { const r = await fetch('public/' + f + '?v=' + J.files[f], { priority: 'low' }); if (!r.ok) return; await r.arrayBuffer(); }
      this.next = { v: J.v, net: String(J.net) }; this.o.told();
    } catch {} finally { this.busy = false; }
  }
  go(back) { // back: what to return to, or null for the menu
    if (this.going || !this.next) return false; if (back && !put(KEY, { ...back, at: Date.now() })) return false; const T = get(TRIED); put(TRIED, { v: this.next.v, n: T?.v === this.next.v ? T.n + 1 : 1 }); this.going = true; setTimeout(() => location.reload(), 350); return true;
  }
  static back() { const b = get(KEY); put(KEY, null); return b && Date.now() - b.at < 120000 ? b : null; }
}
