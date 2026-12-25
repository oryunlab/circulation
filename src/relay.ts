// Circulation: relay simulation (29 Nov 2026).
//
// Circulation is passage, not sameness. The 27 Nov showcase asked three people
// to hold at once and checked whether their states happened to form a generating
// chain; nobody could make that happen on purpose, so circulation was invisible.
// Here the verb is receive, hold, pass:
//
//   1. Light arrives in your cup from the person before you, in their element.
//   2. Your cup shows which finger receives it: the element the arriving one
//      feeds on the generating cycle (상생). Thumb to little finger is Wood,
//      Fire, Earth, Metal, Water, from hand acupuncture (수지침) and 명리학.
//   3. Hold that one finger and the light passes on, transformed, to the next
//      person. You cannot complete the cycle for yourself, only for the next.
//   4. When all five elements have been given, the bowl answers.
//   5. Holding the element the arriving one controls (상극) stalls the flow.
//      Squeezing with many fingers passes nothing: care is not force.
//
// The cups already broadcast all five finger values ("C{cup},{thumb..little}"),
// so this logic can move into the bowl firmware without new hardware.

interface ElementSpec {
  name: string;
  hanja: string;
  finger: string;
  rgb: [number, number, number];
  tone: number; // 오음: Earth 宮, Metal 商, Wood 角, Fire 徵, Water 羽
  dir: number | null; // bowl direction in radians (canvas, y down); null = centre
}

const EL: ElementSpec[] = [
  { name: 'Wood', hanja: '木', finger: 'thumb', rgb: [61, 220, 132], tone: 329.63, dir: 0 },
  { name: 'Fire', hanja: '火', finger: 'index', rgb: [255, 77, 61], tone: 392.0, dir: Math.PI / 2 },
  { name: 'Earth', hanja: '土', finger: 'middle', rgb: [255, 197, 49], tone: 261.63, dir: null },
  { name: 'Metal', hanja: '金', finger: 'ring', rgb: [244, 240, 230], tone: 293.66, dir: Math.PI },
  { name: 'Water', hanja: '水', finger: 'little', rgb: [91, 134, 255], tone: 440.0, dir: -Math.PI / 2 },
];
const el = (i: number): ElementSpec => EL[((i % 5) + 5) % 5]!;
const generates = (e: number): number => (e + 1) % 5; // the element e feeds
const controls = (e: number): number => (e + 2) % 5; // the element e controls
const label = (e: number): string => `${el(e).name} ${el(e).hanja}`;
const rgba = (e: number, a: number): string => {
  const [r, g, b] = el(e).rgb;
  return `rgba(${r},${g},${b},${Math.max(0, Math.min(1, a))})`;
};
const PURPLE = 'rgba(173,85,255,';

// ---------- state ----------

interface BotPlan { pad: number; at: number; until: number }

interface Seat {
  name: string;
  angle: number; // radians, canvas (y down); seats run clockwise A -> B -> C
  keys: string[];
  pointers: Map<number, number>; // pointerId -> pad
  keyPads: Set<number>;
  botPads: Set<number>;
  auto: boolean;
  sig: string;
  since: number;
  consumed: boolean;
  buzz: number; // time of last arrival buzz
  cross: number; // time of last crossing flash
  squeeze: boolean;
  plan: BotPlan | null;
  statusEl: HTMLElement;
}

interface Gift {
  el: number;
  from: number;
  to: number;
  phase: 'travel' | 'waiting';
  t0: number; // phase start
  strength: number;
}

const params = {
  mode: 'relay' as 'relay' | 'sync',
  travel: 2.5,
  hold: 1.2,
  window: 10,
  guide: true,
  sound: false,
  careless: false,
};

const stats = { passes: 0, cycles: 0, crossings: 0, lost: 0, chain: 0, longest: 0 };
const lit: number[] = [-1e9, -1e9, -1e9, -1e9, -1e9]; // time each bowl light was last given
const MARK_FADE = 40; // communal mark fades over 40 s
let given = new Set<number>();
let gift: Gift | null = null;
let bloomAt = -1e9;
let inTune: { el: number; at: number } | null = null;
let idleSince = 0;

const now = (): number => performance.now() / 1000;

// ---------- DOM ----------

const canvas = document.getElementById('table') as HTMLCanvasElement;
const ctx = canvas.getContext('2d')!;
const seatsEl = document.getElementById('seats')!;
const logEl = document.getElementById('log')!;
const statsEl = document.getElementById('stats')!;

