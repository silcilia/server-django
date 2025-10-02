let chart;
let lastUpdateTime;

async function fetchLatest() {
    try {
        const res = await fetch("/api/sensor/latest/");
        if (!res.ok) throw new Error("Gagal ambil data terbaru");
        const j = await res.json();
        if (!j || !j.waktu) return;

        // Update stat cards
        document.getElementById("suhuVal").innerText = j.suhu + " °C";
        document.getElementById("humVal").innerText = j.kelembapan + " %";
        document.getElementById("fanVal").innerText = j.status_kipas;
        document.getElementById("aiVal").innerText = j.status_kipas === "ON" ? "Kipas ON" : "Kipas OFF";

        // Badge status kipas
        const fanStatusBadge = document.getElementById("fanStatusBadge");
        fanStatusBadge.innerText = j.status_kipas;
        fanStatusBadge.className = j.status_kipas === "ON" ? "status-badge status-on" : "status-badge status-off";

        // Kondisi ruangan berdasarkan suhu
        const roomCondition = document.getElementById("roomCondition");
        const temp = parseFloat(j.suhu);
        if (temp < 22) {
            roomCondition.innerText = "Dingin";
            roomCondition.className = "status-badge";
            roomCondition.style.background = "rgba(33, 150, 243, 0.2)";
            roomCondition.style.color = "#2196f3";
            roomCondition.style.border = "1px solid rgba(33, 150, 243, 0.4)";
        } else if (temp < 26) {
            roomCondition.innerText = "Normal";
            roomCondition.className = "status-badge status-on";
        } else {
            roomCondition.innerText = "Panas";
            roomCondition.className = "status-badge status-off";
        }

        // Rekomendasi sederhana
        const recommendation = document.getElementById("recommendation");
        if (j.status_kipas === "ON" && temp < 24) {
            recommendation.innerText = "Suhu sudah nyaman, pertimbangkan untuk mematikan kipas.";
        } else if (j.status_kipas === "OFF" && temp > 26) {
            recommendation.innerText = "Suhu cukup tinggi, nyalakan kipas untuk kenyamanan.";
        } else {
            recommendation.innerText = "Kondisi ruangan dalam keadaan optimal.";
        }

        // Update waktu terakhir
        lastUpdateTime = new Date();
        document.getElementById("updateTime").innerText = new Date(j.waktu).toLocaleTimeString();

        // Update status koneksi
        document.getElementById("connectionStatus").innerHTML =
            '<i class="fas fa-circle text-success me-1"></i> Terhubung';

    } catch (err) {
        console.error("fetchLatest error:", err);
        document.getElementById("connectionStatus").innerHTML =
            '<i class="fas fa-circle text-danger me-1"></i> Terputus';
    }
}

async function loadHistory() {
    try {
        const res = await fetch("/api/sensor/history/?limit=100");
        if (!res.ok) throw new Error("Gagal ambil data history");
        const data = await res.json();

        const labels = data.map(d => new Date(d.waktu).toLocaleTimeString());
        const temps = data.map(d => d.suhu);
        const hums = data.map(d => d.kelembapan);

        // Isi tabel riwayat
        const tbody = document.querySelector("#logTable");
        tbody.innerHTML = "";
        data.slice().reverse().forEach(row => {
            const tr = document.createElement("tr");
            tr.innerHTML = `<td>${new Date(row.waktu).toLocaleString()}</td>
                            <td>${row.suhu}</td>
                            <td>${row.kelembapan}</td>
                            <td><span class="status-badge ${row.status_kipas === "ON" ? "status-on" : "status-off"}">${row.status_kipas}</span></td>`;
            tbody.appendChild(tr);
        });

        // Chart.js suhu & kelembapan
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

function refresh() {
    fetchLatest();
    loadHistory();
}

// Cek apakah data sudah lama tidak update
setInterval(() => {
    if (lastUpdateTime && new Date() - lastUpdateTime > 15000) {
        document.getElementById("connectionStatus").innerHTML =
            '<i class="fas fa-circle text-warning me-1"></i> Tidak Ada Update';
    }
}, 5000);

// Initial load
fetchLatest();
loadHistory();
