import json

# 1. Membaca file JSON hasil perbaikan sebelumnya
with open('kampus_akurat_final.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

geojson_features = []

# 2. Mengubah setiap data kampus menjadi format GeoJSON Feature
for item in data:
    lat = item.get('latitude')
    lon = item.get('longitude')
    
    # Kita buat GeoJSON hanya jika koordinat tersedia
    if lat is not None and lon is not None:
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [float(lon), float(lat)] # PENTING: [lon, lat]
            },
            "properties": item # Menyimpan semua detail kampus di sini
        }
        geojson_features.append(feature)

# 3. Membungkus menjadi FeatureCollection
geojson_data = {
    "type": "FeatureCollection",
    "features": geojson_features
}

# 4. Menyimpan ke file .geojson
with open('kampus_data.geojson', 'w', encoding='utf-8') as f:
    json.dump(geojson_data, f, indent=2, ensure_ascii=False)

print("Berhasil! File 'kampus_data.geojson' telah dibuat.")