const SEAT_DEFS: Array<[string, number, string[]]> = [
  ['A', Math.PI / 2, ['z', 'x', 'c', 'v', 'b']],
  ['B', (Math.PI * 7) / 6, ['q', 'w', 'e', 'r', 't']],
  ['C', (Math.PI * 11) / 6, ['y', 'u', 'i', 'o', 'p']],
];

const seats: Seat[] = SEAT_DEFS.map(([name, angle, keys], i) => {
  const card = document.createElement('div');
  card.className = 'seat';
  card.innerHTML = `
    <div class="seat-head"><b>Seat ${name}</b><span>keys ${keys.join(' ').toUpperCase()}</span></div>
    <div class="status">waiting</div>
    <label class="chk"><input type="checkbox" data-auto="${i}" /> auto hand</label>`;
  seatsEl.appendChild(card);
  const seat: Seat = {
    name, angle, keys,
    pointers: new Map(), keyPads: new Set(), botPads: new Set(),
    auto: false, sig: '', since: 0, consumed: false,
    buzz: -1e9, cross: -1e9, squeeze: false, plan: null,
    statusEl: card.querySelector('.status') as HTMLElement,
  };
  card.querySelector<HTMLInputElement>('input')!.addEventListener('change', (e) => {
    seat.auto = (e.target as HTMLInputElement).checked;
    if (!seat.auto) { seat.plan = null; seat.botPads.clear(); }
  });
  return seat;
});
const next = (i: number): number => (i + 1) % seats.length;

function pressed(s: Seat): Set<number> {
  const out = new Set<number>(s.keyPads);
  for (const p of s.pointers.values()) out.add(p);
  for (const p of s.botPads) out.add(p);
  return out;
}

/** The single pad a seat is holding, or -1 (none, or more than one finger). */
function single(s: Seat): number {
  const p = pressed(s);
  return p.size === 1 ? [...p][0]! : -1;
}

// ---------- log + sound ----------

const log: string[] = [];
function note(text: string): void {
  const t = new Date();
  const stamp = `${String(t.getMinutes()).padStart(2, '0')}:${String(t.getSeconds()).padStart(2, '0')}`;
  log.unshift(`<span class="t">${stamp}</span> ${text}`);
  log.length = Math.min(log.length, 14);
  logEl.innerHTML = log.map((l) => `<li>${l}</li>`).join('');
}

let ac: AudioContext | null = null;
function tone(freq: number, dur = 0.9, gain = 0.1, delay = 0): void {
  if (!params.sound) return;
  try {
    ac ??= new AudioContext();
    const t = ac.currentTime + delay;
    const o = ac.createOscillator();
    const g = ac.createGain();
    o.type = 'sine';
    o.frequency.value = freq;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(gain, t + 0.03);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(ac.destination);
    o.start(t);
    o.stop(t + dur + 0.05);
  } catch { /* audio unavailable: silent */ }
}

// ---------- the relay ----------

function give(e: number, t: number): void {
  lit[e] = t;
  given.add(e);
  if (given.size === 5) {
    stats.cycles++;
    bloomAt = t;
    note('<b>The cycle is whole.</b> Five elements given, three hands. The bowl answers.');
    [2, 3, 0, 1, 4].forEach((k, j) => tone(el(k).tone, 1.6, 0.08, j * 0.18));
    given = new Set<number>();
  }
}

function launch(e: number, from: number, t: number, strength: number): Gift {
  return { el: e, from, to: next(from), phase: 'travel', t0: t, strength };
}

function endFlow(t: number, why: string): void {
  if (gift) note(why);
  gift = null;
  stats.chain = 0;
  given = new Set<number>();
  idleSince = t;
  for (const s of seats) s.consumed = true; // current holds must release before a new offer
}

