import googlemaps

# Senaryo 3: Bursa Belediyesi geri dönüşüm aracı + 12 farklı Bursa lisesi
# Format: (Kısa İsim, Google Maps Arama Adresi)
LOCATIONS = [
    ("Bursa Büyükşehir Belediyesi (Merkez)", "Bursa Büyükşehir Belediyesi, Osmangazi, Bursa, Türkiye"),
    ("Bursa Anadolu Lisesi", "Bursa Anadolu Lisesi, Osmangazi, Bursa, Türkiye"),
    ("Bursa Erkek Lisesi", "Bursa Erkek Lisesi, Osmangazi, Bursa, Türkiye"),
    ("Tofaş Fen Lisesi", "Tofaş Fen Lisesi, Nilüfer, Bursa, Türkiye"),
    ("Bursa Kız Lisesi", "Bursa Kız Lisesi, Osmangazi, Bursa, Türkiye"),
    ("Çınar Anadolu Lisesi", "Çınar Anadolu Lisesi, Osmangazi, Bursa, Türkiye"),
    ("Yıldırım Beyazıt Anadolu Lisesi", "Yıldırım Beyazıt Anadolu Lisesi, Yıldırım, Bursa, Türkiye"),
    ("Nilüfer Milli Piyango Anadolu Lisesi", "Nilüfer Milli Piyango Anadolu Lisesi, Nilüfer, Bursa, Türkiye"),
    ("Ahmet Erdem Anadolu Lisesi", "Ahmet Erdem Anadolu Lisesi, Nilüfer, Bursa, Türkiye"),
    ("Şükrü Şankaya Anadolu Lisesi", "Şükrü Şankaya Anadolu Lisesi, Osmangazi, Bursa, Türkiye"),
    ("Nuri Erbak Anadolu Lisesi", "Nuri Erbak Anadolu Lisesi, Yıldırım, Bursa, Türkiye"),
    ("Ulubatlı Hasan Anadolu Lisesi", "Ulubatlı Hasan Anadolu Lisesi, Yıldırım, Bursa, Türkiye"),
    ("Hüseyin Özdilek MTAL", "Hüseyin Özdilek Mesleki ve Teknik Anadolu Lisesi, Osmangazi, Bursa, Türkiye"),
]


def fetch_coordinates(api_key: str) -> list[dict]:
    """
    Google Maps Geocoding API kullanarak tüm lokasyonların
    gerçek enlem (lat), boylam (lng) ve tam adres bilgilerini alır.
    """
    gmaps = googlemaps.Client(key=api_key)
    results = []

    for name, query in LOCATIONS:
        geocode_result = gmaps.geocode(query)
        if not geocode_result:
            raise ValueError(f"Koordinat bulunamadı: {query}")

        location = geocode_result[0]["geometry"]["location"]
        formatted_address = geocode_result[0]["formatted_address"]

        results.append({
            "name": name,
            "address": formatted_address,
            "lat": location["lat"],
            "lng": location["lng"],
        })

    return results


# Dosyayı tek başına çalıştırıp API'yi test etmek için:
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv

    load_dotenv()
    key = os.getenv("GOOGLE_MAPS_API_KEY")
    coords = fetch_coordinates(key)

    for i, item in enumerate(coords):
        print(f"{i:2d}. {item['name']} -> ({item['lat']:.5f}, {item['lng']:.5f})")