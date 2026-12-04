# Bursa Belediyesi Geri Dönüşüm Rota Optimizasyonu (ACO)

Bu proje, **Senaryo 3** kapsamında Bursa Büyükşehir Belediyesine bağlı geri dönüşüm aracının 12 farklı liseden atık toplayıp merkeze dönmesi için **Google Maps API** ve **Karınca Kolonisi Algoritması (ACO)** kullanılarak en kısa/verimli rotayı belirlemek amacıyla geliştirilmiştir.

## Özellikler
- **Google Maps Geocoding API** ile 13 lokasyonun (1 Merkez + 12 Bursa Lisesi) gerçek koordinatlarının alınması
- **Google Maps Routes API (`computeRouteMatrix`)** ile gerçek sürüş mesafesi (km) ve sürüş süresi (dk) matrislerinin oluşturulması
- **Haversine** (kuş uçuşu) mesafesi ile gerçek sürüş mesafesinin karşılaştırılması
- Parametreleri dinamik olarak ayarlanabilen **Karınca Kolonisi Algoritması (ACO)** ($\alpha$, $\beta$, buharlaşma oranı, karınca sayısı, iterasyon sayısı)
- **Streamlit** arayüzü ile etkileşimli **Folium** harita çizimi ve iterasyon yakınsama grafiği

## Proje Yapısı
```text
├── main.py                  # Streamlit ana uygulaması
├── config.py                # ACO varsayılan parametreleri ve API key okuyucu
├── requirements.txt         # Gerekli Python kütüphaneleri
├── .gitignore               # Gizli dosya ve çıktı klasörlerinin korunması
├── data/
│   └── coordinates.py       # Bursa lokasyon listesi ve Geocoding API çekimi
├── core/
│   ├── haversine.py         # Kuş uçuşu mesafe matrisi
│   ├── matrix_utils.py      # Google Maps Routes API sürüş mesafe/süre matrisi
│   └── ant_algorithm.py     # Karınca Kolonisi Algoritması (ACO)
└── visual/
    └── plotting.py          # Folium harita ve Matplotlib yakınsama grafikleri
```

## Kurulum ve Çalıştırma

1. Repoyu klonlayın ve sanal ortam oluşturun:
   ```bash
   git clone <REPO_LINKI>
   cd <REPO_KLASORU>
   python -m venv .venv
   ```
2. Kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
3. Proje ana dizininde `.env` dosyası oluşturup kendi Google Maps API anahtarınızı ekleyin:
   ```env
   GOOGLE_MAPS_API_KEY=BURAYA_KENDI_API_ANAHTARINIZ
   ```
4. Uygulamayı başlatın:
   ```bash
   streamlit run main.py
   ```