function stepRelay(t: number): void {
  if (!gift) {
    for (let i = 0; i < seats.length; i++) {
      const s = seats[i]!;
      const p = single(s);
      if (p >= 0 && !s.consumed && t - s.since >= params.hold) {
        s.consumed = true;
        gift = launch(p, i, t, 1);
        give(p, t);
        stats.chain = 0;
        note(`Seat ${s.name} offers <b style="color:${rgba(p, 1)}">${label(p)}</b> to seat ${seats[next(i)]!.name}.`);
        tone(el(p).tone);
        return;
      }
    }
    return;
  }

  if (gift.phase === 'travel') {
    if ((t - gift.t0) / params.travel >= 1) {
      gift.phase = 'waiting';
      gift.t0 = t;
      seats[gift.to]!.buzz = t;
      tone(el(gift.el).tone, 0.5, 0.06);
    }
    return;
  }

  // waiting at the receiver
  const r = seats[gift.to]!;
  const frac = (t - gift.t0) / params.window;
  if (frac >= 1 || gift.strength <= 0.05) {
    stats.lost++;
    endFlow(t, `The ${label(gift.el)} light waited at seat ${r.name} and sank into the bowl.`);
    return;
  }
  const p = single(r);
  const heldFor = t - Math.max(r.since, gift.t0);
  if (p < 0 || r.consumed || heldFor < params.hold) return;

  if (p === generates(gift.el)) {
    r.consumed = true;
    const from = gift.el;
    stats.passes++;
    stats.chain++;
    stats.longest = Math.max(stats.longest, stats.chain);
    note(`Seat ${r.name} receives ${label(from)} and passes <b style="color:${rgba(p, 1)}">${label(p)}</b> (${el(p).finger}) to seat ${seats[next(gift.to)]!.name}.`);
    tone(el(p).tone);
    gift = launch(p, gift.to, t, Math.min(1, gift.strength + 0.25)); // passing renews the light
    give(p, t);
  } else if (p === controls(gift.el)) {
    r.consumed = true;
    r.cross = t;
    seats[gift.from]!.cross = t;
    stats.crossings++;
    gift.strength -= 0.4;
    note(`<b>Crossing.</b> ${label(gift.el)} controls ${label(p)} (상극): the flow stalls at seat ${r.name}.`);
    tone(el(gift.el).tone, 0.35, 0.07);
    tone(el(p).tone * 1.06, 0.35, 0.07, 0.05);
  }
}

function stepSync(t: number): void {
  const ps = seats.map(single);
  const first = ps[0]!;
  const allSame = first >= 0 && ps.every((p) => p === first);
  const ready = allSame && seats.every((s) => !s.consumed && t - s.since >= params.hold);
  if (ready) {
    for (const s of seats) s.consumed = true;
    inTune = { el: first, at: t };
    lit[first] = t;
    note(`In tune: all three hold <b style="color:${rgba(first, 1)}">${label(first)}</b>. The bowl fills with one colour.`);
    tone(el(first).tone, 1.4, 0.1);
  }
}

// ---------- auto hands ----------

function stepBots(t: number): void {
  const humans = seats.filter((s) => !s.auto);
  for (let i = 0; i < seats.length; i++) {
    const s = seats[i]!;
    if (!s.auto) continue;
    if (!s.plan) {
      let pad = -1;
      let delay = 0.7 + Math.random() * 1.3;
      if (params.mode === 'relay') {
        if (gift && gift.phase === 'waiting' && gift.to === i) {
          const e = gift.el;
          pad = params.careless && Math.random() < 0.25 ? controls(e) : generates(e);
        } else if (!gift && humans.length === 0 && i === 0 && t - idleSince > 2.5) {
          pad = Math.floor(Math.random() * 5);
          delay = 0.3;
        }
      } else {
        const lead = humans.map(single).find((p) => p >= 0);
        if (lead !== undefined) pad = lead;
        else if (humans.length === 0 && i === 0 && t - idleSince > 4) { pad = Math.floor(Math.random() * 5); idleSince = t; }
        else if (humans.length === 0) { const p0 = single(seats[0]!); if (p0 >= 0) pad = p0; }
      }
      if (pad >= 0) s.plan = { pad, at: t + delay, until: t + delay + params.hold + 0.5 };
    }
    if (s.plan) {
      if (t >= s.plan.until) { s.botPads.clear(); s.plan = null; }
      else if (t >= s.plan.at && !s.botPads.has(s.plan.pad)) { s.botPads.clear(); s.botPads.add(s.plan.pad); }
    }
  }
}

// ---------- update ----------

function update(t: number): void {
  for (const s of seats) {
    const p = pressed(s);
    const sig = [...p].sort().join(',');
    if (sig !== s.sig) { s.sig = sig; s.since = t; s.consumed = false; }
    s.squeeze = p.size >= 3;
  }
  stepBots(t);
  if (params.mode === 'relay') stepRelay(t);
  else stepSync(t);
  renderStatus(t);
}

