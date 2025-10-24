let chart;
let lastUpdateTime;

/* === UTILITAS API === */
async function apiFetch(url, options = {}) {
    let headers = {
        "Content-Type": "application/json",
        ...options.headers,
    };

    let res = await fetch(url, { ...options, headers });
    return res;
}

/* === FUNGSI UTILITAS SUHU === */
function getTemperatureStatus(suhu) {
    const temp = parseFloat(suhu);
    
    if (temp > 32) {
        return "HIGH";
    } else if (temp >= 28 && temp <= 32) {
        return "MEDIUM";
    } else if (temp >= 25 && temp < 28) {
        return "LOW";
    } else {
        return "OFF";
    }
}

/* === FETCH DATA TERBARU === */
async function fetchLatest() {
    try {
        const res = await apiFetch("/api/sensor/latest/");
        if (!res.ok) throw new Error("Gagal ambil data terbaru");

        const j = await res.json();
        if (!j || !j.waktu) return;

        const suhu = j.suhu;
        const kelembapan = j.kelembapan;
        const statusKipas = j.status_kipas;

        // Update stat cards
        document.getElementById("suhuVal").innerText = suhu + " °C";
        document.getElementById("humVal").innerText = kelembapan + " %";
        document.getElementById("fanVal").innerText = statusKipas;
        document.getElementById("aiVal").innerText = statusKipas;

        // Dapatkan status suhu berdasarkan aturan baru
        const tempStatus = getTemperatureStatus(suhu);

        // Update badge status kipas
        const fanStatusBadge = document.getElementById("fanStatusBadge");
        fanStatusBadge.innerText = statusKipas;
        
        // Sesuaikan warna badge berdasarkan status kipas
        if (statusKipas === "HIGH") {
            fanStatusBadge.className = "status-badge status-off"; // Merah
        } else if (statusKipas === "MEDIUM") {
            fanStatusBadge.className = "status-badge"; // Kuning/orange
        } else if (statusKipas === "LOW") {
            fanStatusBadge.className = "status-badge status-on"; // Hijau
        } else {
            fanStatusBadge.className = "status-badge status-on"; // Hijau
        }

        // Update kondisi ruangan berdasarkan suhu
        const roomCondition = document.getElementById("roomCondition");
        roomCondition.innerText = tempStatus;
        roomCondition.className = "status-badge " + 
            (tempStatus === "HIGH" ? "status-off" : 
             tempStatus === "MEDIUM" ? "" : "status-on");

        // Update rekomendasi
        const recommendation = document.getElementById("recommendation");
        recommendation.innerText = "Kipas: " + tempStatus;

        // Update waktu terakhir
        lastUpdateTime = new Date();
        document.getElementById("updateTime").innerText = new Date(
            j.waktu
        ).toLocaleTimeString();

        // Update status koneksi
        document.getElementById("connectionStatus").innerHTML =
            '<i class="fas fa-circle text-success me-1"></i> Terhubung';

    } catch (err) {
        console.error("fetchLatest error:", err);
        document.getElementById("connectionStatus").innerHTML =
            '<i class="fas fa-circle text-danger me-1"></i> Terputus';
    }
}

/* === LOAD HISTORY === */
async function loadHistory() {
    try {
        const res = await apiFetch("/api/sensor/history/?limit=100");
        if (!res.ok) throw new Error("Gagal ambil data history");
        const data = await res.json();

        const labels = data.map((d) => new Date(d.waktu).toLocaleTimeString());
        const temps = data.map((d) => d.suhu);
        const hums = data.map((d) => d.kelembapan);

        const tbody = document.querySelector("#logTable");
        tbody.innerHTML = "";
        
        data.slice().reverse().forEach((row) => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td>${new Date(row.waktu).toLocaleString()}</td>
                <td>${row.suhu}</td>
                <td>${row.kelembapan}</td>
                <td>
                    <span class="status-badge ${
                        row.status_kipas === "HIGH" ? "status-off" : 
                        row.status_kipas === "MEDIUM" ? "" : "status-on"
                    }">${row.status_kipas}</span>
                </td>`;
            tbody.appendChild(tr);
        });

        // Update chart
        const ctx = document.getElementById("chartTemp").getContext("2d");
        if (chart) chart.destroy();
        
        chart = new Chart(ctx, {
            type: "line",
            data: {
                labels: labels,
                datasets: [
                    {
                        label: "Suhu (°C)",
                        data: temps,
                        borderColor: "rgba(255, 99, 132, 1)",
                        backgroundColor: "rgba(255, 99, 132, 0.1)",
                        borderWidth: 2,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: "rgba(255, 99, 132, 1)",
                        pointBorderColor: "#fff",
                        pointBorderWidth: 2,
                        pointRadius: 4,
                    },
                    {
                        label: "Kelembapan (%)",
                        data: hums,
                        borderColor: "rgba(54, 162, 235, 1)",
                        backgroundColor: "rgba(54, 162, 235, 0.1)",
                        borderWidth: 2,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: "rgba(54, 162, 235, 1)",
                        pointBorderColor: "#fff",
                        pointBorderWidth: 2,
                        pointRadius: 4,
                    },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: "#fff",
                            padding: 20,
                        },
                    },
                },
                scales: {
                    x: {
                        ticks: { color: "#fff" },
                        grid: { color: "rgba(255,255,255,0.1)" },
                    },
                    y: {
                        ticks: { color: "#fff" },
                        grid: { color: "rgba(255,255,255,0.1)" },
                    },
                },
            },
        });

    } catch (err) {
        console.error("loadHistory error:", err);
    }
}

/* === REFRESH LOOP === */
function refresh() {
    fetchLatest();
    loadHistory();
}

/* === DETEKSI KONEKSI === */
setInterval(() => {
    if (lastUpdateTime && new Date() - lastUpdateTime > 15000) {
        document.getElementById("connectionStatus").innerHTML =
            '<i class="fas fa-circle text-warning me-1"></i> Tidak Ada Update';
    }
}, 5000);

/* === AUTO REFRESH DATA SETIAP 10 DETIK === */
setInterval(() => {
    fetchLatest();
}, 10000);

/* === INISIALISASI === */
document.addEventListener("DOMContentLoaded", () => {
    fetchLatest();
    loadHistory();

    // Manual refresh button
    const refreshBtn = document.querySelector('.refresh-btn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', refresh);
    }
});