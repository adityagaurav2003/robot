
const API        = "http://127.0.0.1:8000";
const sel        = document.getElementById("deviceSelect");
const summaryEl  = document.getElementById("summary");
const chartZone  = document.getElementById("charts");
const banner     = document.getElementById("wsBanner");

let ws;                           
let charts = {};                  
let cards  = {};                  

const fmt = v =>
  (+v).toLocaleString(undefined, { maximumFractionDigits: 2 });

function toggleBanner(show) {
  banner.classList.toggle("hidden", !show);
}

function renderWidgets(metrics) {
  summaryEl.innerHTML = "";
  chartZone.innerHTML = "";
  charts = {};
  cards  = {};

  metrics.forEach(m => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `
      <h3>${m.metric_name} ${m.metric_unit}</h3>
      <span>${fmt(m.last)}</span>
      <div style="font-size:.7rem;margin-top:.2rem">avg ${fmt(m.avg)}</div>`;
    summaryEl.appendChild(card);
    cards[m.metric_id] = card.querySelector("span");

    const cvs = document.createElement("canvas");
    chartZone.appendChild(cvs);

    charts[m.metric_id] = new Chart(cvs.getContext("2d"), {
      type: "line",
      data: {
        labels: [""],
        datasets: [
          {
            data: [m.last],
            borderColor: "#20c997",
            tension: 0.3,
            pointRadius: 0
          }
        ]
      },
      options: {
        animation: false,
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { ticks: { color: "#ccc" } },
          x: { display: false }
        },
        plugins: { legend: { display: false } }
      }
    });
  });
}

async function loadDevices() {
  const res  = await fetch(`${API}/devices/`);
  const list = await res.json();
  sel.innerHTML = '<option value="">— choose device —</option>';
  list.forEach(d => {
    sel.insertAdjacentHTML(
      "beforeend",
      `<option value="${d.device_id}">${d.device_name}</option>`
    );
  });
}

async function selectDevice(id) {
  if (!id) return;
  const res = await fetch(`${API}/metrics/${id}/summary/`);
  if (!res.ok) return alert("Summary fetch failed");
  const data = await res.json();
  renderWidgets(data);
  openSocket(id);
}

function openSocket(deviceId) {
  if (ws) ws.close();
  toggleBanner(false);

  ws = new WebSocket(`ws://127.0.0.1:8000/ws/telemetry/${deviceId}`);
  window.ws = ws;                    

  ws.addEventListener("open", () => console.log("WS connected"));
  ws.addEventListener("error", e => {
    console.error("WS error", e);
    toggleBanner(true);
  });
  ws.addEventListener("close", () => {
    console.log("WS closed");
    toggleBanner(true);
  });

  ws.addEventListener("message", e => {
    let frame = [];
    try {
      frame = JSON.parse(e.data);
    } catch {
      return;
    }

    frame.forEach(row => {
      if (cards[row.metric_id]) {
        cards[row.metric_id].textContent = fmt(row.value);
      }

      const ch = charts[row.metric_id];
      if (ch) {
        const data = ch.data.datasets[0].data;
        data.push(row.value);
        if (data.length > 40) data.shift();   
        ch.update("none");
      }
    });
  });
}

sel.addEventListener("change", e => selectDevice(e.target.value));

loadDevices();
