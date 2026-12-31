// The specimen's own script: sample content, the room buttons, and a self-test.
const ROOMS = [["Memory","#ff6e8a"],["Loci","#5bc8e8"],["Callosum","#9d7cff"],["Hippocampus","#c9a0dc"],["Probe","#8fffb4"],
  ["Workbench","#afdbdb"],["Lyceum","#a17056"],["Margin","#d1cbba"],["Lodestar","#F5D76E"],["Observatory","#f59056"],
  ["Soma","#8fbf88"],["Theatre","#6d2823"],["Psycheion","#f2aeb1"],["Symposium","#a3b18a"]];
const Q = new URLSearchParams(location.search);
function room(name) {
  const r = ROOMS.find(x => x[0] === name) || ROOMS[0];
  document.documentElement.style.setProperty("--accent", r[1]);
  document.querySelectorAll("#rooms button").forEach(b => b.classList.toggle("on", b.dataset.room === r[0]));
}
document.getElementById("rooms").innerHTML = `<span class="muted">See it in each room:</span> ` +
  ROOMS.map(([n, h]) => `<button class="sp-room" data-room="${n}" style="--dot:${h}" onclick="room('${n}')">${n}</button>`).join("");
room(Q.get("room") || "Lyceum");

const NAMES = ["qwen3-1-7b-hip-thorough","qwen3-1-7b-hip-light","qwen3-1-7b-hip","getting huihui-qwen3-vl","wren-krea2-lora-v3","wren-voice-v4",
  "consolidator-c4","consolidator-c3","consolidator-c2","consolidator-c1","consolidator-v2","wren-voice-v3"];
// a list a keyboard can walk: each row is a button. The chosen one and a live one show their .under line.
document.getElementById("demoRows").innerHTML = NAMES.map((n, i) =>
  `<button class="ui-row picks ${i === 1 ? "sel" : ""} ${i === 0 ? "live" : ""}"><span class="title">${n}</span><span class="when">${i + 1}h ago</span>`
  + `<span class="ui-pill ${i === 0 ? "m-hot" : i === 5 ? "m-bad" : "m-ok"}">${i === 0 ? `<i class="ui-lamp live"></i>training` : i === 5 ? "problem" : "done"}</span>`
  + `<span class="under quiet">Qwen3-1.7B · hippocampus-lessons</span>`
  + (i === 0 ? `<span class="ui-bar under quiet"><i style="width: 42%"></i></span>` : "") + `</button>`).join("");
document.getElementById("demoScroll").innerHTML = NAMES.concat(NAMES).map(n => `<div>${n}</div>`).join("");
const LINES = Array.from({ length: 180 }, (_, i) => `2026-12-30 11:${String(Math.floor(i / 3)).padStart(2, "0")}:${String((i * 20) % 60).padStart(2, "0")}  step ${i * 5}/900  loss ${(1.92 - i * 0.008).toFixed(3)}`);
uiLog(document.getElementById("demoLog"), LINES, { name: "seren-lyceum-training" });

