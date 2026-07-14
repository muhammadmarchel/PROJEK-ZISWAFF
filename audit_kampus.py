import json

# Memuat data hasil geocoding sebelumnya
with open('kampus_akurat.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

data_mencurigakan = []
koordinat_tercatat = {}

for kampus in data:
    nama = kampus.get("Nama Perguruan Tinggi Negeri") or kampus.get("Nama Perguruan Tinggi")
    lat = kampus.get("latitude")
    lon = kampus.get("longitude")
    
    alasan = []
    
    # 1. Cek nilai Null
    if lat is None or lon is None:
        alasan.append("Koordinat Null/Kosong")
    else:
        # 2. Cek presisi desimal (Kurang dari 4 angka di belakang koma)
        lat_str = str(lat).split('.')
        lon_str = str(lon).split('.')
        if (len(lat_str) == 2 and len(lat_str[1]) < 4) or (len(lon_str) == 2 and len(lon_str[1]) < 4):
            alasan.append(f"Kurang presisi (Lat: {lat}, Lon: {lon})")
            
        # 3. Cek koordinat duplikat (menumpuk)
        kordinat_key = f"{lat},{lon}"
        if kordinat_key in koordinat_tercatat:
            koordinat_tercatat[kordinat_key].append(nama)
            alasan.append("Koordinat persis sama dengan kampus lain")
        else:
            koordinat_tercatat[kordinat_key] = [nama]

    if alasan:
        data_mencurigakan.append({
            "No": kampus.get("No"),
            "Nama": nama,
            "Alasan": " | ".join(alasan)
        })

# Cetak hasil
print(f"Ditemukan {len(data_mencurigakan)} data yang perlu dicek manual:\n")
for item in data_mencurigakan:
    print(f"No. {item['No']} - {item['Nama']}")
    print(f"   -> Masalah: {item['Alasan']}")