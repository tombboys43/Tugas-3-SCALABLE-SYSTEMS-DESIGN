from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from typing import Any, Optional, Tuple, Dict


class SimulationClock:
    """Jam virtual agar TTL bisa diuji tanpa menunggu waktu nyata."""

    def __init__(self) -> None:
        self.now = 0

    def advance(self, seconds: int) -> None:
        self.now += seconds

    def current_time(self) -> int:
        return self.now


@dataclass
class CacheItem:
    value: Any
    expires_at: Optional[int]


class LRUCache:
    """
    Simulasi cache seperti Redis/Memcached:
    - key-value store
    - TTL
    - LRU eviction jika kapasitas penuh
    """

    def __init__(self, name: str, capacity: int, default_ttl: int, clock: SimulationClock) -> None:
        self.name = name
        self.capacity = capacity
        self.default_ttl = default_ttl
        self.clock = clock
        self.store: OrderedDict[str, CacheItem] = OrderedDict()

        self.hit = 0
        self.miss = 0
        self.expired = 0
        self.evicted = 0
        self.invalidated = 0

    def get(self, key: str) -> Tuple[bool, Optional[Any]]:
        item = self.store.get(key)

        if item is None:
            self.miss += 1
            return False, None

        if item.expires_at is not None and self.clock.current_time() >= item.expires_at:
            del self.store[key]
            self.expired += 1
            self.miss += 1
            return False, None

        self.store.move_to_end(key)
        self.hit += 1
        return True, item.value

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        if key in self.store:
            del self.store[key]

        if len(self.store) >= self.capacity:
            evicted_key, _ = self.store.popitem(last=False)
            self.evicted += 1
            print(f"   [EVICTION] {self.name}: key lama dibuang dengan LRU -> {evicted_key}")

        effective_ttl = self.default_ttl if ttl is None else ttl
        expires_at = self.clock.current_time() + effective_ttl if effective_ttl > 0 else None
        self.store[key] = CacheItem(value=value, expires_at=expires_at)

    def invalidate(self, key: str) -> None:
        if key in self.store:
            del self.store[key]
            self.invalidated += 1
            print(f"   [INVALIDATION] {self.name}: key dihapus -> {key}")

    def stats(self) -> Dict[str, Any]:
        total = self.hit + self.miss
        hit_rate = (self.hit / total * 100) if total else 0
        return {
            "name": self.name,
            "items": len(self.store),
            "hit": self.hit,
            "miss": self.miss,
            "hit_rate": f"{hit_rate:.2f}%",
            "expired": self.expired,
            "evicted": self.evicted,
            "invalidated": self.invalidated,
            "keys": list(self.store.keys()),
        }


class OriginDatabase:
    """Simulasi database utama/origin server."""

    def __init__(self) -> None:
        self.products = {
            "P001": {"id": "P001", "name": "Laptop", "stock": 20, "version": 1},
            "P002": {"id": "P002", "name": "Mouse", "stock": 50, "version": 1},
            "P003": {"id": "P003", "name": "Keyboard", "stock": 35, "version": 1},
            "P004": {"id": "P004", "name": "Monitor", "stock": 15, "version": 1},
        }

        self.static_assets = {
            "/assets/banner.jpg": "BANNER_IMAGE_VERSION_1",
            "/assets/style.css": "CSS_VERSION_1",
        }

    def read_product(self, product_id: str) -> Tuple[Dict[str, Any], int]:
        latency_ms = 120
        data = self.products[product_id].copy()
        return data, latency_ms

    def update_product_stock(self, product_id: str, new_stock: int) -> int:
        latency_ms = 150
        self.products[product_id]["stock"] = new_stock
        self.products[product_id]["version"] += 1
        return latency_ms

    def read_static_asset(self, path: str) -> Tuple[str, int]:
        latency_ms = 200
        return self.static_assets[path], latency_ms

    def update_static_asset(self, path: str, new_content: str) -> int:
        latency_ms = 180
        self.static_assets[path] = new_content
        return latency_ms


class AppServer:
    """
    Simulasi application server dengan strategi Cache-Aside:
    1. Cek cache.
    2. Jika miss, baca database.
    3. Simpan hasil ke cache.
    """

    def __init__(self, db: OriginDatabase, cache: LRUCache, cache_engine: str = "Redis") -> None:
        self.db = db
        self.cache = cache
        self.cache_engine = cache_engine

    def get_product(self, product_id: str) -> Tuple[Dict[str, Any], str, int]:
        key = f"product:{product_id}"
        found, data = self.cache.get(key)

        if found:
            cache_latency = 5 if self.cache_engine.lower() == "redis" else 3
            return data, f"{self.cache_engine} Cache HIT", cache_latency

        data, db_latency = self.db.read_product(product_id)
        self.cache.set(key, data)
        return data, "Database MISS lalu disimpan ke cache", db_latency

    def update_product_stock(self, product_id: str, new_stock: int, invalidate_cache: bool = True) -> int:
        latency = self.db.update_product_stock(product_id, new_stock)

        if invalidate_cache:
            self.cache.invalidate(f"product:{product_id}")
        else:
            print("   [WARNING] Cache tidak di-invalidate. Data cache berisiko stale/kedaluwarsa secara logis.")

        return latency


