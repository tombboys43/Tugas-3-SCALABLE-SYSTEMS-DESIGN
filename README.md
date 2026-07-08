# Simulasi Strategi Caching: Redis/Memcached Concept, CDN, Cache Invalidation, dan Cache Eviction

## Deskripsi Proyek

Project ini merupakan simulasi implementasi strategi caching pada sistem terdistribusi menggunakan bahasa pemrograman Python.

Tujuan dari simulasi ini adalah memahami bagaimana mekanisme caching bekerja pada sistem modern seperti aplikasi web, API, dan layanan cloud dengan menerapkan beberapa konsep utama:

* Cache-Aside Strategy
* Redis/Memcached Concept
* CDN (Content Delivery Network)
* Cache Hit dan Cache Miss
* TTL (Time To Live)
* Cache Invalidation
* Cache Eviction menggunakan metode LRU (Least Recently Used)

Simulasi ini tidak menggunakan Redis atau CDN asli, tetapi membuat model sederhana yang menggambarkan cara kerja teknologi tersebut dalam sistem nyata.

---

# Konsep yang Disimulasikan

## 1. Cache-Aside Strategy

Pada strategi Cache-Aside, aplikasi melakukan proses:

```
Client Request
      |
      v
Check Cache
      |
      +---- Cache HIT ----> Return Data
      |
      +---- Cache MISS
                |
                v
          Read Database
                |
                v
          Save To Cache
                |
                v
          Return Data
```

Keuntungan:

* Mengurangi beban database.
* Mempercepat response time.
* Data hanya disimpan ketika diperlukan.

---

# 2. Redis / Memcached Concept

Simulasi membuat cache dengan konsep:

```
Key -> Value
```

Contoh:

```
product:P001
        |
        v
{
 id: P001,
 name: Laptop,
 stock: 20
}
```

Fitur yang disimulasikan:

* Penyimpanan key-value.
* Cache hit.
* Cache miss.
* TTL expiration.
* Penghapusan data.

Konsep ini menyerupai cara kerja:

* Redis
* Memcached

---

# 3. CDN Cache Simulation

CDN digunakan untuk menyimpan file statis lebih dekat dengan pengguna.

Contoh:

```
User
 |
 v
CDN Edge Server
 |
 v
Origin Server
```

Contoh data yang disimpan:

```
/assets/banner.jpg
/assets/style.css
```

Alur:

1. User meminta file.
2. CDN mengecek cache.
3. Jika tersedia → langsung diberikan.
4. Jika tidak tersedia → CDN mengambil dari origin server.

---

# 4. Cache Invalidation

Cache invalidation digunakan ketika data berubah.

Contoh:

Data awal:

```
Product P001
Stock = 20
```

Update database:

```
Stock = 10
```

Jika cache tidak dihapus:

```
Cache:
Stock = 20  (Data lama)

Database:
Stock = 10  (Data baru)
```

Terjadi:

```
Stale Data
```

Solusi:

```
Update Database
        |
        v
Invalidate Cache
        |
        v
Request Baru mengambil data terbaru
```

---

# 5. Cache Eviction (LRU)

Cache memiliki kapasitas terbatas.

Contoh:

Kapasitas cache:

```
3 item
```

Data masuk:

```
P001
P002
P003
```

Ketika:

```
P004 masuk
```

Maka data yang paling lama tidak digunakan akan dihapus:

```
Remove:
P001

Save:
P004
```

Metode yang digunakan:

```
LRU (Least Recently Used)
```

---

# Teknologi yang Digunakan

| Teknologi   | Fungsi                      |
| ----------- | --------------------------- |
| Python      | Bahasa pemrograman simulasi |
| OrderedDict | Implementasi LRU Cache      |
| Dataclass   | Struktur data cache         |
| OOP         | Pemodelan sistem            |

---

# Struktur Project

```
Caching-Simulation/
│
├── caching_simulation.py
│
└── README.md
```

---

# Cara Menjalankan

## 1. Clone Repository

```bash
git clone https://github.com/username/caching-simulation.git
```

Masuk ke folder:

```bash
cd caching-simulation
```

---

## 2. Jalankan Program

Pastikan Python sudah terinstall.

Cek versi:

```bash
python --version
```

Jalankan:

```bash
python caching_simulation.py
```

---

# Contoh Output

Program akan menampilkan simulasi:

```
SIMULASI STRATEGI CACHING

Request produk P001

Source:
Database MISS lalu disimpan ke cache

Latency:
120 ms


Request produk P001 kedua

Source:
Redis Cache HIT

Latency:
5 ms
```

Contoh proses eviction:

```
[EVICTION]
Redis-like Application Cache:
key lama dibuang dengan LRU
```

Contoh invalidation:

```
[INVALIDATION]
Cache product:P001 dihapus
```

---

# Hasil Pembelajaran

Dari simulasi ini dapat dipahami bahwa:

1. Cache dapat meningkatkan performa sistem dengan mengurangi akses langsung ke database.

2. Cache hit memberikan response lebih cepat dibandingkan database query.

3. Cache miss membutuhkan proses pengambilan data dari sumber utama.

4. TTL membantu menghapus data cache yang sudah tidak relevan.

5. Cache invalidation diperlukan agar data tetap konsisten.

6. CDN membantu mempercepat distribusi file statis.

7. Eviction diperlukan karena kapasitas cache memiliki batas.

---

# Pengembangan Selanjutnya

Simulasi ini dapat dikembangkan menjadi:

* Implementasi Redis asli menggunakan Redis Server.
* Penggunaan Docker Compose.
* REST API dengan FastAPI/Flask.
* Monitoring cache menggunakan Grafana.
* Load testing menggunakan Apache JMeter.
* Distributed caching menggunakan beberapa node.

---

# Author

**Tommy Kurniawan**

Project Simulation - Distributed System / Cloud Computing

2026
