// Looking through the scope: how far it magnifies, the picture around the glass, marks for the drop of the bullet, and how wild a shot from the hip is.
import * as T from 'three';
import { DROP } from './cards.js'; import { BASE, drawCross } from './crosshair.js';
const cl = T.MathUtils.clamp, RAD = Math.PI / 180, AT = [50, 100, 150, 200], d3 = new T.Vector3();
export class Scope {
  constructor(hud, au) {
    this.au = au; this.i = 1; this.levels = [3, 6, 10]; this.z = 6; this.mag = 1; this.a = 0; this.on = false; this.turned = 0; this.spun = 0; this.yaw = 0; this.x = this.y = 0; this.hudT = 0; this.frame = 'tube'; this.C = BASE.scope; const e = this.el = document.createElement('div'); e.id = 'scope';
    e.innerHTML = `<canvas></canvas><svg viewBox="-500 -500 1000 1000"><g class="m">${AT.map((d, i) => `<g><path d="M${-26 + i * 4} 0H${26 - i * 4}" stroke="#fff" stroke-opacity=".75" stroke-width="5"/><path d="M${-26 + i * 4} 0H${26 - i * 4}" stroke="#080a0e" stroke-width="2.2"/><text x="36" y="6">${d}</text></g>`).join('')}</g></svg><div class="glass"></div><b></b><em></em>`; hud.prepend(e); this.cv = e.querySelector('canvas'); this.marks = [...e.querySelectorAll('.m>g')]; this.dist = e.querySelector('b'); this.zoom = e.querySelector('em');
  }
  // which scope is on the rifle, and what is drawn in it
  use(q, C) { if (q) { this.levels = q.z; this.frame = q.f; } this.C = C; this.drawn = ''; }
  // the cross in the glass is drawn once and again only when something about it changes
  draw(hot) { const h = innerHeight, r = devicePixelRatio || 1, k = h + '|' + r + '|' + (hot && this.C.hc); if (k === this.drawn) return; this.drawn = k; const c = this.cv, n = Math.round(h * r / 2) * 2, x = c.getContext('2d'); c.width = c.height = n; x.translate(n / 2, n / 2); drawCross(x, this.C, { s: n / 1000, hot }); }
  get scoped() { return this.on; }
  wheel(d) { const i = cl(this.i - d, 0, this.levels.length - 1); if (i === this.i) return; this.i = i; this.au.play('scopeZoom'); }
  // the camera asks how wide it may look
  fov(f, ads, snipe, dt, zoom = 1) { if (!snipe && zoom <= 1) { this.mag = 1; return f * (1 - .26 * ads); } if (snipe) this.z += (this.levels[this.i] - this.z) * (1 - Math.exp(-14 * dt)); const k = cl((ads - .45) / .5, 0, 1), s = k * k * (3 - 2 * k); this.mag = (1 + .25 * ads) * ((snipe ? this.z : zoom) / 1.25) ** s; return 2 * Math.atan(Math.tan(f * RAD / 2) / this.mag) / RAD; }
  sens(ads) { return this.mag > 1 ? 1 / this.mag ** .92 : 1 - ads * .3; }
  // radians a shot may stray: none through the scope, a lot from the hip, more while running and jumping
  wild(P, ads, pw) { if (this.turned > 0 && pw?.fullturn) return 0; return (.032 + .0009 * Math.min(P.speed, 20) + (P.onGround ? 0 : .012)) * (1 - cl(ads / .9, 0, 1)) * .5 ** (pw?.hipfire || 0); }
  spin(P, dt, has, done) { let d = P.yaw - this.yaw; this.yaw = P.yaw; this.turned -= dt; if (Math.abs(d) > 2.5) d = 0; if (P.onGround || !has) { this.spun = 0; return; } this.spun = Math.sign(d) === -Math.sign(this.spun) && Math.abs(d) > .02 ? d : this.spun + d; if (Math.abs(this.spun) >= 5.9) { this.spun = 0; this.turned = 1.5; done(); } }
  off() { if (this.on) { this.on = false; this.el.className = ''; document.body.classList.remove('scoped'); } }
  update(dt, o) { // o: { show, ads, cam, world, look, St, busy }
    const on = o.show && o.ads > .9; if (!on) { this.off(); return; } if (!this.on) { this.on = true; this.el.className = 'on f-' + this.frame; document.body.classList.add('scoped'); this.au.play('scopeIn'); this.x = 5; this.y = 4; this.hudT = 0; }
    this.x += (cl(-o.look.dx * 38, -9, 9) - this.x) * (1 - Math.exp(-9 * dt)); this.y += (cl(-o.look.dy * 38, -9, 9) + o.bob - this.y) * (1 - Math.exp(-9 * dt)); this.el.style.setProperty('--x', this.x.toFixed(2) + 'vh'); this.el.style.setProperty('--y', this.y.toFixed(2) + 'vh');
    if ((this.hudT -= dt) > 0) return; this.hudT = .05; const w = o.world.ray(o.cam.position, o.cam.getWorldDirection(d3), 280), body = o.near(o.cam.position, d3, w ? w.t : 280), near = body ? body.t : w ? w.t : 0; this.dist.classList.toggle('on', !!body); this.dist.textContent = near ? Math.round(near) + ' m' : '---'; this.zoom.textContent = this.levels[this.i] + 'x'; this.draw(!!body);
    const S = o.St?.bullet, g = S?.drop ?? DROP, v = S?.speed || 520, t = Math.tan(o.cam.fov * RAD / 2); let last = 12; this.marks.forEach((m, i) => { const y = g * AT[i] / (2 * v * v) / t * 500, ok = g > 0 && y < 290 && y - last > 15; if (ok) last = y; m.style.display = ok ? '' : 'none'; m.setAttribute('transform', `translate(0 ${y.toFixed(1)})`); m.style.opacity = near && Math.abs(near - AT[i]) < 25 ? 1 : .72; });
  }
}
