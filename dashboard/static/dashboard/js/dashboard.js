let chart;

async function fetchLatest() {
  try {
    const res = await fetch('/api/sensor/latest/');
    if (!res.ok) return;
    const j = await res.json();
    if (!j || !j.waktu) return;

    document.getElementById('suhuVal').innerText = j.suhu + " °C";
    document.getElementById('humVal').innerText = j.kelembapan + " %";
    document.getElementById('fanVal').innerText = j.status_kipas;
    document.getElementById('aiVal').innerText = j.status_kipas === "ON" ? "Kipas ON" : "Kipas OFF";
  } catch (err) {
    console.error("fetchLatest error:", err);
  }
}

async function loadHistory() {
  try {
    const res = await fetch('/api/sensor/history/?limit=50');
    const data = await res.json();

    const labels = data.map(d => new Date(d.waktu).toLocaleTimeString());
    const temps = data.map(d => d.suhu);
    const hums = data.map(d => d.kelembapan);

    // isi tabel
    const tbody = document.querySelector('#logTable');
    tbody.innerHTML = '';
    data.slice().reverse().forEach(row => {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td>${new Date(row.waktu).toLocaleString()}</td>
                      <td>${row.suhu}</td>
                      <td>${row.kelembapan}</td>
                      <td>${row.status_kipas}</td>`;
      tbody.appendChild(tr);
    });

    // chart
    const ctx = document.getElementById('chartTemp').getContext('2d');
    if (chart) chart.destroy();
    chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels: labels,
        datasets: [
          { 
            label: 'Suhu (°C)', 
            data: temps, 
            borderColor: 'rgba(255, 99, 132, 1)',
            backgroundColor: 'rgba(255, 99, 132, 0.2)',
            fill: true,
            tension: 0.3 
          },
          { 
            label: 'Kelembapan (%)', 
            data: hums, 
            borderColor: 'rgba(54, 162, 235, 1)',
            backgroundColor: 'rgba(54, 162, 235, 0.2)',
            fill: true,
            tension: 0.3,
            yAxisID: 'y2' 
          }
        ]
      },
      options: {
        responsive: true,
        plugins: {
          legend: { position: 'top' }
        },
        interaction: { mode: 'index', intersect: false },
        scales: {
          y: { type: 'linear', position: 'left' },
          y2: { type: 'linear', position: 'right', grid: { drawOnChartArea: false } }
        }
      }
    });
  } catch (err) {
    console.error("loadHistory error:", err);
  }
}

async function refresh() {
  await fetchLatest();
  await loadHistory();
}

// initial load
refresh();
// refresh every 10s
setInterval(refresh, 10000);
