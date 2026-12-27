// Online play without a game server: browsers connect straight to each other (WebRTC). Two free public message brokers only
// pass the introductions along; those are encrypted with a key made from the room code.
const BROKERS = ['wss://broker.emqx.io:8084/mqtt', 'wss://broker.hivemq.com:8884/mqtt'], ROOT = 'swingshift/v43/', ICE = [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }];
export const MAX = 8, LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ', CODE = /^[A-HJKMNP-Z]{5}$/;
const enc = new TextEncoder(), dec = new TextDecoder(), rnd = (n, s) => Array.from(crypto.getRandomValues(new Uint8Array(n)), b => s[b % s.length]).join('');
export const newCode = () => rnd(5, LETTERS), newId = () => 'p' + rnd(9, 'abcdefghijkmnpqrstuvwxyz23456789');

class Mqtt { // the few bits of MQTT 3.1.1 that are needed
  constructor(url, onmsg, onopen) { this.url = url; this.onmsg = onmsg; this.onopen = onopen; this.subs = new Set(); this.up = false; this.dead = false; this.tries = 0; this.go(); }
  go() {
    if (this.dead) return; let ws; try { ws = this.ws = new WebSocket(this.url, 'mqtt'); } catch { return; } ws.binaryType = 'arraybuffer'; let buf = new Uint8Array(0);
    ws.onopen = () => { const id = enc.encode('ss' + rnd(12, 'abcdefghijklmnopqrstuvwxyz0123456789')); this.raw(0x10, [0, 4, 77, 81, 84, 84, 4, 2, 0, 40, id.length >> 8, id.length & 255, ...id]); };
    ws.onmessage = e => { const n = new Uint8Array(e.data), b = new Uint8Array(buf.length + n.length); b.set(buf); b.set(n, buf.length); buf = b; for (;;) { if (buf.length < 2) return; let len = 0, m = 1, i = 1, d; do { if (i >= buf.length) return; d = buf[i++]; len += (d & 127) * m; m *= 128; } while (d & 128); if (buf.length < i + len) return; this.packet(buf[0], buf.subarray(i, i + len)); buf = buf.slice(i + len); } };
    ws.onclose = () => { this.up = false; clearInterval(this.ping); if (!this.dead) setTimeout(() => this.go(), Math.min(800 * 2 ** this.tries++, 15000)); }; ws.onerror = () => {};
  }
  raw(type, body) { const L = []; let n = body.length; do { let d = n % 128; n = Math.floor(n / 128); if (n) d |= 128; L.push(d); } while (n); const o = new Uint8Array(1 + L.length + body.length); o[0] = type; o.set(L, 1); o.set(body, 1 + L.length); if (this.ws.readyState === 1) this.ws.send(o); }
  packet(h, b) { const k = h >> 4; if (k === 2) { if (b[1]) return this.ws.close(); this.up = true; this.tries = 0; clearInterval(this.ping); this.ping = setInterval(() => this.raw(0xc0, []), 25000); for (const t of this.subs) this.sub(t); this.onopen?.(); } if (k === 3) { const n = b[0] << 8 | b[1]; this.onmsg(dec.decode(b.subarray(2, 2 + n)), b.slice(2 + n)); } }
  sub(t) { this.subs.add(t); if (this.up) { const e = enc.encode(t); this.raw(0x82, [0, 1, e.length >> 8, e.length & 255, ...e, 0]); } }
  unsub(t) { this.subs.delete(t); if (this.up) { const e = enc.encode(t); this.raw(0xa2, [0, 2, e.length >> 8, e.length & 255, ...e]); } }
  pub(t, data) { if (!this.up) return; const e = enc.encode(t), b = new Uint8Array(2 + e.length + data.length); b[0] = e.length >> 8; b[1] = e.length & 255; b.set(e, 2); b.set(data, 2 + e.length); this.raw(0x30, b); }
  close() { this.dead = true; clearInterval(this.ping); try { this.ws.close(); } catch {} }
}

