const el = id => document.getElementById(id);
const shelters = ["B", "C"];
let snapshot, busy = false, online = false, version = 0;

for (const shelter of shelters) {
  const card = document.createElement("article");
  card.className = "card";
  card.innerHTML = `<div><h3>Shelter ${shelter}</h3><p role="status" id="status${shelter}">Loading offer…</p></div><button id="claim${shelter}" aria-label="Claim blankets for Shelter ${shelter}" disabled>Claim offer</button>`;
  el("cards").append(card);
  el("claim" + shelter).onclick = () => act([shelter]);
}

const blankets = n => n + (n === 1 ? " blanket" : " blankets");

function paint() {
  const closed = Boolean(snapshot?.winner);
  const waiting = !snapshot?.quantity;
  for (const shelter of shelters) {
    const button = el("claim" + shelter);
    button.disabled = !online || busy || waiting || closed;
    button.textContent = closed ? (shelter === snapshot.winner ? "Confirmed" : "Offer closed") : "Claim offer";
    if (snapshot) {
      const status = waiting ? "Waiting for a surplus offer" : !closed
        ? `New offer · ${blankets(snapshot.quantity)} available` : shelter === snapshot.winner
        ? `${blankets(snapshot.quantity)} reserved` : "Already claimed by the other shelter";
      const notice = el("status" + shelter);
      if (notice.textContent !== status) notice.textContent = status;
    }
  }
  el("race").disabled = !online || busy || waiting || closed;
  el("reset").disabled = !online || busy;
  if (!snapshot) return;
  el("reduce").disabled = !online || busy || !waiting;
  const input = el("needed");
  input.disabled = el("reduce").disabled;
  if (input.dataset.run !== snapshot.id || !waiting) {
    input.value = snapshot.needed;
    input.max = snapshot.onboard;
    input.dataset.run = snapshot.id;
  }
  el("needA").textContent = `Requested ${blankets(snapshot.needed)}`;
  el("offerStatus").textContent = !online ? "Disconnected" : waiting ? "En route" : closed ? "Claimed" : "Open offer";
  el("qty").textContent = waiting ? `${blankets(snapshot.needed)} for Shelter A` : `${snapshot.quantity} surplus blanket${snapshot.quantity === 1 ? "" : "s"}`;
  el("offerText").textContent = waiting ? "Priya is en route with the full request on board." : closed ? `Assigned to Shelter ${snapshot.winner} on Priya’s route.`
    : "On board with Priya and available for one shelter to claim.";
  for (const key of ["onboard", "surplus"]) el(key).textContent = snapshot[key];
  const nodes = snapshot.stops.map(stop => {
    const row = document.createElement("li");
    row.className = "stop";
    row.textContent = "Shelter " + stop.shelter;
    const count = document.createElement("span");
    count.textContent = blankets(stop.quantity);
    row.append(count);
    return row;
  });
  el("stops").replaceChildren(...nodes);
}

async function refresh() {
  const seq = ++version;
  try {
    const response = await fetch("/api/state", {cache:"no-store"});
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
  const response = await fetch(path, {method:"POST", headers:{"X-Dispatch-Demo":"1","Content-Type":"application/json"}, body:JSON.stringify(body)});
  const data = await response.json();
  if (!response.ok && ![400, 409].includes(response.status)) throw Error();
  return data;
}

async function act(targets) {
  if (busy || !online) return;
  busy = true;
  ++version;
  paint();
  let message;
  try {
    if (targets === "reduce") {
      message = (await post(`/api/reduce-request/${snapshot.id}`, {needed:el("needed").valueAsNumber})).message;
    } else if (targets.length) {
      const run = snapshot.id;
      const results = await Promise.all(targets.map(async shelter => {
        const result = await post(`/api/claim/${run}/${shelter}`);
        return `Shelter ${shelter}: ${result.message}`;
      }));
      message = results.join(" · ");
    } else {
      await post("/api/reset");
      message = "Priya is en route with 10 blankets for Shelter A.";
    }
  } catch {
    message = "Request interrupted. Check the current offer before trying again.";
  }
  await refresh();
  busy = false;
  if (online) el("feedback").textContent = message;
  paint();
}

el("requestForm").onsubmit = event => {
  event.preventDefault();
  act("reduce");
};
el("race").onclick = () => act(shelters);
el("reset").onclick = () => act([]);
async function poll() {
  if (!busy) await refresh();
  setTimeout(poll, 1000);
}
poll();
