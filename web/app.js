const el = id => document.getElementById(id);
const shelters = ["B", "C"];
let snapshot, shown = "", busy = false, online = false, version = 0;

const blankets = n => n + (n === 1 ? " blanket" : " blankets");
const items = (n, kind) => n + " " + (n === 1 ? kind.replace(/s$/, "") : kind);
const node = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const shelterName = key => snapshot.shelterNames?.[key] || "Shelter " + key;
const volunteer = id => snapshot.volunteers.find(v => v.id === id);
const volName = id => volunteer(id)?.name || id;
const bundleInfo = id => {
  for (const point of snapshot.points) for (const b of point.bundles) if (b.id === id) return {...b, point: point.name};
};
const describe = id => { const b = bundleInfo(id); return b ? `${items(b.quantity, b.kind)} at ${b.point}` : "a bundle"; };

for (const shelter of shelters) {
  const card = document.createElement("article");
  card.className = "card";
  card.innerHTML = `<div><h3 id="name${shelter}">Shelter ${shelter}</h3><p role="status" id="status${shelter}">Loading offer…</p></div><button id="claim${shelter}" disabled>Claim offer</button>`;
  el("cards").append(card);
  el("claim" + shelter).onclick = () => act("shelter", [shelter]);
}

function actor() { return volunteer(el("actor").value); }
function openBundles() { return snapshot.points.flatMap(p => p.bundles.filter(b => !b.winner)); }

function suggestion(v, from) {
  const fits = snapshot.points.flatMap(p => p.bundles.filter(b => !b.winner && b.quantity <= v.room).map(b => ({...b, point: p.name, same: p.name === from})));
  const next = fits.sort((a, b) => b.same - a.same)[0];
  return next ? `Next open bundle that fits: ${items(next.quantity, next.kind)} at ${next.point}.` : "No other open bundle fits that vehicle.";
}

function paintPoints() {
  const me = actor();
  el("room").textContent = me ? `${me.room} of ${me.capacity} places free in ${me.name}’s vehicle` : "";
  el("points").replaceChildren(...snapshot.points.map(point => {
    const rows = point.bundles.map(b => {
      const taken = Boolean(b.winner), tooBig = me && b.quantity > me.room;
      const button = node("button", {id: "claim-" + b.id, className: "outline", disabled: !online || busy || taken || !me || tooBig,
        textContent: taken ? "Claimed" : `Claim as ${me?.name ?? "…"}`});
      button.setAttribute("aria-label", `${button.textContent}: ${items(b.quantity, b.kind)} at ${point.name}`);
      button.onclick = () => act("pickup", b.id);
      const note = taken ? `Claimed by ${volName(b.winner)}` : tooBig ? `Too big for ${me.name}’s free space` : "Open";
      return node("li", {className: "bundle" + (taken ? " taken" : "")}, node("span", {}, node("b", {textContent: items(b.quantity, b.kind)}), node("small", {textContent: note})), button);
    });
    return node("article", {className: "card point"}, node("div", {className: "pointHead"}, node("h3", {textContent: point.name}),
      node("p", {textContent: `${point.available} of ${point.donated} items still here · ${point.claimed} claimed`})), node("ul", {className: "bundles"}, ...rows));
  }));
  const fire = openBundles().length * (snapshot.volunteers.length - 1);
  const pair = pairRace();
  el("pairRace").disabled = !online || busy || !pair;
  el("stress").disabled = !online || busy || !fire;
  el("stress").textContent = fire ? `Fire ${fire} claims at once` : "Fire many claims at once";
}

function pairRace() {
  const two = snapshot.volunteers.filter(v => v.id !== snapshot.driver).sort((a, b) => b.capacity - a.capacity).slice(0, 2);
  const bundle = openBundles().find(b => two.every(v => b.quantity <= v.room));
  return two.length === 2 && bundle ? {two, bundle} : null;
}

function paintProof() {
  const ok = snapshot.checks.every(c => c.ok);
  el("proofBadge").textContent = ok ? "Accounted for" : "Mismatch";
  el("proofBadge").className = "pill " + (ok ? "good" : "bad");
  el("proofSummary").textContent = ok ? "Every item is accounted for: " + snapshot.checks.at(-1).detail : "Something does not add up. Open the checks below.";
  el("checks").replaceChildren(...snapshot.checks.map(c => node("li", {className: c.ok ? "ok" : "fail"}, node("span", {textContent: (c.ok ? "✓ " : "✗ ") + c.label}), node("small", {textContent: c.detail}))));
}