class CDN:
    """
    Simulasi CDN edge cache untuk file statis:
    - Jika asset ada di edge cache, client mendapat respons cepat.
    - Jika tidak ada, CDN fetch ke origin lalu menyimpan salinannya.
    """

    def __init__(self, origin: OriginDatabase, edge_cache: LRUCache) -> None:
        self.origin = origin
        self.edge_cache = edge_cache

    def get_asset(self, path: str) -> Tuple[str, str, int]:
        found, content = self.edge_cache.get(path)

        if found:
            return content, "CDN Edge Cache HIT", 20

        content, origin_latency = self.origin.read_static_asset(path)
        self.edge_cache.set(path, content)
        return content, "CDN MISS lalu fetch dari origin", origin_latency + 30

    def purge_asset(self, path: str) -> None:
        self.edge_cache.invalidate(path)


def print_result(title: str, data: Any, source: str, latency: int) -> None:
    print(f"\n{title}")
    print(f"   Source  : {source}")
    print(f"   Latency : {latency} ms")
    print(f"   Data    : {data}")


def print_stats(cache: LRUCache) -> None:
    s = cache.stats()
    print(f"\nSTATISTIK {s['name']}")
    print(f"   Items       : {s['items']}")
    print(f"   Hit         : {s['hit']}")
    print(f"   Miss        : {s['miss']}")
    print(f"   Hit Rate    : {s['hit_rate']}")
    print(f"   Expired     : {s['expired']}")
    print(f"   Evicted     : {s['evicted']}")
    print(f"   Invalidated : {s['invalidated']}")
    print(f"   Keys        : {s['keys']}")


def main() -> None:
    clock = SimulationClock()
    db = OriginDatabase()

    redis_like_cache = LRUCache(
        name="Redis-like Application Cache",
        capacity=3,
        default_ttl=10,
        clock=clock,
    )

    cdn_cache = LRUCache(
        name="CDN Edge Cache",
        capacity=2,
        default_ttl=30,
        clock=clock,
    )

    app = AppServer(db=db, cache=redis_like_cache, cache_engine="Redis")
    cdn = CDN(origin=db, edge_cache=cdn_cache)

    print("=" * 70)
    print("SIMULASI STRATEGI CACHING: Redis/Memcached Concept, CDN, TTL, Invalidation, Eviction")
    print("=" * 70)

    print("\n[1] Cache-Aside: request pertama ke produk P001")
    data, source, latency = app.get_product("P001")
    print_result("Request produk P001", data, source, latency)

    print("\n[2] Request ulang produk P001")
    data, source, latency = app.get_product("P001")
    print_result("Request produk P001", data, source, latency)

    print("\n[3] Isi cache sampai melebihi kapasitas untuk memicu LRU eviction")
    for product_id in ["P002", "P003", "P004"]:
        data, source, latency = app.get_product(product_id)
        print_result(f"Request produk {product_id}", data, source, latency)

    print_stats(redis_like_cache)

    print("\n[4] Request P001 lagi setelah eviction")
    data, source, latency = app.get_product("P001")
    print_result("Request produk P001", data, source, latency)

    print("\n[5] Update stok P001 dengan cache invalidation")
    latency = app.update_product_stock("P001", 10, invalidate_cache=True)
    print(f"   Database update latency: {latency} ms")

    data, source, latency = app.get_product("P001")
    print_result("Request P001 setelah update + invalidation", data, source, latency)

    print("\n[6] Update stok P002 TANPA invalidation untuk menunjukkan stale cache")
    app.get_product("P002")
    latency = app.update_product_stock("P002", 5, invalidate_cache=False)
    print(f"   Database update latency: {latency} ms")

    data, source, latency = app.get_product("P002")
    print_result("Request P002 setelah update tanpa invalidation", data, source, latency)

    print("\n[7] TTL expiration: majukan jam virtual 11 detik")
    clock.advance(11)
    data, source, latency = app.get_product("P001")
    print_result("Request P001 setelah TTL habis", data, source, latency)

    print("\n[8] CDN untuk static asset")
    content, source, latency = cdn.get_asset("/assets/banner.jpg")
    print_result("Request banner.jpg pertama", content, source, latency)

    content, source, latency = cdn.get_asset("/assets/banner.jpg")
    print_result("Request banner.jpg kedua", content, source, latency)

    print("\n[9] Update asset origin lalu purge CDN")
    db.update_static_asset("/assets/banner.jpg", "BANNER_IMAGE_VERSION_2")
    cdn.purge_asset("/assets/banner.jpg")

    content, source, latency = cdn.get_asset("/assets/banner.jpg")
    print_result("Request banner.jpg setelah CDN purge", content, source, latency)

    print_stats(redis_like_cache)
    print_stats(cdn_cache)

    print("\nKESIMPULAN SIMULASI")
    print("   1. Cache hit membuat akses jauh lebih cepat daripada membaca database/origin.")
    print("   2. Cache miss terjadi saat data belum ada, TTL habis, atau key sudah ter-evict.")
    print("   3. LRU eviction membuang data yang paling lama tidak digunakan saat kapasitas penuh.")
    print("   4. Cache invalidation penting agar user tidak menerima data lama/stale.")
    print("   5. CDN cocok untuk file statis karena memperpendek jarak akses client ke server.")


if __name__ == "__main__":
    main()
