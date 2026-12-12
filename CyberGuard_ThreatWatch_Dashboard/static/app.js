let timelineChart, protocolChart;

function severityLabel(value) {
  if (value === 1) return ["HIGH", "high"];
  if (value === 2) return ["MEDIUM", "medium"];
  if (value === 3) return ["LOW", "low"];
  return ["UNSPECIFIED", "low"];
}

function makeCharts(data) {
  const common = {responsive:true, maintainAspectRatio:false, plugins:{legend:{labels:{color:"#b9c9bf",font:{family:"IBM Plex Mono",size:10}}}}};
  const timelineCtx = document.getElementById("timeline-chart");
  if (timelineChart) timelineChart.destroy();
  timelineChart = new Chart(timelineCtx, {
    type:"line",
    data:{labels:data.timeline.map(x=>x.label),datasets:[{data:data.timeline.map(x=>x.count),borderColor:"#42e883",backgroundColor:"rgba(66,232,131,.12)",fill:true,tension:.35,pointRadius:3,pointBackgroundColor:"#42e883"}]},
    options:{...common,plugins:{legend:{display:false}},scales:{x:{ticks:{color:"#82968b"},grid:{color:"#20372d"}},y:{beginAtZero:true,ticks:{color:"#82968b",precision:0},grid:{color:"#20372d"}}}}
  });
  const protocolCtx = document.getElementById("protocol-chart");
  if (protocolChart) protocolChart.destroy();
  protocolChart = new Chart(protocolCtx, {
    type:"doughnut",
    data:{labels:data.protocols.map(x=>x.name),datasets:[{data:data.protocols.map(x=>x.count),backgroundColor:["#42e883","#f4b942","#58cde0","#8c9da3","#d96a58"],borderColor:"#0d1717",borderWidth:3}]},
    options:{...common,cutout:"68%"}
  });
}

function renderSources(items) {
  const node = document.getElementById("source-list");
  if (!items.length) { node.innerHTML = '<p class="empty">No source IP alerts in the last 24 hours.</p>'; return; }
  const max = Math.max(...items.map(x=>x.count), 1);
  node.innerHTML = items.map(x => `<div class="source-item"><span>${escapeHtml(x.ip)}</span><div class="bar"><i style="width:${(x.count/max)*100}%"></i></div><b>${x.count}</b></div>`).join("");
}

function renderSeverity(s) {
  const total = s.High+s.Medium+s.Low || 1;
  document.getElementById("severity-bars").innerHTML =
    `<span style="width:${s.High/total*100}%;background:#ff4545"></span>`+
    `<span style="width:${s.Medium/total*100}%;background:#f4b942"></span>`+
    `<span style="width:${s.Low/total*100}%;background:#42e883"></span>`;
  document.querySelector(".severity-legend").innerHTML =
    `<span class="high">● High (${s.High})</span><span class="medium">● Medium (${s.Medium})</span><span class="low">● Low (${s.Low})</span>`;
}

function renderEvents(events) {
  const body = document.getElementById("events-body");
  if (!events.length) { body.innerHTML = '<tr><td colspan="6" class="empty">No alert events found in the log.</td></tr>'; return; }
  body.innerHTML = events.map(e => {
    const date = new Date(e.timestamp);
    const time = isNaN(date) ? "Unknown" : date.toLocaleTimeString();
    const [sev, cls] = severityLabel(e.severity);
    return `<tr><td>${escapeHtml(time)}</td><td class="sid">${escapeHtml(String(e.sid))}</td><td class="signature">${escapeHtml(e.signature)}</td><td>${escapeHtml(e.src_ip)}</td><td>${escapeHtml(e.proto)}</td><td class="sev ${cls}">${sev}</td></tr>`;
  }).join("");
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}

async function refresh() {
  try {
    const response = await fetch("/api/data", {cache:"no-store"});
    const data = await response.json();
    document.getElementById("total-alerts").textContent = data.historical_alerts;
    document.getElementById("recent-alerts").textContent = data.recent_alerts;
    document.getElementById("active-rules").textContent = data.active_rules;
    document.getElementById("interface-card").textContent = data.interface;
    document.getElementById("interface-name").textContent = "WSL2 / " + data.interface;
    document.getElementById("dossier-interface").textContent = data.interface;
    document.getElementById("system-interface").textContent = data.interface;
    document.getElementById("last-refresh").textContent = new Date(data.generated_at).toLocaleTimeString();
    document.getElementById("monitor-status").textContent = data.log_error ? "LOG UNAVAILABLE" : "MONITORING";
    document.getElementById("log-status").textContent = data.log_error ? "UNAVAILABLE" : "READABLE";
    const banner = document.getElementById("error-banner");
    banner.textContent = data.log_error || "";
    banner.classList.toggle("hidden", !data.log_error);
    renderSources(data.sources);
    renderSeverity(data.severity);
    renderEvents(data.events);
    makeCharts(data);
  } catch (err) {
    document.getElementById("monitor-status").textContent = "API ERROR";
    const banner = document.getElementById("error-banner");
    banner.textContent = "Could not reach the local dashboard API: " + err;
    banner.classList.remove("hidden");
  }
}
refresh();
setInterval(refresh, 10000);
