// 4 slots. The selected one sits big in the middle; the rest fan out left/right by slot number and shrink with distance.
// Items are set in main.js: hotbar.items[2] = { id, name, icon }; hotbar.draw()
export class Hotbar {
  constructor(el, name, onChange, n = 4) {
    this.items = Array(n).fill(null); this.sel = 0; this.name = name; this.onChange = onChange;
    this.els = this.items.map((_, i) => { const d = document.createElement('div'); d.className = 'slot'; d.innerHTML = `<em>${i + 1}</em><s></s>`; el.append(d); return d; }); this.draw();
  }
  get item() { return this.items[this.sel]; }
  select(i) { if (i < 0 || i >= this.items.length) return this.bump(); if (i === this.sel) return; this.sel = i; this.draw(); this.name.textContent = this.item ? this.item.name : 'Empty hands'; this.name.classList.add('on'); clearTimeout(this.t); this.t = setTimeout(() => this.name.classList.remove('on'), 900); this.onChange(i); }
  set(i, it) { if (this.items[i]?.name === it.name) return; this.items[i] = it; const m = this.els[i].querySelector('img'); if (m) m.src = it.icon; this.draw(); if (i === this.sel) { this.name.textContent = it.name; this.name.classList.add('on'); clearTimeout(this.t); this.t = setTimeout(() => this.name.classList.remove('on'), 900); this.bump(); } }
  cool(i, k) { k = Math.ceil(k * 60) / 60; const e = this.els[i]; if (e.k === k) return; e.k = k; e.style.setProperty('--k', k); e.classList.toggle('cool', k > 0); } // k: how much of a cooldown is left, 1..0
  bump() { const e = this.els[this.sel]; e.classList.remove('bump'); void e.offsetWidth; e.classList.add('bump'); }
  draw() {
    this.els.forEach((e, i) => {
      const o = i - this.sel, a = Math.abs(o), sc = [1, .64, .5, .4, .34][a], x = Math.sign(o) * [0, 96, 166, 224, 273][a], it = this.items[i];
      e.style.transform = `translate(${x}px,${(1 - sc) * 50}px) scale(${sc})`; e.style.opacity = [1, .85, .6, .42, .34][a]; e.classList.toggle('sel', !o);
      const img = e.querySelector('img'); if (it && !img) { e.querySelector('s')?.remove(); const m = new Image(); m.src = it.icon; e.append(m); }
    });
  }
}