function ledgerLine(e) {
  const who = e.who.includes("#") || ["A", "B", "C"].includes(e.who) ? shelterName(e.who.split("#").pop()) : volName(e.who);
  switch (e.kind) {
    case "run_loaded": return `${who}’s van left with ${blankets(e.qty)}.`;
    case "pickup_claimed": return `${who} claimed ${describe(e.ref)}.`;
    case "request_changed": return `${who} now needs ${blankets(e.qty)}. The rest was offered to other shelters.`;
    case "surplus_claimed": return `${who} claimed ${blankets(e.qty)} of surplus.`;
    case "delivered": return `${volName(e.who)} delivered ${blankets(e.qty)} to ${shelterName(e.ref.split("#").pop())}.`;
    default: return `${who}: ${e.kind}`;
  }
}

function paintLedger() {
  el("ledger").replaceChildren(...snapshot.ledger.map(e => node("li", {}, node("time", {textContent: new Date(e.t).toLocaleTimeString()}), ledgerLine(e))));
}

function paint() {
  const select = el("actor");
  if (snapshot) {
    const key = JSON.stringify(snapshot);
    if (!select.options.length || select.dataset.run !== snapshot.id) {
      select.replaceChildren(...snapshot.volunteers.map(v => node("option", {value: v.id, textContent: v.name})));
      select.dataset.run = snapshot.id;
      select.value = snapshot.volunteers.find(v => v.id !== snapshot.driver)?.id;
    }
    select.disabled = !online || busy;
    const focused = document.activeElement?.id;
    if (key !== shown || busy) { paintPoints(); paintProof(); paintLedger(); shown = busy ? "" : key; }
    else paintPoints();
    if (focused && document.activeElement?.id !== focused) el(focused)?.focus();
  }
  paintDelivery();
  el("reset").disabled = !online || busy;
}

function paintDelivery() {
  const complete = snapshot?.onboard === 0;
  const closed = Boolean(snapshot?.winner);
  const waiting = !snapshot?.quantity;
  for (const shelter of shelters) {
    const button = el("claim" + shelter);
    button.disabled = !online || busy || waiting || closed;
    button.textContent = closed ? (shelter === snapshot.winner ? "Confirmed" : "Offer closed") : "Claim offer";
    if (snapshot) {
      el("name" + shelter).textContent = shelterName(shelter);
      const received = snapshot.stops.find(stop => stop.shelter === shelter && stop.delivered);
      const status = received ? `${blankets(received.quantity)} delivered`
        : complete ? "Offer closed" : waiting ? "Waiting for a surplus offer" : !closed
        ? `New offer · ${blankets(snapshot.quantity)} available` : shelter === snapshot.winner
        ? `${blankets(snapshot.quantity)} reserved` : "Already claimed by the other shelter";
      const notice = el("status" + shelter);
      if (notice.textContent !== status) notice.textContent = status;
    }
  }
  el("race").disabled = !online || busy || waiting || closed;
  if (!snapshot) return;
  const driver = volName(snapshot.driver);
  el("nameA").textContent = shelterName("A");
  el("routeTitle").textContent = `${driver}’s route`;
  el("reduce").disabled = !online || busy || !waiting || snapshot.requestDelivered;
  const input = el("needed");
  input.disabled = el("reduce").disabled;
  if (input.dataset.run !== snapshot.id || !waiting || snapshot.requestDelivered) {
    input.value = snapshot.needed;
    input.max = snapshot.onboard + snapshot.delivered;
    input.dataset.run = snapshot.id;
  }
  el("needA").textContent = snapshot.requestDelivered ? `${blankets(snapshot.needed)} delivered` : `Requested ${blankets(snapshot.needed)}`;
  el("offerStatus").textContent = !online ? "Disconnected" : waiting ? "En route" : closed ? "Claimed" : "Open offer";
  el("qty").textContent = waiting ? `${blankets(snapshot.needed)} for ${shelterName("A")}` : `${snapshot.quantity} surplus blanket${snapshot.quantity === 1 ? "" : "s"}`;
  el("offerText").textContent = waiting ? `${driver} is en route with the full request on board.` : closed ? `Assigned to ${shelterName(snapshot.winner)} on ${driver}’s route.`
    : `On board with ${driver} and available for one shelter to claim.`;
  if (complete) {
    el("offerStatus").textContent = online ? "Route complete" : "Disconnected";
    el("qty").textContent = `${blankets(snapshot.delivered)} delivered`;
    el("offerText").textContent = `${driver} has confirmed every handoff.`;
  } else if (snapshot.stops.some(stop => stop.delivered && stop.index !== 0)) {
    el("offerStatus").textContent = online ? "En route" : "Disconnected";
    el("qty").textContent = `${blankets(snapshot.onboard)} remaining`;
    el("offerText").textContent = `Next stop: ${shelterName("A")}`;
  }
  for (const key of ["onboard", "delivered", "surplus"]) {
    const counter = el(key);
    if (counter.textContent !== String(snapshot[key])) counter.textContent = snapshot[key];
  }
  const list = el("stops");
  const routeKey = JSON.stringify([snapshot.id, snapshot.stops, busy, online]);
  if (list.dataset.route === routeKey) return;
  list.dataset.route = routeKey;
  list.replaceChildren(...snapshot.stops.map(stop => {
    const name = shelterName(stop.shelter);
    const details = node("div", {}, name, node("small", {textContent: blankets(stop.quantity)}));
    const action = stop.delivered
      ? node("strong", {className: "received", textContent: "✓ Delivered"})
      : node("button", {textContent: "Confirm delivery", disabled: busy || !online});
    if (!stop.delivered) {
      action.setAttribute("aria-label", `Confirm delivery of ${blankets(stop.quantity)} to ${name}`);
      action.onclick = () => act("deliver", stop);
    }
    return node("li", {className: "stop"}, details, action);
  }));
}

