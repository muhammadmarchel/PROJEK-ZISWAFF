import json
import time
from opencage.geocoder import OpenCageGeocode

# MASUKKAN API KEY OPENCAGE ANDA DI BAWAH INI
API_KEY = 'fec414eeb5d34889b0995509c1fc555b'
geocoder = OpenCageGeocode(API_KEY)

try:
    with open('kampus_akurat.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
except FileNotFoundError:
    print("File 'kampus_akurat.json' tidak ditemukan.")
    exit()

koordinat_tercatat = {}
jumlah_diperbaiki = 0

print("Memulai pencarian koordinat menggunakan OpenCage...\n")

for kampus in data:
    nama = kampus.get("Nama Perguruan Tinggi Negeri") or kampus.get("Nama Perguruan Tinggi")
    kota = kampus.get("Kabupaten/Kota", "")
    lat = kampus.get("latitude")
    lon = kampus.get("longitude")
    
    perlu_diperbaiki = False
    
    if lat is None or lon is None:
        perlu_diperbaiki = True
    else:
        lat_str = str(lat).split('.')
        lon_str = str(lon).split('.')
        if (len(lat_str) == 2 and len(lat_str[1]) < 4) or (len(lon_str) == 2 and len(lon_str[1]) < 4):
            perlu_diperbaiki = True
            
        kordinat_key = f"{lat},{lon}"
        if kordinat_key in koordinat_tercatat:
            perlu_diperbaiki = True
        else:
            koordinat_tercatat[kordinat_key] = nama

    if perlu_diperbaiki:
        query = f"{nama}, {kota}, Jawa Barat, Indonesia"
        print(f"Mencari: {query}")
        
        try:
            results = geocoder.geocode(query)
            
            if results and len(results):
                lat_baru = results[0]['geometry']['lat']
                lon_baru = results[0]['geometry']['lng']
                
                kampus["latitude"] = lat_baru
                kampus["longitude"] = lon_baru
                print(f"   -> BERHASIL: {lat_baru}, {lon_baru}")
                jumlah_diperbaiki += 1
            else:
                print("   -> GAGAL: Tidak ditemukan di OpenCage")
                
        except Exception as e:
            print(f"   -> ERROR: {e}")
            
        # Jeda 1 detik agar aman dari limit server
        time.sleep(1)

with open('kampus_akurat_final.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"\nSelesai! {jumlah_diperbaiki} data berhasil diperbarui. Hasil disimpan di 'kampus_akurat_final.json'.")