import psycopg2

try:
    conn = psycopg2.connect(
        dbname="smartfan_db",
        user="postgres",
        password="LIIAA",
        host="127.0.0.1",
        port="5432"
    )
    print("✅ Koneksi berhasil!")
except Exception as e:
    print("❌ Gagal:", e)
