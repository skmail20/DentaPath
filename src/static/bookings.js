// The clinic's bookings page. It shows what the server sends. It has no rules, and it only reads.
const $ = (id) => document.getElementById(id);

// This text is only for when the server does not answer. All other messages come from the server.
const NO_ANSWER = { ar: "تعذّر الاتصال بالخادم. الرجاء المحاولة مرة أخرى.", en: "The server did not answer. Please try again." };

async function ask(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(response.status);
  return response.json();
}

// Add an element with this text. Text from the server is never used as HTML.
function add(parent, tag, text, settings) {
  const element = Object.assign(document.createElement(tag), settings);
  element.textContent = text;
  parent.append(element);
  return element;
}

// Arabic first, then English (R18)
function showMessage(message) {
  const box = $("message");
  box.replaceChildren();
  box.hidden = !message;
  if (!message) return;
  add(box, "p", message.ar, { lang: "ar", dir: "rtl" });
  add(box, "p", message.en);
}

function clearList() {
  $("rows").replaceChildren();
  $("list").hidden = true;
}

function showList(result) {
  for (const place of document.querySelectorAll(".date")) place.textContent = result.date;
  for (const place of document.querySelectorAll(".number")) place.textContent = result.bookings.length;
  for (const booking of result.bookings) {
    const row = add($("rows"), "tr", "");
    add(row, "td", booking.start, { className: "time" });
    add(row, "td", booking.end, { className: "time" });
    add(add(row, "td", "", { className: "patient" }), "bdi", booking.patient);
    const visit = add(row, "td", "");
    add(visit, "span", booking.visit_type_ar, { lang: "ar" });
    add(visit, "span", booking.visit_type, { className: "visit-en" });
  }
  $("list").hidden = result.bookings.length === 0;
}

let lastRequest = 0;

// Without a date, the server answers for today (R22)
async function load(date) {
  const request = ++lastRequest;
  clearList(); // the old day must not stay under the new date
  showMessage(null);
  try {
    const query = date === undefined ? "" : "?" + new URLSearchParams({ date });
    const result = await ask("/api/bookings" + query);
    if (request !== lastRequest) return; // another day was chosen while we waited
    if (date === undefined) $("day").value = result.date;
    showMessage(result.message);
    showList(result);
  } catch {
    if (request === lastRequest) showMessage(NO_ANSWER);
  }
}

// For a date such as 30 February, the browser gives an empty value.
// Send a wrong date instead, so the server can refuse it.
$("day").addEventListener("change", () => {
  load($("day").validity.badInput ? "wrong date" : $("day").value);
});

load();
