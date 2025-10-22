/* === LOGIN HANDLER === */
async function loginUser(event) {
    event.preventDefault(); // cegah form submit default

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value.trim();

    // Hapus alert lama jika ada
    const oldAlert = document.querySelector(".alert");
    if (oldAlert) oldAlert.remove();

    if (!username || !password) {
        showError("Username dan password wajib diisi.");
        return;
    }

    try {
        const response = await fetch("/api/token/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, password }),
        });

        if (!response.ok) {
            let errMsg = "Login gagal, periksa username atau password.";
            try {
                const errData = await response.json();
                if (errData.detail) errMsg = errData.detail;
            } catch {}
            showError(errMsg);
            return;
        }

        const data = await response.json();

        // Simpan token di sessionStorage agar bisa dipakai di dashboard.js
        sessionStorage.setItem("access_token", data.access);
        sessionStorage.setItem("refresh_token", data.refresh);
        sessionStorage.setItem("username", username);

        // Redirect ke dashboard
        window.location.href = "/";
    } catch (error) {
        console.error("Login error:", error);
        showError("Terjadi kesalahan koneksi. Silakan coba lagi.");
    }
}

/* === TAMPILKAN PESAN ERROR === */
function showError(message) {
    const alertBox = document.createElement("div");
    alertBox.className = "alert alert-warning text-center py-2";
    alertBox.textContent = message;

    const loginBox = document.querySelector(".login-box");
    if (loginBox) {
        loginBox.prepend(alertBox);
    } else {
        console.warn("Login box tidak ditemukan, tidak bisa menampilkan error.");
    }
}

/* === EVENT LISTENER === */
document.addEventListener("DOMContentLoaded", () => {
    const form = document.querySelector("form");
    if (form) form.addEventListener("submit", loginUser);
});