async function refresh() {
  const seq = ++version;
  try {
    const response = await fetch("/api/state", {cache: "no-store"});
    if (!response.ok) throw Error();
    const data = await response.json();
    if (seq !== version) return;
    if (!online || snapshot?.id !== data.id) el("feedback").textContent = "";
    snapshot = data;
    online = true;
  } catch {
    if (seq !== version) return;
    online = false;
    el("feedback").textContent = "Connection lost. Reconnecting…";
  }
  paint();
}

async function post(path, body) {
  const response = await fetch(path, {method: "POST", headers: {"X-Dispatch-Demo": "1", "Content-Type": "application/json"}, body: JSON.stringify(body)});
  const data = await response.json();
  if (!response.ok && ![400, 403, 409, 503].includes(response.status)) throw Error();
  return {status: response.status, ...data};
}

function pickupMessage(result, v, bundleId) {
  v = volunteer(v.id) || v;
  const before = describe(bundleId);
  if (result.status === 200) return `${v.name} will pick up ${before}.`;
  if (result.message === "Already claimed") return `${volName(result.winner)} claimed it first. ${suggestion(v, bundleInfo(bundleId)?.point)}`;
  if (result.message === "No room") return `${v.name}’s vehicle has no room for that bundle. ${suggestion(v)}`;
  if (result.message === "Stock changed") return "The stock at that point changed. Check the board and try again.";
  return result.message;
}

async function act(kind, arg) {
  if (busy || !online) return;
  busy = true;
  ++version;
  paint();
  let message;
  const run = snapshot.id;
  try {
    if (kind === "reduce") {
      message = (await post(`/api/reduce-request/${run}`, {needed: el("needed").valueAsNumber})).message;
    } else if (kind === "deliver") {
      message = (await post(`/api/deliver/${run}/${arg.index}/${arg.quantity}`)).message;
    } else if (kind === "pickup") {
      const v = actor();
      const result = await post(`/api/pickup/${run}/${arg}/${v.id}`);
      await refresh(); // build the message from the board as it is now, so suggestions skip what was just taken
      message = pickupMessage(result, v, arg);
    } else if (kind === "pair") {
      const {two, bundle} = pairRace();
      const results = await Promise.all(two.map(async v => [v, await post(`/api/pickup/${run}/${bundle.id}/${v.id}`)]));
      await refresh();
      message = results.map(([v, r]) => `${v.name}: ${pickupMessage(r, v, bundle.id)}`).join(" · ");
    } else if (kind === "stress") {
      const r = await post(`/api/stress/${run}`);
      await refresh();
      message = r.fired ? `${r.fired} claims fired at the same moment: ${r.confirmed} confirmed, ${r.declined} turned away${r.retry ? `, ${r.retry} asked to retry` : ""}. ${snapshot.checks.every(c => c.ok) ? "Nothing was double-booked." : "A check failed. See the panel above."}` : r.message;
    } else if (kind === "shelter") {
      message = (await Promise.all(arg.map(async s => `${shelterName(s)}: ${(await post(`/api/claim/${run}/${s}`)).message}`))).join(" · ");
    } else {
      await post("/api/reset");
      message = `${volName("priya")} is en route with 10 blankets for ${shelterName("A")}. Collection points are restocked.`;
    }
  } catch {
    message = "Request interrupted. Check the board before trying again.";
  }
  await refresh();
  busy = false;
  if (online) el("feedback").textContent = message;
  paint();
}

el("requestForm").onsubmit = event => { event.preventDefault(); act("reduce"); };
el("race").onclick = () => act("shelter", shelters);
el("pairRace").onclick = () => act("pair");
el("stress").onclick = () => act("stress");
el("actor").onchange = () => snapshot && paintPoints();
el("reset").onclick = () => act("reset");
async function poll() {
  if (!busy && !document.hidden) await refresh();
  setTimeout(poll, 2000);
}
poll();