function renderStatus(t: number): void {
  seats.forEach((s, i) => {
    let msg = '';
    if (params.mode === 'relay') {
      if (gift && gift.to === i && gift.phase === 'waiting') {
        const g = generates(gift.el);
        const left = Math.max(0, params.window - (t - gift.t0));
        msg = `<b style="color:${rgba(gift.el, 1)}">${label(gift.el)}</b> arrived from seat ${seats[gift.from]!.name}. Receive with <b style="color:${rgba(g, 1)}">${label(g)}</b> (${el(g).finger}) to pass it on. <span class="dim">${left.toFixed(0)} s</span>`;
      } else if (gift && gift.to === i) {
        msg = `<b style="color:${rgba(gift.el, 1)}">${label(gift.el)}</b> is on its way from seat ${seats[gift.from]!.name}.`;
      } else if (gift && gift.from === i && gift.phase === 'travel') {
        msg = `You gave <b style="color:${rgba(gift.el, 1)}">${label(gift.el)}</b>. Watch seat ${seats[gift.to]!.name}.`;
      } else if (!gift) {
        msg = 'Hold one finger to offer its element to the next person.';
      } else {
        msg = '<span class="dim">The light is elsewhere. Watch where it goes.</span>';
      }
    } else {
      msg = 'Hold the same finger as the other two.';
    }
    if (s.squeeze) msg += '<br><span class="warn">Squeezing with many fingers passes nothing. One finger, lightly.</span>';
    if (s.statusEl.innerHTML !== msg) s.statusEl.innerHTML = msg;
  });
  const html = params.mode === 'relay'
    ? `<span>passes <b>${stats.passes}</b></span><span>whole cycles <b>${stats.cycles}</b></span><span>longest chain <b>${stats.longest}</b></span><span>crossings <b>${stats.crossings}</b></span><span>sank <b>${stats.lost}</b></span>`
    : `<span>in tune <b>${inTune ? label(inTune.el) : '-'}</b></span>`;
  if (statsEl.innerHTML !== html) statsEl.innerHTML = html;
}

// ---------- drawing ----------

let S = 600;
let dpr = 1;

function resize(): void {
  const w = Math.min(canvas.parentElement!.clientWidth, 680);
  S = w;
  dpr = Math.min(2, window.devicePixelRatio || 1);
  canvas.style.width = `${w}px`;
  canvas.style.height = `${w}px`;
  canvas.width = Math.round(w * dpr);
  canvas.height = Math.round(w * dpr);
}

const geo = () => ({ c: S / 2, R: S * 0.34, rc: S * 0.085, rb: S * 0.16 });
const SPREAD = (Math.PI * 260) / 180; // pads wrap the outer side of the cup
const PAD_GAP = 0.07;

function seatCentre(i: number, t: number): [number, number] {
  const { c, R } = geo();
  const s = seats[i]!;
  const b = Math.max(0, 1 - (t - s.buzz) / 0.6);
  const jx = b * Math.sin(t * 90) * S * 0.006;
  const jy = b * Math.cos(t * 77) * S * 0.006;
  return [c + Math.cos(s.angle) * R + jx, c + Math.sin(s.angle) * R + jy];
}

function padArc(i: number, pad: number): [number, number] {
  const s = seats[i]!;
  const start = s.angle - SPREAD / 2;
  const w = SPREAD / 5;
  return [start + pad * w + PAD_GAP, start + (pad + 1) * w - PAD_GAP];
}

