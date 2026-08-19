const $ = (s) => document.querySelector(s);

async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: {"Content-Type": "application/json"},
    ...options
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.message || "Something went wrong.");
  return data;
}

async function loadDashboard() {
  const d = await api("/api/dashboard");
  $("#stat-events").textContent = d.events;
  $("#stat-reg").textContent = d.registrations;
  $("#stat-check").textContent = d.checked_in;
}

async function loadEvents() {
  const events = await api("/api/events");
  const grid = $("#events-grid");
  if (!events.length) {
    grid.innerHTML = `<div class="event-card"><h3>No events yet</h3><p>Create the first EventFlow event.</p></div>`;
    return;
  }
  grid.innerHTML = events.map(e => `
    <article class="event-card">
      <p class="eyebrow">UPCOMING</p>
      <h3>${escapeHtml(e.name)}</h3>
      <p>${escapeHtml(e.description || "Join us for an amazing event.")}</p>
      <div class="event-meta">📅 ${formatDate(e.date)}<br>📍 ${escapeHtml(e.venue)}<br>👥 ${e.registrations}/${e.capacity} registered</div>
      <button class="btn primary" onclick="openRegister(${e.id}, '${escapeAttr(e.name)}')">Register</button>
    </article>
  `).join("");
}

function openRegister(id, name) {
  $("#modal-title").textContent = `Register for ${name}`;
  $("#register-form").elements.event_id.value = id;
  $("#register-message").textContent = "";
  $("#modal").classList.remove("hidden");
}

function closeModal() {
  $("#modal").classList.add("hidden");
  $("#register-form").reset();
}

$("#create-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  try {
    await api("/api/events", {method:"POST", body:JSON.stringify(data)});
    $("#create-message").textContent = "Event published successfully 🎉";
    e.target.reset();
    loadEvents(); loadDashboard();
  } catch (err) {
    $("#create-message").textContent = err.message;
  }
});

$("#register-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  const eventId = data.event_id;
  delete data.event_id;
  try {
    const result = await api(`/api/registration/${eventId}`, {method:"POST", body:JSON.stringify(data)});
    $("#register-message").textContent = `You're registered! 🎉`;
    e.target.reset();

    const ticketResult = $("#ticket-result");
    const qrTarget = $("#ticket-qr");
    qrTarget.innerHTML = "";
    $("#ticket-id-display").textContent = result.ticket_id;

    if (typeof QRCode !== "undefined") {
      new QRCode(qrTarget, {
        text: result.ticket_id,
        width: 190,
        height: 190,
        correctLevel: QRCode.CorrectLevel.M
      });
      ticketResult.classList.remove("hidden");
    } else {
      $("#register-message").textContent += ` Ticket: ${result.ticket_id}`;
    }

    loadEvents(); loadDashboard();
  } catch (err) {
    $("#register-message").textContent = err.message;
  }
});

$("#checkin-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  try {
    const result = await api("/api/checkin", {method:"POST", body:JSON.stringify(data)});
    $("#checkin-message").textContent = `${result.attendee.name} checked in successfully ✅`;
    e.target.reset();
    loadDashboard(); loadEvents();
  } catch (err) {
    $("#checkin-message").textContent = err.message;
  }
});

function formatDate(value) {
  const d = new Date(value);
  return isNaN(d) ? value : d.toLocaleString([], {dateStyle:"medium", timeStyle:"short"});
}
function escapeHtml(v) {
  return String(v).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[c]));
}
function escapeAttr(v) { return escapeHtml(v).replace(/`/g, "&#096;"); }

loadDashboard();
loadEvents();


// QR CAMERA SCANNER
let qrScanner = null;
let scannerRunning = false;
let lastScannedTicket = "";
let lastScanTime = 0;

async function processTicket(ticketId) {
  ticketId = String(ticketId || "").trim().toUpperCase();
  if (!ticketId) return;

  const now = Date.now();
  if (ticketId === lastScannedTicket && now - lastScanTime < 2500) return;
  lastScannedTicket = ticketId;
  lastScanTime = now;

  try {
    const result = await api("/api/checkin", {
      method: "POST",
      body: JSON.stringify({ ticket_id: ticketId })
    });

    $("#checkin-message").textContent =
      `${result.attendee.name} checked in successfully ✅`;

    if (qrScanner && scannerRunning) {
      await stopScanner();
    }
    loadDashboard();
    loadEvents();
  } catch (err) {
    $("#checkin-message").textContent = err.message;
  }
}

async function startScanner() {
  if (scannerRunning) return;

  if (typeof Html5Qrcode === "undefined") {
    $("#checkin-message").textContent =
      "QR scanner library could not load. Use the manual ticket field.";
    return;
  }

  qrScanner = new Html5Qrcode("reader");
  $("#checkin-message").textContent = "Starting camera…";

  try {
    await qrScanner.start(
      { facingMode: "environment" },
      {
        fps: 10,
        qrbox: { width: 240, height: 240 },
        aspectRatio: 1
      },
      (decodedText) => processTicket(decodedText),
      () => {}
    );

    scannerRunning = true;
    $("#checkin-message").textContent = "Camera ready — point it at a QR ticket.";
  } catch (err) {
    console.error(err);
    $("#checkin-message").textContent =
      "Camera could not start. Allow camera permission or use manual entry.";
    qrScanner = null;
  }
}

async function stopScanner() {
  if (!qrScanner || !scannerRunning) return;

  try {
    await qrScanner.stop();
    await qrScanner.clear();
  } catch (err) {
    console.warn("Scanner stop:", err);
  }

  scannerRunning = false;
  qrScanner = null;
}

document.addEventListener("DOMContentLoaded", () => {
  $("#start-scanner")?.addEventListener("click", startScanner);
  $("#stop-scanner")?.addEventListener("click", stopScanner);
});

window.addEventListener("beforeunload", () => {
  if (qrScanner && scannerRunning) {
    qrScanner.stop().catch(() => {});
  }
});
