import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Pair { actor: string; k: number; setup: string; delta: number; ci95: [number, number]; class: string; discordant_instances: number; instances: number }
interface Bench extends StudyData { pairs: Pair[]; instances: string[]; runs: Record<string, string[]>; margin: number }
interface Sel { actor: string; setup: string; k: number }

const ACTORS: Record<string, string> = { "kimi-k2.5": "Kimi-K2.5", "sonnet4.5": "Sonnet-4.5", "qwen3-coder-30b": "Qwen3Coder-30B" };
const SETUPS: Record<string, string> = { "atomic-common": "Atomic", "bash-search": "NLSearch", "bash-hypo": "HypoTrack", "bash-scratchpad": "Scratchpad", "py-interface": "Python" };
const PREF_KEY = "study-116-bench";
const DEFAULT: Sel = { actor: "kimi-k2.5", setup: "bash-search", k: 5 };
const CLAIM_IDS = ["C1", "C3", "C4", "C5", "C6", "C7"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmt = (x: number) => (x > 0 ? "+" : x < 0 ? "-" : "") + Math.abs(x).toFixed(3);
const svgNS = "http://www.w3.org/2000/svg";

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}
function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(svgNS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

let data: Bench;
let sel: Sel = { ...DEFAULT };
let pinned: Sel | null = null;
let playback: Playback | null = null;

const findPair = (s: Sel) => data.pairs.find((p) => p.actor === s.actor && p.setup === s.setup && p.k === s.k)!;

function discordant(s: Sel): { id: string; base: string; treat: string }[] {
  const base = data.runs[`${s.actor}|bashonly`];
  const treat = data.runs[`${s.actor}|${s.setup}`];
  const choose = (n: number, k: number) => { let r = 1; for (let i = 0; i < k; i++) r = (r * (n - i)) / (i + 1); return r; };
  const pk = (cells: string) => { const c = [...cells].filter((x) => x === "1").length; return c >= s.k ? choose(c, s.k) / choose(cells.length, s.k) : 0; };
  return data.instances.map((id, i) => ({ id, base: base[i], treat: treat[i] })).filter((r) => pk(r.treat) !== pk(r.base));
}

function drawChart(): void {
  const rows = data.pairs.filter((p) => p.k === 5);
  const W = 760, left = 230, right = 30, rowH = 26, top = 30, H = top + rows.length * rowH + 40;
  const lo = -0.12, hi = 0.14;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "chart-title chart-desc" });
  s.append(svg("title", { id: "chart-title" }, "pass^5 differences against BashOnly with 95 percent intervals"));
  s.append(svg("desc", { id: "chart-desc" }, rows.map((p) => `${ACTORS[p.actor]} ${SETUPS[p.setup]}: ${fmt(p.delta)}, interval ${fmt(p.ci95[0])} to ${fmt(p.ci95[1])}, ${p.class}`).join("; ")));
  s.append(svg("rect", { x: x(-data.margin), y: top - 8, width: x(data.margin) - x(-data.margin), height: rows.length * rowH + 8, fill: "var(--band)" }));
  for (const t of [-0.1, -0.05, 0, 0.05, 0.1]) {
    s.append(svg("line", { x1: x(t), x2: x(t), y1: top - 8, y2: top + rows.length * rowH, stroke: t === 0 ? "var(--accent)" : "var(--rule)", "stroke-width": t === 0 ? 1.5 : 1 }));
    s.append(svg("text", { x: x(t), y: top + rows.length * rowH + 18, "text-anchor": "middle", "font-size": 11, fill: "var(--muted)" }, t === 0 ? "0" : fmt(t).replace(/0+$/, "")));
  }
  s.append(svg("text", { x: x(0), y: top - 14, "text-anchor": "middle", "font-size": 11, fill: "var(--muted)" }, "tie band ±" + data.margin));
  rows.forEach((p, i) => {
    const y = top + i * rowH + rowH / 2;
    const on = p.actor === sel.actor && p.setup === sel.setup && sel.k === 5;
    const colour = on ? "var(--accent)" : "var(--ink)";
    s.append(svg("text", { x: left - 10, y: y + 4, "text-anchor": "end", "font-size": 12, fill: on ? "var(--accent)" : "var(--ink)" }, `${ACTORS[p.actor]} · ${SETUPS[p.setup]}`));
    s.append(svg("line", { x1: x(p.ci95[0]), x2: x(p.ci95[1]), y1: y, y2: y, stroke: colour, "stroke-width": on ? 3 : 1.5 }));
    s.append(svg("circle", { cx: x(p.delta), cy: y, r: on ? 5 : 4, fill: p.class === "resolved" ? colour : "var(--paper)", stroke: colour, "stroke-width": 1.5 }));
  });
  s.append(svg("text", { x: left, y: H - 4, "font-size": 11, fill: "var(--muted)" }, "filled dot: interval excludes zero (resolved); open dot: unresolved or tie"));
  $("#chart").replaceChildren(s);
}

function pairFacts(s: Sel): HTMLElement {
  const p = findPair(s);
  const dl = el("dl", { class: "pair-list" });
  const add = (k: string, v: string) => { dl.append(el("dt", {}, k), el("dd", {}, v)); };
  add("Pair", `${ACTORS[s.actor]}, ${SETUPS[s.setup]} minus BashOnly, pass^${s.k}`);
  add("Difference", fmt(p.delta));
  add("95% interval", `${fmt(p.ci95[0])} to ${fmt(p.ci95[1])}`);
  add("Class", p.class);
  add("Instances that differ", `${p.discordant_instances} of ${p.instances}`);
  return dl;
}

