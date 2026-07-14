import json
import time
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

# 1. Memuat data JSON
try:
    with open('kampus.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
except FileNotFoundError:
    print("File 'kampus.json' tidak ditemukan. Pastikan posisinya satu folder dengan skrip ini.")
    exit()

# 2. Inisialisasi Geocoder (Menggunakan OpenStreetMap Nominatim)
geolocator = Nominatim(user_agent="jabar_campus_geo_fixer")
# RateLimiter digunakan agar tidak membebani server/terkena blokir (jeda 1 detik per request)
geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1.0)

print(f"Memulai perbaikan koordinat untuk {len(data)} data perguruan tinggi...\n")

for i, kampus in enumerate(data):
    # Mengakomodasi perbedaan key nama antara PTN dan PTS
    nama = kampus.get("Nama Perguruan Tinggi Negeri") or kampus.get("Nama Perguruan Tinggi")
    kota = kampus.get("Kabupaten/Kota", "")
    alamat = kampus.get("Alamat Jalan", "")
    
    # Perbaikan Awal: Jika latitude bernilai positif, ubah menjadi negatif
    lat = kampus.get("latitude")
    if lat is not None and lat > 0:
        kampus["latitude"] = -lat
        
    print(f"[{i+1}/{len(data)}] Memproses: {nama}")
    
    # Menyusun query pencarian koordinat yang spesifik
    query = f"{nama}, {kota}, Jawa Barat, Indonesia"
    
    try:
        location = geocode(query)
        if location:
            kampus["latitude"] = location.latitude
            kampus["longitude"] = location.longitude
            print(f"   -> BERHASIL (Spesifik): {location.latitude}, {location.longitude}")
        else:
            # Fallback ke alamat jalan jika pencarian nama kampus utama tidak membuahkan hasil
            if alamat and alamat != "Tidak tersedia":
                query_alt = f"{alamat}, {kota}, Jawa Barat, Indonesia"
                location_alt = geocode(query_alt)
                if location_alt:
                    kampus["latitude"] = location_alt.latitude
                    kampus["longitude"] = location_alt.longitude
                    print(f"   -> BERHASIL (Alternatif Alamat): {location_alt.latitude}, {location_alt.longitude}")
                else:
                    print("   -> Peringatan: Koordinat spesifik tidak ditemukan. Menggunakan koordinat bawaan kota.")
            else:
                print("   -> Peringatan: Koordinat spesifik tidak ditemukan. Menggunakan koordinat bawaan kota.")
    except Exception as e:
        print(f"   -> Terjadi error saat mencari koordinat: {e}")

# 3. Menyimpan hasil perbaikan ke file JSON baru
output_filename = 'kampus_akurat.json'
with open(output_filename, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"\nProses selesai! File hasil perbaikan telah disimpan sebagai '{output_filename}'")