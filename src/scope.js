// Looking through the scope: how far it magnifies, the picture around the glass, marks for the drop of the bullet, and how wild a shot from the hip is.
import * as T from 'three';
import { DROP } from './cards.js';
const cl = T.MathUtils.clamp, RAD = Math.PI / 180, NS = 'http://www.w3.org/2000/svg', LEVELS = [3, 6, 10], AT = [50, 100, 150, 200], d3 = new T.Vector3();
export class Scope {
  constructor(hud, au) {
    this.au = au; this.i = 1; this.z = 6; this.mag = 1; this.a = 0; this.on = false; this.turned = 0; this.spun = 0; this.yaw = 0; this.x = this.y = 0; this.hudT = 0; const e = this.el = document.createElement('div'); e.id = 'scope';
    const L = (a, b, c, d, w) => `<path d="M${a} ${b}L${c} ${d}" stroke="#fff" stroke-opacity=".30" stroke-width="${w + 2.4}"/><path d="M${a} ${b}L${c} ${d}" stroke="#080a0e" stroke-width="${w}"/>`;
    e.innerHTML = `<div class="glass"></div><svg viewBox="-500 -500 1000 1000">${L(-20, 0, -300, 0, 1.6)}${L(20, 0, 300, 0, 1.6)}${L(0, -20, 0, -300, 1.6)}${L(0, 20, 0, 300, 1.6)}${L(-300, 0, -468, 0, 8)}${L(300, 0, 468, 0, 8)}${L(0, 300, 0, 468, 8)}${[1, 2, 3, 4, 5].map(i => L(-i * 50, -6, -i * 50, 6, 1.4) + L(i * 50, -6, i * 50, 6, 1.4)).join('')}<g class="m">${AT.map((d, i) => `<g><path d="M${-26 + i * 4} 0H${26 - i * 4}" stroke="#fff" stroke-opacity=".75" stroke-width="5"/><path d="M${-26 + i * 4} 0H${26 - i * 4}" stroke="#080a0e" stroke-width="2.2"/><text x="36" y="6">${d}</text></g>`).join('')}</g><circle r="3.4" fill="#ff2a1c"/><circle r="8" fill="#ff2a1c" opacity=".22"/></svg><b></b><em></em>`; hud.prepend(e); this.marks = [...e.querySelectorAll('.m>g')]; this.dist = e.querySelector('b'); this.zoom = e.querySelector('em');
  }
  get scoped() { return this.on; }
  wheel(d) { const i = cl(this.i - d, 0, LEVELS.length - 1); if (i === this.i) return; this.i = i; this.au.play('scopeZoom'); }
  // the camera asks how wide it may look
  fov(f, ads, snipe, dt) { if (!snipe) { this.mag = 1; return f * (1 - .26 * ads); } this.z += (LEVELS[this.i] - this.z) * (1 - Math.exp(-14 * dt)); const k = cl((ads - .45) / .5, 0, 1), s = k * k * (3 - 2 * k); this.mag = (1 + .25 * ads) * (this.z / 1.25) ** s; return 2 * Math.atan(Math.tan(f * RAD / 2) / this.mag) / RAD; }
  sens(ads) { return this.mag > 1 ? 1 / this.mag ** .92 : 1 - ads * .3; }
  // radians a shot may stray: none through the scope, a lot from the hip, more while running and jumping
  wild(P, ads, pw) { if (this.turned > 0 && pw?.fullturn) return 0; return (.032 + .0009 * Math.min(P.speed, 20) + (P.onGround ? 0 : .012)) * (1 - cl(ads / .9, 0, 1)) * .5 ** (pw?.hipfire || 0); }
  spin(P, dt, has, done) { let d = P.yaw - this.yaw; this.yaw = P.yaw; this.turned -= dt; if (Math.abs(d) > 2.5) d = 0; if (P.onGround || !has) { this.spun = 0; return; } this.spun = Math.sign(d) === -Math.sign(this.spun) && Math.abs(d) > .02 ? d : this.spun + d; if (Math.abs(this.spun) >= 5.9) { this.spun = 0; this.turned = 1.5; done(); } }
  off() { if (this.on) { this.on = false; this.el.className = ''; document.body.classList.remove('scoped'); } }
  update(dt, o) { // o: { show, ads, cam, world, look, St, busy }
    const on = o.show && o.ads > .9; if (!on) { this.off(); return; } if (!this.on) { this.on = true; this.el.className = 'on'; document.body.classList.add('scoped'); this.au.play('scopeIn'); this.x = 5; this.y = 4; this.hudT = 0; }
    this.x += (cl(-o.look.dx * 38, -9, 9) - this.x) * (1 - Math.exp(-9 * dt)); this.y += (cl(-o.look.dy * 38, -9, 9) + o.bob - this.y) * (1 - Math.exp(-9 * dt)); this.el.style.setProperty('--x', this.x.toFixed(2) + 'vh'); this.el.style.setProperty('--y', this.y.toFixed(2) + 'vh');
    if ((this.hudT -= dt) > 0) return; this.hudT = .05; const w = o.world.ray(o.cam.position, o.cam.getWorldDirection(d3), 280), body = o.near(o.cam.position, d3, w ? w.t : 280), near = body ? body.t : w ? w.t : 0; this.dist.classList.toggle('on', !!body); this.dist.textContent = near ? Math.round(near) + ' m' : '---'; this.zoom.textContent = LEVELS[this.i] + 'x';
    const S = o.St?.bullet, g = S?.drop ?? DROP, v = S?.speed || 520, t = Math.tan(o.cam.fov * RAD / 2); let last = 12; this.marks.forEach((m, i) => { const y = g * AT[i] / (2 * v * v) / t * 500, ok = g > 0 && y < 290 && y - last > 15; if (ok) last = y; m.style.display = ok ? '' : 'none'; m.setAttribute('transform', `translate(0 ${y.toFixed(1)})`); m.style.opacity = near && Math.abs(near - AT[i]) < 25 ? 1 : .72; });
  }
}