function cells(tag: string, bits: string): HTMLElement {
  const wrap = el("div", { class: "cells" });
  wrap.append(el("span", { class: "tag" }, tag));
  for (const b of bits) wrap.append(el("span", { class: b === "1" ? "cell on" : "cell" }));
  wrap.setAttribute("aria-label", `${tag}: ${[...bits].filter((b) => b === "1").length} of ${bits.length} runs pass`);
  wrap.setAttribute("role", "img");
  return wrap;
}

function drawStrips(current = -1): void {
  const rows = discordant(sel);
  const box = $("#strips");
  const head = el("div", { class: "strip strip-head" });
  head.append(el("span", {}, "Instance"), el("span", {}, "BashOnly runs"), el("span", {}, `${SETUPS[sel.setup]} runs`));
  box.replaceChildren(head);
  rows.forEach((r, i) => {
    const row = el("div", { class: i === current ? "strip current" : "strip" });
    row.append(el("span", { class: "id" }, r.id), cells("BashOnly", r.base), cells(SETUPS[sel.setup], r.treat));
    box.append(row);
  });
  if (current >= 0) box.children[current + 1]?.scrollIntoView({ block: "nearest" });
}

function drawCompare(): void {
  const box = $("#compare");
  box.replaceChildren();
  if (!pinned) return;
  const grid = el("div", { class: "compare-grid" });
  const a = el("div"); a.append(el("h3", {}, "Pinned"), pairFacts(pinned));
  const b = el("div"); b.append(el("h3", {}, "Open now"), pairFacts(sel));
  grid.append(a, b);
  box.append(grid);
}

function update(): void {
  $("#readout").replaceChildren(pairFacts(sel));
  drawChart();
  drawStrips();
  drawCompare();
  writePrefs(PREF_KEY, sel);
  setupPlayback();
}

function setupPlayback(): void {
  playback?.pause();
  const n = Math.max(1, discordant(sel).length);
  playback = new Playback(n, 900, (i) => drawStrips(i), (state) => {
    $("#playstate").textContent = state;
    $("#play").textContent = state === "playing" ? "Pause" : "Step through";
  });
  $("#playstate").textContent = "paused";
  $("#play").textContent = "Step through";
}

function fillSelect(id: string, options: [string, string][], value: string): void {
  const s = $<HTMLSelectElement>(id);
  s.replaceChildren(...options.map(([v, label]) => { const o = el("option", { value: v }, label); return o; }));
  s.value = value;
}

function render(d: StudyData): void {
  data = d as Bench;
  const saved = readPrefs<Sel>(PREF_KEY, DEFAULT);
  const valid = ACTORS[saved.actor] && SETUPS[saved.setup] && [5, 7, 9].includes(Number(saved.k));
  sel = valid ? { actor: saved.actor, setup: saved.setup, k: Number(saved.k) } : { ...DEFAULT };
  fillSelect("#actor", Object.entries(ACTORS), sel.actor);
  fillSelect("#setup", Object.entries(SETUPS), sel.setup);
  fillSelect("#k", [["5", "pass^5"], ["7", "pass^7"], ["9", "pass^9"]], String(sel.k));
  $("#play").hidden = reducedMotion.matches;
  update();
}

function wire(): void {
  $("#actor").addEventListener("change", (e) => { sel.actor = (e.target as HTMLSelectElement).value; update(); });
  $("#setup").addEventListener("change", (e) => { sel.setup = (e.target as HTMLSelectElement).value; update(); });
  $("#k").addEventListener("change", (e) => { sel.k = Number((e.target as HTMLSelectElement).value); update(); });
  $("#pin").addEventListener("click", () => {
    pinned = { ...sel };
    $("#pin").setAttribute("aria-pressed", "true");
    drawCompare();
  });
  $("#play").addEventListener("click", () => {
    const state = $("#playstate").textContent;
    if (state === "playing") { playback?.pause(); return; }
    if (state === "done") playback?.reset();
    playback?.play();
  });
  $("#export").addEventListener("click", () => {
    const list = pinned ? [pinned, sel] : [sel];
    const comparisons = list.map((s) => {
      const p = findPair(s);
      return { actor: s.actor, setup: s.setup, k: s.k, delta: p.delta, ci95: p.ci95, class: p.class, discordant: discordant(s).map((r) => r.id) };
    });
    downloadJson(`study-116-comparison-${sel.actor}-${sel.setup}-k${sel.k}.json`, { comparisons }, data, CLAIM_IDS);
  });
  $("#open-example").addEventListener("click", () => {
    if (!data) return;
    sel = { ...DEFAULT };
    fillSelect("#actor", Object.entries(ACTORS), sel.actor);
    fillSelect("#setup", Object.entries(SETUPS), sel.setup);
    fillSelect("#k", [["5", "pass^5"], ["7", "pass^7"], ["9", "pass^9"]], "5");
    update();
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    if (!Array.isArray((d as Bench).pairs) || typeof (d as Bench).runs !== "object") throw new Error("unexpected data shape");
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

wire();
document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