function drawBowl(t: number): void {
  const { c, rb } = geo();
  // water ring
  ctx.lineWidth = S * 0.006;
  ctx.strokeStyle = 'rgba(91,134,255,0.35)';
  ctx.beginPath(); ctx.arc(c, c, rb, 0, Math.PI * 2); ctx.stroke();
  ctx.fillStyle = 'rgba(10,13,17,0.9)';
  ctx.beginPath(); ctx.arc(c, c, rb * 0.96, 0, Math.PI * 2); ctx.fill();

  const bloom = Math.max(0, 1 - (t - bloomAt) / 5);
  const level = (e: number) => Math.max(bloom, Math.max(0, 1 - (t - lit[e]!) / MARK_FADE));
  const any = EL.some((_, e) => level(e) > 0.02);

  // idle purple breath, 6 per minute
  const breath = 0.5 - 0.5 * Math.cos((Math.PI * 2 * t) / 10);
  if (!any) {
    const g = ctx.createRadialGradient(c, c, 0, c, c, rb * 0.8);
    g.addColorStop(0, `${PURPLE}${0.12 + 0.22 * breath})`);
    g.addColorStop(1, `${PURPLE}0)`);
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(c, c, rb * 0.9, 0, Math.PI * 2); ctx.fill();
  }

  // five direction lights: Wood E, Fire S, Metal W, Water N as arcs; Earth at the centre
  const spin = bloom > 0 ? (t - bloomAt) * 0.8 : 0;
  EL.forEach((spec, e) => {
    const a = level(e);
    if (a <= 0.01) return;
    if (spec.dir === null) {
      const g = ctx.createRadialGradient(c, c, 0, c, c, rb * 0.42);
      g.addColorStop(0, rgba(e, 0.85 * a));
      g.addColorStop(1, rgba(e, 0));
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(c, c, rb * 0.45, 0, Math.PI * 2); ctx.fill();
    } else {
      const d = spec.dir + spin;
      ctx.lineCap = 'round';
      ctx.lineWidth = S * 0.02;
      ctx.strokeStyle = rgba(e, 0.25 * a);
      ctx.beginPath(); ctx.arc(c, c, rb * 0.68, d - 0.5, d + 0.5); ctx.stroke();
      ctx.lineWidth = S * 0.008;
      ctx.strokeStyle = rgba(e, 0.95 * a);
      ctx.beginPath(); ctx.arc(c, c, rb * 0.68, d - 0.42, d + 0.42); ctx.stroke();
    }
  });

  if (params.mode === 'sync' && inTune) {
    const a = Math.max(0, 1 - (t - inTune.at) / 6);
    ctx.fillStyle = rgba(inTune.el, 0.35 * a);
    ctx.beginPath(); ctx.arc(c, c, rb * 0.95, 0, Math.PI * 2); ctx.fill();
  }

  if (bloom > 0) {
    ctx.lineWidth = S * 0.01;
    ctx.strokeStyle = `rgba(244,240,230,${0.5 * bloom})`;
    ctx.beginPath(); ctx.arc(c, c, rb * (1.05 + 0.25 * (1 - bloom)), 0, Math.PI * 2); ctx.stroke();
  }
}

function drawFlowGuide(): void {
  const { c, R } = geo();
  ctx.lineWidth = 1;
  ctx.strokeStyle = 'rgba(242,239,233,0.08)';
  ctx.beginPath(); ctx.arc(c, c, R, 0, Math.PI * 2); ctx.stroke();
  // clockwise chevrons halfway between seats
  for (let i = 0; i < seats.length; i++) {
    const a = seats[i]!.angle + Math.PI / 3;
    const x = c + Math.cos(a) * R, y = c + Math.sin(a) * R;
    const tx = -Math.sin(a), ty = Math.cos(a); // clockwise tangent (y down)
    const nx = Math.cos(a), ny = Math.sin(a);
    const k = S * 0.014;
    ctx.strokeStyle = 'rgba(242,239,233,0.25)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(x - tx * k + nx * k, y - ty * k + ny * k);
    ctx.lineTo(x, y);
    ctx.lineTo(x - tx * k - nx * k, y - ty * k - ny * k);
    ctx.stroke();
  }
}

function drawGift(t: number): void {
  if (!gift || params.mode !== 'relay') return;
  const { c, R } = geo();
  const a0 = seats[gift.from]!.angle;
  const span = (Math.PI * 2) / seats.length;
  if (gift.phase === 'travel') {
    const k = Math.min(1, (t - gift.t0) / params.travel);
    const ease = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    const a = a0 + span * ease;
    // trail: a smooth arc that fades behind the head
    const steps = 24;
    for (let j = 0; j < steps; j++) {
      const s0 = a0 + (a - a0) * (j / steps);
      const s1 = a0 + (a - a0) * ((j + 1) / steps);
      ctx.strokeStyle = rgba(gift.el, 0.5 * gift.strength * (j / steps));
      ctx.lineWidth = S * 0.008;
      ctx.lineCap = 'round';
      ctx.beginPath(); ctx.arc(c, c, R, s0, s1); ctx.stroke();
    }
    const x = c + Math.cos(a) * R, y = c + Math.sin(a) * R;
    const g = ctx.createRadialGradient(x, y, 0, x, y, S * 0.04);
    g.addColorStop(0, rgba(gift.el, gift.strength));
    g.addColorStop(1, rgba(gift.el, 0));
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(x, y, S * 0.04, 0, Math.PI * 2); ctx.fill();
  } else {
    const [x, y] = seatCentre(gift.to, t);
    const { rc } = geo();
    const frac = Math.min(1, (t - gift.t0) / params.window);
    const pulse = 0.5 + 0.5 * Math.sin(t * 4);
    ctx.lineWidth = S * 0.006;
    ctx.strokeStyle = rgba(gift.el, (0.35 + 0.4 * pulse) * gift.strength);
    ctx.beginPath(); ctx.arc(x, y, rc * 1.45, 0, Math.PI * 2); ctx.stroke();
    // remaining time as a thin arc
    ctx.lineWidth = 2;
    ctx.strokeStyle = 'rgba(242,239,233,0.35)';
    ctx.beginPath(); ctx.arc(x, y, rc * 1.6, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (1 - frac)); ctx.stroke();
  }
}

