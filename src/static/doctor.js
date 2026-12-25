// The doctor page. It shows what the server sends. It has no rules.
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

$("case-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("save").disabled = true;
  // For a date such as 30 February, the browser gives an empty value.
  // Send a wrong date instead, so the server can refuse it.
  const date = $("earliest");
  try {
    showMessage($("message"), await ask("/api/cases", {
      patient_id: $("patient").value,
      visit_type: $("case").value,
      earliest_return_date: date.validity.badInput ? "wrong date" : date.value,
    }));
  } catch {
    showMessage($("message"), NO_ANSWER);
  }
  $("save").disabled = false;
});

// An old message must not stay after the doctor changes something
$("case-form").addEventListener("input", () => showMessage($("message"), null));

async function start() {
  for (const patient of await ask("/api/patients")) {
    $("patient").append(new Option(patient.name, patient.id));
  }
  for (const item of await ask("/api/cases")) {
    $("case").append(new Option(`${item.visit_type_ar} · ${item.visit_type}`, item.visit_type));
  }
}
start().catch(() => showMessage($("message"), NO_ANSWER));