export class Net { // on: { join(id), left(id), msg(id, channel, data), rooms(list) }
  constructor(on) { this.on = on; this.id = newId(); this.links = new Map(); this.rooms = new Map(); this.mq = []; this.seen = new Set(); this.code = null; this.host = false; this.hostId = null; this.info = null; }
  brokers() { if (!this.mq.length) this.mq = BROKERS.map(u => new Mqtt(u, (t, d) => this.incoming(t, d), () => { this.onup?.(); if (this.watching) this.who(); })); return new Promise((ok, no) => { if (this.mq.some(m => m.up)) return ok(); const t = setTimeout(() => { this.onup = null; no(new Error('offline')); }, 9000); this.onup = () => { clearTimeout(t); this.onup = null; ok(); }; }); }
  pub(topic, bytes) { for (const m of this.mq) m.pub(topic, bytes); }
  // ── public rooms: hosts answer whoever asks, and say hello every few seconds
  async watch(on) { this.watching = on; if (!on) { for (const m of this.mq) m.unsub(ROOT + 'lobby'); if (!this.code) this.idle(); return; } this.rooms.clear(); const p = this.brokers(); for (const m of this.mq) m.sub(ROOT + 'lobby'); await p; this.who(); }
  who() { this.pub(ROOT + 'lobby', enc.encode('{"q":1}')); }
  idle() { clearTimeout(this.idler); this.idler = setTimeout(() => { if (!this.watching && !this.code) { this.mq.forEach(m => m.close()); this.mq = []; } }, 4000); }
  list() { const t = Date.now(); for (const [k, r] of this.rooms) if (t - r.t > 9000) this.rooms.delete(k); return [...this.rooms.values()].sort((a, b) => b.n - a.n || a.code.localeCompare(b.code)); }
  announce(gone) { if (this.host && this.info?.pub && this.code) this.pub(ROOT + 'lobby', enc.encode(JSON.stringify({ c: this.code, n: gone ? 0 : this.info.n(), t: this.info.title(), s: this.info.busy() ? 1 : 0 }))); }
  // ── the room's private line
  async keys(code) { const k = await crypto.subtle.importKey('raw', enc.encode('swingshift ' + code), 'PBKDF2', false, ['deriveBits']), b = new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode('swingshift-room-v1'), iterations: 120000 }, k, 384)); this.topic = ROOT + 'r/' + Array.from(b.slice(32), x => x.toString(16).padStart(2, '0')).join(''); this.key = await crypto.subtle.importKey('raw', b.slice(0, 32), 'AES-GCM', false, ['encrypt', 'decrypt']); }
  async tell(to, k, d) { if (!this.key) return; const topic = this.topic, iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, this.key, enc.encode(JSON.stringify({ m: rnd(10, LETTERS), f: this.id, t: to, k, d })))), o = new Uint8Array(12 + c.length); o.set(iv); o.set(c, 12); this.pub(topic, o); }
  async incoming(topic, data) {
    if (topic === ROOT + 'lobby') { let j; try { j = JSON.parse(dec.decode(data)); } catch { return; } if (j.q) { setTimeout(() => this.announce(), Math.random() * 250); return; } if (!CODE.test(j.c)) return; if (!(j.n > 0)) this.rooms.delete(j.c); else if (this.rooms.size < 60) this.rooms.set(j.c, { code: j.c, n: Math.min(j.n | 0, MAX), title: String(j.t ?? '').replace(/[^\p{L}\p{N} _.\-!?']/gu, '').slice(0, 24) || 'Room', busy: !!j.s, t: Date.now() }); this.on.rooms?.(this.list()); return; }
    if (topic !== this.topic || data.length < 30) return; let j; try { j = JSON.parse(dec.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: data.slice(0, 12) }, this.key, data.slice(12)))); } catch { return; }
    if (!j || j.f === this.id || j.t !== '*' && j.t !== this.id || this.seen.has(j.m) || !/^p[a-z0-9]{9}$/.test(j.f)) return; this.seen.add(j.m); if (this.seen.size > 800) this.seen.delete(this.seen.values().next().value);
    if (j.k === 'hi' && this.host) { const n = this.links.size + 1; this.tell(j.f, n >= MAX && !this.links.has(j.f) ? 'full' : 'yes', { peers: [this.id, ...this.ready()] }); }
    if (j.k === 'yes' && this.waiting) { this.hostId = j.f; this.waiting.ok(j.d.peers.filter(p => /^p[a-z0-9]{9}$/.test(p)).slice(0, MAX)); } if (j.k === 'full' && this.waiting) this.waiting.no(new Error('full'));
    if (j.k === 'offer') this.answer(j.f, j.d); const l = this.links.get(j.f); if (!l || j.d?.g !== l.gen) return;
    try { if (j.k === 'answer') { await l.pc.setRemoteDescription(j.d.sdp); l.pend.forEach(c => l.pc.addIceCandidate(c).catch(() => {})); l.pend = null; } if (j.k === 'ice') for (const c of j.d.c) l.pend && !l.pc.remoteDescription ? l.pend.push(c) : l.pc.addIceCandidate(c).catch(() => {}); } catch {}
  }
  async open(code, info) { this.leave(); await this.brokers(); await this.keys(code); this.code = code; this.host = true; this.hostId = this.id; this.info = info; for (const m of this.mq) m.sub(this.topic); this.beat(); this.announce(); }
  async enter(code) {
    this.leave(); await this.brokers(); await this.keys(code); this.code = code; this.host = false; for (const m of this.mq) m.sub(this.topic); const go = () => this.tell('*', 'hi', 0); await new Promise(r => setTimeout(r, 120)); go(); const iv = setInterval(go, 1200);
    let peers; try { peers = await new Promise((ok, no) => { this.waiting = { ok, no }; setTimeout(() => no(new Error('none')), 8000); }); } catch (e) { this.leave(); throw e; } finally { clearInterval(iv); this.waiting = null; }
    this.beat(); for (const p of peers) this.call(p); await new Promise((ok, no) => { const t0 = Date.now(), t = setInterval(() => { if (!this.code) { clearInterval(t); no(new Error('left')); } else if (this.links.get(this.hostId)?.open) { clearInterval(t); ok(); } else if (Date.now() - t0 > 17000) { clearInterval(t); this.leave(); no(new Error('blocked')); } }, 50); });
  }
  make(id, gen) {
    this.links.get(id)?.pc.close(); const pc = new RTCPeerConnection({ iceServers: ICE }), l = { id, gen, pc, open: false, pend: [], out: [], born: Date.now(), heard: Date.now(), rtt: 0 }; this.links.set(id, l); // three lanes: newest-only movement, any-order shots, strictly ordered events
    l.ch = [['s', { ordered: false, maxRetransmits: 0 }], ['q', { ordered: false }], ['e', { ordered: true }]].map(([n, o], i) => { const c = pc.createDataChannel(n, { negotiated: true, id: i, ...o }); c.onopen = () => { if (l.ch.every(c => c.readyState === 'open') && !l.open) { l.open = true; l.heard = Date.now(); const known = l.known; l.known = true; if (!known) this.on.join(id); } }; c.onmessage = e => this.got(l, e.data); return c; });
    pc.onicecandidate = e => { if (!e.candidate) return; l.out.push(e.candidate.toJSON()); clearTimeout(l.ot); l.ot = setTimeout(() => this.tell(id, 'ice', { g: gen, c: l.out.splice(0) }), 40); }; pc.onconnectionstatechange = () => { if (this.links.get(id) === l && ['failed', 'closed'].includes(pc.connectionState) && l.open) this.drop(id); }; return l;
  }
  async call(id, tries = 0) { const l = this.make(id, rnd(6, LETTERS)); l.caller = true; await l.pc.setLocalDescription(); this.tell(id, 'offer', { g: l.gen, sdp: l.pc.localDescription }); setTimeout(() => { if (this.links.get(id) !== l || l.open || l.relay) return; if (tries < 1) this.call(id, tries + 1); else this.via(id); }, 4500); }
  async answer(id, d) { const had = this.links.get(id); if (had?.open && Date.now() - had.heard < 3000 || !had && this.links.size + 1 >= MAX) return; const l = this.make(id, d.g); try { await l.pc.setRemoteDescription(d.sdp); await l.pc.setLocalDescription(); this.tell(id, 'answer', { g: d.g, sdp: l.pc.localDescription }); } catch {} setTimeout(() => { if (this.links.get(id) === l && !l.open && !l.relay && Date.now() - l.born > 16000) this.via(id); }, 16500); }
  via(id) { const l = this.links.get(id); if (!l || l.open || id === this.hostId || this.host || !this.links.get(this.hostId)?.open) { if (l && !l.open) this.links.delete(id); return; } l.relay = l.open = true; l.heard = Date.now(); this.on.join(id); } // two players who cannot reach each other talk through the host
  relayed(id) { const old = this.links.get(id); if (Date.now() - (this.byes?.get(id) || 0) < 3000 /* a last word that was still on its way */ || !/^p[a-z0-9]{9}$/.test(id) || id === this.id || !old && this.links.size + 1 >= MAX) return null; old?.pc.close(); const l = { id, pc: { close() {} }, relay: true, open: true, known: true, born: Date.now(), heard: Date.now(), rtt: 0 }; this.links.set(id, l); this.on.join(id); return l; } // the other side gave up on a direct line first
  ready() { return [...this.links.values()].filter(l => l.open).map(l => l.id); }
  got(l, raw) {
    if (typeof raw !== 'string' || raw.length > 60000) return; let m; try { m = JSON.parse(raw); } catch { return; } if (!Array.isArray(m)) return; l.heard = Date.now(); let [to, from, ch, d] = m;
    if (to && to !== this.id) { if (this.host) this.wire(this.links.get(to), JSON.stringify([to, l.id, ch, d]), ch); return; } if (from) { if (l.id !== this.hostId) return; let r = this.links.get(from); if (!r?.open) r = this.relayed(from); else if (!r.relay) this.detour(r); /* they lost the direct line to us: answer the same way */ if (!r) return; r.heard = Date.now(); l = r; }
    if (ch === 'p') { if (d[0] === 0) this.to(l.id, 'p', [1, d[1]]); else { const r = performance.now() - d[1]; if (r >= 0 && r < 5000) l.rtt = l.rtt ? l.rtt * .8 + r * .2 : r; } return; } if (ch === 'bye') { (this.byes ||= new Map()).set(l.id, Date.now()); return this.drop(l.id, true); } this.on.msg(l.id, ch, d);
  }
  wire(l, raw, ch) { const c = l?.ch?.[ch === 's' || ch === 'p' ? 0 : ch === 'q' ? 1 : 2]; if (c?.readyState === 'open' && (ch !== 's' || c.bufferedAmount < 4000)) try { c.send(raw); } catch {} }
  to(id, ch, d) { const l = this.links.get(id); if (!l?.open) return; if (l.relay) this.wire(this.links.get(this.hostId), JSON.stringify([id, 0, ch, d]), ch); else this.wire(l, JSON.stringify([0, 0, ch, d]), ch); }
  all(ch, d) { const raw = JSON.stringify([0, 0, ch, d]); for (const l of this.links.values()) if (l.open) l.relay ? this.to(l.id, ch, d) : this.wire(l, raw, ch); }
  // Loading a map can stop a slow computer for a while. That is not the same as being gone: ours does not count against the others, and theirs gets time (patient).
  patient(s = 30) { this.calm = Date.now() + s * 1000; }
  beat() { clearInterval(this.hb); let n = 0, was = Date.now(); this.hb = setInterval(() => { const now = Date.now(), late = now - was - 700; was = now; if (late > 1500) for (const l of this.links.values()) l.heard = Math.min(l.heard + late, now); for (const l of [...this.links.values()]) if (l.open) { this.to(l.id, 'p', [0, +performance.now().toFixed(1)]); if (Date.now() - l.heard > (now < (this.calm || 0) || now - l.born < 30000 ? 30000 : 9000)) this.drop(l.id); } if (n++ % 4 === 0) this.announce(); }, 700); }
  // The line between two players broke, but both still reach the host: from now on their news goes through there. Without this they stayed invisible to each other for the rest of the match.
  detour(l) { l.ch?.forEach(c => { c.onmessage = c.onopen = null; }); l.pc.onconnectionstatechange = null; l.pc.close(); l.pc = { close() {} }; l.ch = null; l.relay = l.open = l.known = true; l.heard = Date.now(); this.on.join(l.id); }
  // ids: everyone in the match. Somebody there is no line to at all, for whatever reason, is reached through the host
  mend(ids) { if (this.host || !this.links.get(this.hostId)?.open) return; const now = Date.now(), M = this.lone ||= new Map(); for (const id of M.keys()) if (this.links.has(id) || !ids.includes(id)) M.delete(id); for (const id of ids) { if (id === this.id || id === this.hostId || this.links.has(id)) continue; if (!M.has(id)) M.set(id, now); else if (now - M.get(id) > 6000) { M.delete(id); this.relayed(id); } } }
  drop(id, bye) { const l = this.links.get(id); if (!l) return; if (!bye && !this.host && id !== this.hostId && !l.relay && l.known && this.links.get(this.hostId)?.open) return this.detour(l); this.links.delete(id); l.ch?.forEach(c => { c.onmessage = c.onopen = null; }); l.pc.onconnectionstatechange = null; l.pc.close(); if (l.known || l.relay) this.on.left(id); }
  setHost(id) { this.hostId = id; const was = this.host; this.host = id === this.id; if (this.host && !was) this.announce(); }
  leave() { if (this.code) { this.announce(true); for (const l of this.links.values()) if (l.relay) this.to(l.id, 'bye', 0); /* first those who hear it through the host: he hangs up at once */ this.all('bye', 0); } clearInterval(this.hb); const ls = [...this.links.values()]; this.links.clear(); setTimeout(() => ls.forEach(l => l.pc.close()), 120); if (this.topic) for (const m of this.mq) m.unsub(this.topic); this.code = this.key = this.topic = this.hostId = null; this.host = false; if (!this.watching) this.idle(); }
}