function drawCup(i: number, t: number): void {
  const s = seats[i]!;
  const [x, y] = seatCentre(i, t);
  const { rc } = geo();
  const held = pressed(s);
  const waitingHere = params.mode === 'relay' && gift && gift.phase === 'waiting' && gift.to === i;
  const cross = Math.max(0, 1 - (t - s.cross) / 0.9);

  // body
  ctx.fillStyle = '#15130f';
  ctx.beginPath(); ctx.arc(x, y, rc * 0.62, 0, Math.PI * 2); ctx.fill();
  if (waitingHere && gift) {
    const g = ctx.createRadialGradient(x, y, 0, x, y, rc * 0.62);
    g.addColorStop(0, rgba(gift.el, 0.75 * gift.strength));
    g.addColorStop(1, rgba(gift.el, 0.1 * gift.strength));
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(x, y, rc * 0.62, 0, Math.PI * 2); ctx.fill();
  }
  if (cross > 0) {
    ctx.lineWidth = S * 0.006;
    ctx.strokeStyle = `rgba(255,77,61,${0.8 * cross * (0.5 + 0.5 * Math.sin(t * 30))})`;
    ctx.beginPath(); ctx.arc(x, y, rc * 0.7, 0, Math.PI * 2); ctx.stroke();
  }

  // five pads
  const guide = waitingHere && params.guide && gift ? generates(gift.el) : -1;
  for (let p = 0; p < 5; p++) {
    const [a0, a1] = padArc(i, p);
    let alpha = 0.16;
    if (held.has(p)) alpha = 0.95;
    else if (p === guide) alpha = 0.3 + 0.45 * (0.5 + 0.5 * Math.sin(t * 5));
    ctx.lineCap = 'butt';
    ctx.lineWidth = rc * 0.34;
    ctx.strokeStyle = rgba(p, alpha);
    ctx.beginPath(); ctx.arc(x, y, rc * 0.92, a0, a1); ctx.stroke();
    const m = (a0 + a1) / 2;
    ctx.fillStyle = held.has(p) ? '#0a0d11' : 'rgba(242,239,233,0.7)';
    ctx.font = `${Math.round(rc * 0.24)}px Georgia, serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(el(p).hanja, x + Math.cos(m) * rc * 0.92, y + Math.sin(m) * rc * 0.92);
  }

  // seat letter, toward the bowl
  const { c } = geo();
  const ix = c + Math.cos(s.angle) * (geo().R - rc * 1.25);
  const iy = c + Math.sin(s.angle) * (geo().R - rc * 1.25);
  ctx.fillStyle = 'rgba(242,239,233,0.55)';
  ctx.font = `${Math.round(S * 0.022)}px ui-monospace, Menlo, monospace`;
  ctx.fillText(s.name + (s.auto ? ' auto' : ''), ix, iy);
}

function draw(t: number): void {
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, S, S);
  drawFlowGuide();
  drawBowl(t);
  drawGift(t);
  for (let i = 0; i < seats.length; i++) drawCup(i, t);
}

// ---------- input ----------

function hitPad(px: number, py: number, t: number): [number, number] | null {
  const { rc } = geo();
  for (let i = 0; i < seats.length; i++) {
    const [x, y] = seatCentre(i, t);
    const dx = px - x, dy = py - y;
    const d = Math.hypot(dx, dy);
    if (d < rc * 0.55 || d > rc * 1.4) continue;
    const a = Math.atan2(dy, dx);
    const s = seats[i]!;
    const start = s.angle - SPREAD / 2;
    let rel = a - start;
    rel = ((rel % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
    if (rel > SPREAD) continue;
    return [i, Math.min(4, Math.floor(rel / (SPREAD / 5)))];
  }
  return null;
}

function unlockAudio(): void {
  if (params.sound && ac && ac.state === 'suspended') void ac.resume();
}

canvas.addEventListener('pointerdown', (e) => {
  const r = canvas.getBoundingClientRect();
  const hit = hitPad(e.clientX - r.left, e.clientY - r.top, now());
  if (!hit) return;
  e.preventDefault();
  canvas.setPointerCapture(e.pointerId);
  seats[hit[0]]!.pointers.set(e.pointerId, hit[1]);
  unlockAudio();
});
const release = (e: PointerEvent) => { for (const s of seats) s.pointers.delete(e.pointerId); };
canvas.addEventListener('pointerup', release);
canvas.addEventListener('pointercancel', release);

window.addEventListener('keydown', (e) => {
  if (e.repeat || e.metaKey || e.ctrlKey || (e.target as HTMLElement).tagName === 'INPUT') return;
  const k = e.key.toLowerCase();
  for (const s of seats) {
    const p = s.keys.indexOf(k);
    if (p >= 0) { s.keyPads.add(p); unlockAudio(); }
  }
});
window.addEventListener('keyup', (e) => {
  const k = e.key.toLowerCase();
  for (const s of seats) {
    const p = s.keys.indexOf(k);
    if (p >= 0) s.keyPads.delete(p);
  }
});
window.addEventListener('blur', () => { for (const s of seats) { s.keyPads.clear(); s.pointers.clear(); } });

// ---------- controls ----------

function bindRange(id: keyof typeof params, fmt: (v: number) => string): void {
  const input = document.getElementById(`p-${id}`) as HTMLInputElement;
  const out = document.getElementById(`v-${id}`)!;
  const set = () => { (params[id] as number) = Number(input.value); out.textContent = fmt(Number(input.value)); };
  input.addEventListener('input', set);
  set();
}
bindRange('travel', (v) => `${v.toFixed(1)} s`);
bindRange('hold', (v) => `${v.toFixed(1)} s`);
bindRange('window', (v) => `${v.toFixed(0)} s`);

function bindCheck(id: 'guide' | 'sound' | 'careless'): void {
  const input = document.getElementById(`p-${id}`) as HTMLInputElement;
  input.checked = params[id];
  input.addEventListener('change', () => {
    params[id] = input.checked;
    if (id === 'sound' && input.checked) { ac ??= new AudioContext(); void ac.resume(); }
  });
}
bindCheck('guide');
bindCheck('sound');
bindCheck('careless');

function reset(): void {
  gift = null;
  given = new Set<number>();
  inTune = null;
  bloomAt = -1e9;
  lit.fill(-1e9);
  Object.assign(stats, { passes: 0, cycles: 0, crossings: 0, lost: 0, chain: 0, longest: 0 });
  idleSince = now();
  for (const s of seats) { s.plan = null; s.botPads.clear(); s.consumed = true; }
  log.length = 0;
  logEl.innerHTML = '';
}

document.getElementById('p-mode')!.addEventListener('change', (e) => {
  params.mode = (e.target as HTMLSelectElement).value as 'relay' | 'sync';
  reset();
  note(params.mode === 'relay'
    ? 'Relay: receive, hold, pass. A group is read by how it feeds one another.'
    : 'Synchrony, for comparison: the bowl answers only when all three hold the same element.');
});
document.getElementById('reset')!.addEventListener('click', reset);
document.getElementById('demo')!.addEventListener('click', () => {
  document.querySelectorAll<HTMLInputElement>('input[data-auto]').forEach((cb, i) => {
    cb.checked = true;
    seats[i]!.auto = true;
  });
  idleSince = now() - 3;
});

// ---------- loop ----------

resize();
new ResizeObserver(resize).observe(canvas.parentElement!);
idleSince = now();
note('Relay: receive, hold, pass. Hold one finger to offer its element to the next person.');
function frame(): void {
  const t = now();
  update(t);
  draw(t);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

// test hook for headless checks
(window as unknown as { __relay: unknown }).__relay = { seats, stats, params, get gift() { return gift; } };
