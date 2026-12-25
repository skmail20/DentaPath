// The patient page. It shows what the server sends. It has no rules.
const $ = (id) => document.getElementById(id);

// This text is only for when the server does not answer. All other messages come from the server.
const NO_ANSWER = { ar: "تعذّر الاتصال بالخادم. الرجاء المحاولة مرة أخرى.", en: "The server did not answer. Please try again." };

// Send a request to the server. With "data", it is a POST.
async function ask(url, data) {
  const options = data && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  };
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(response.status);
  return response.json();
}

// Arabic first, then English (R18)
function showMessage(box, message) {
  box.replaceChildren();
  box.hidden = !message;
  if (!message) return;
  const ar = document.createElement("p");
  ar.lang = "ar";
  ar.dir = "rtl";
  // Keep dates and times in one piece, left to right, inside the Arabic text (R19)
  for (const part of message.ar.split(/([0-9][0-9:-]+)/)) {
    const piece = document.createElement(/^[0-9]/.test(part) ? "bdi" : "span");
    if (piece.tagName === "BDI") piece.dir = "ltr";
    piece.textContent = part;
    ar.append(piece);
  }
  const en = document.createElement("p");
  en.textContent = message.en;
  box.append(ar, en);
}

const noAnswer = () => showMessage($("result-message"), NO_ANSWER);

function clearTimes() {
  $("times").replaceChildren();
  $("times-form").hidden = true;
  $("book").disabled = true;
}

// Which visit can this patient book, and on which days?
async function loadOffer(afterBooking) {
  const id = $("patient").value;
  const offer = await ask("/api/offer?patient_id=" + encodeURIComponent(id));
  if (id !== $("patient").value) return; // another patient was chosen while we waited
  const canBook = Boolean(offer.visit_type);
  // After a booking, the result message already says what happened
  showMessage($("offer-message"), afterBooking && !canBook ? null : offer.message);
  $("booking").hidden = !canBook;
  if (!canBook) return;
  $("visit-ar").textContent = offer.visit_type_ar;
  $("visit-en").textContent = offer.visit_type;
  $("day").min = offer.first_day;
  $("day").max = offer.last_day;
}

// The available times on the chosen day
async function loadTimes(keepMessage) {
  clearTimes();
  const id = $("patient").value;
  const day = $("day").value;
  if (!day) return;
  const result = await ask("/api/times?" + new URLSearchParams({ patient_id: id, date: day }));
  if (id !== $("patient").value || day !== $("day").value) return;
  if (!keepMessage) showMessage($("result-message"), result.message);
  clearTimes();
  for (const time of result.times) {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "radio";
    input.name = "time";
    input.value = time;
    const text = document.createElement("span");
    text.textContent = time;
    label.append(input, text);
    $("times").append(label);
  }
  $("times-form").hidden = result.times.length === 0;
}

$("patient").addEventListener("change", () => {
  $("booking").hidden = true;
  $("day").value = "";
  clearTimes();
  showMessage($("offer-message"), null);
  showMessage($("result-message"), null);
  loadOffer().catch(noAnswer);
});

$("day").addEventListener("change", () => {
  showMessage($("result-message"), null);
  loadTimes().catch(noAnswer);
});

$("times").addEventListener("change", () => { $("book").disabled = false; });

$("times-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const chosen = document.querySelector("input[name=time]:checked");
  if (!chosen) return;
  $("book").disabled = true;
  $("patient").disabled = true; // wait for the answer before changing the patient
  try {
    const message = await ask("/api/bookings", {
      patient_id: $("patient").value, date: $("day").value, time: chosen.value,
    });
    showMessage($("result-message"), message);
    await loadOffer(true);
    if (!$("booking").hidden) await loadTimes(true);
  } catch {
    noAnswer();
  }
  $("patient").disabled = false;
});

async function start() {
  for (const patient of await ask("/api/patients")) {
    $("patient").append(new Option(patient.name, patient.id));
  }
  await loadOffer();
}
start().catch(noAnswer);