function demoBase() { uiModal({ title: "A title", text: "Whatever the viewer puts here.", foot: [{ label: "Cancel" }, { label: "Do it", kind: "primary", value: true }] }); }
async function demoConfirm() {
  const yes = await uiConfirm({ title: "Delete this bundle?", text: "wren-live-d7b65f44 and its 3 configs go. The 12 runs that name it stay, and lose their baseline.",
                                hint: "This cannot be undone.", yes: "Delete it", no: "Keep it", danger: true });
  document.getElementById("confirmSaid").textContent = yes ? "You said: delete it." : "You said: keep it.";
}
function demoLogModal() { uiLogModal({ title: "seren-memory · log", lines: LINES, name: "seren-memory" }); }
function demoImage() {
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='640' height='360'><rect width='100%' height='100%' fill='%2325252f'/><text x='50%' y='50%' fill='%23a3a3ad' font-family='sans-serif' font-size='22' text-anchor='middle'>the picture</text></svg>`;
  uiImageModal({ title: "wiring-photo.jpg", src: "data:image/svg+xml," + svg, caption: "Kept with the fact seren-soma/wiring. 2 of 5." });
}

// ?selftest=1: press everything, and say in the page title what happened.
async function selftest() {
  const out = {}, $ = s => document.querySelector(s), tick = () => new Promise(r => setTimeout(r, 30));
  const speed = $("#slideSpeed"), range = speed.querySelector('input[type="range"]'), box = speed.querySelector('input[type="number"]');
  let heard = 0; range.addEventListener("change", () => heard++);
  box.value = "317"; box.dispatchEvent(new Event("input", { bubbles: true }));
  out.typed_moves_slider = range.value === "300";
  box.dispatchEvent(new Event("change", { bubbles: true }));
  out.snapped = [box.value, range.value]; out.slider_listeners_told = heard === 1;
  box.value = "5000"; box.dispatchEvent(new Event("change", { bubbles: true })); out.held_to_end = box.value;
  range.value = "450"; range.dispatchEvent(new Event("input", { bubbles: true })); out.slider_moves_box = box.value;

  const t = $("#demoFold"), kids = () => [...t.querySelectorAll('tr.kid[data-of="b2"]')].map(k => k.hidden);
  out.kid_hidden_first = kids();
  t.querySelector('tr[data-kids="b2"] .fold').click(); out.kid_after_open = kids();
  t.querySelector('tr[data-kids="b1"] .fold').click(); out.b1_closed = [...t.querySelectorAll('tr.kid[data-of="b1"]')].every(k => k.hidden);

  const rows = document.querySelectorAll("#demoTools .ui-row.folds");
  rows[0].click(); out.row_opened = !rows[0].nextElementSibling.hidden && rows[0].classList.contains("is-open");
  rows[1].click(); out.row_closed = rows[1].nextElementSibling.hidden;

  const log = $("#demoLog"); out.log_first = log.querySelector(".n").textContent;
  log.querySelector('[data-log="more"]').click(); out.log_more = log.querySelector(".n").textContent;
  out.log_lines_on_show = log.querySelector("pre").textContent.split("\n").length;

  $("#flashOk button").click(); out.flash_gone = !$("#flashOk");

  const dr = document.querySelectorAll("#demoRows .ui-row"), shown = el => getComputedStyle(el.querySelector(".under")).display !== "none";
  out.under_lines = [shown(dr[0]), shown(dr[1]), shown(dr[2])];            // live, chosen, neither
  out.row_is_a_plain_line = [getComputedStyle(dr[2]).borderTopWidth, getComputedStyle(dr[2]).borderBottomWidth, getComputedStyle(dr[2]).borderRadius, getComputedStyle(dr[2]).backgroundColor];
  const well = $("#emptyWell"), eb = well.querySelector(".ui-empty").getBoundingClientRect(), wb = well.getBoundingClientRect();
  out.empty_stands_clear = [Math.round(eb.left - wb.left), Math.round(wb.right - eb.right), Math.round(wb.bottom - eb.bottom)];
  out.empty_footer_hidden = getComputedStyle(well.querySelector("footer")).display;

  const p = uiConfirm({ title: "Sure?", text: "x", yes: "Go", no: "Stay", danger: true }); await tick();
  out.confirm_buttons = [...document.querySelectorAll(".ui-modal-back:not(.sp-flat) footer .btn")].map(b => b.textContent + (b.classList.contains("danger") ? "!" : ""));
  document.querySelector(".ui-modal-back:not(.sp-flat) footer .btn.danger").click(); out.confirm_yes = await p;
  const p2 = uiConfirm({ title: "Sure?" }); await tick();
  document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" })); out.confirm_esc_is_no = (await p2) === false;
  out.no_dialog_left = document.querySelectorAll(".ui-modal-back:not(.sp-flat)").length;
  const m = uiLogModal({ title: "L", lines: LINES }); await tick();
  out.log_modal = !!m.el.querySelector(".ui-log pre"); m.close();

  const cs = (s, p) => getComputedStyle($(s)).getPropertyValue(p).trim();
  out.pill_is_mono_and_round = /mono|Consolas|Menlo/i.test(cs(".ui-pill", "font-family")) && parseFloat(cs(".ui-pill", "border-top-left-radius")) > 50;
  out.badge_is_square_caps = cs(".ui-badge", "text-transform") === "uppercase" && parseFloat(cs(".ui-badge", "border-top-left-radius")) <= 4;
  out.row_height = cs("#demoFold tbody tr:first-child td", "height");
  out.kid_button_height = cs("#demoFold tr.kid .btn", "height");
  document.title = "SELFTEST " + JSON.stringify(out);
}
if (Q.get("selftest")) document.addEventListener("DOMContentLoaded", () => setTimeout(selftest, 100));
if (Q.get("tab")) document.addEventListener("DOMContentLoaded", () => showTab(Q.get("tab")));
