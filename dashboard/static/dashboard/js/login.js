async function loginUser(event) {
    event.preventDefault(); // hentikan submit bawaan form

    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value.trim();
    const alertBox = document.querySelector('.alert');

    // Hapus pesan error lama
    if (alertBox) alertBox.remove();

    try {
        const res = await fetch('/api/token/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });

        if (!res.ok) {
            const err = await res.json();
            showError(err.detail || 'Login gagal, periksa username/password');
            return;
        }

        const data = await res.json();

        // Simpan token di sessionStorage
        sessionStorage.setItem('access_token', data.access);
        sessionStorage.setItem('refresh_token', data.refresh);
        sessionStorage.setItem('username', username);

        // Redirect ke dashboard
        window.location.href = "/";
    } catch (error) {
        console.error(error);
        showError('Terjadi kesalahan koneksi. Coba lagi.');
    }
}

// tampilkan pesan error secara dinamis
function showError(message) {
    const box = document.createElement('div');
    box.className = 'alert alert-warning text-center py-2';
    box.textContent = message;
    document.querySelector('.login-box').prepend(box);
}

// Listener submit form
document.querySelector('form').addEventListener('submit', loginUser);
