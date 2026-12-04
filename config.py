import os
from dotenv import load_dotenv

# .env dosyasındaki değişkenleri yükler
load_dotenv()

# Karınca Kolonisi Algoritması (ACO) varsayılan parametreleri
DEFAULT_ALPHA = 1.0            # Feromonun etkisi (geçmiş deneyim)
DEFAULT_BETA = 2.0             # Mesafenin etkisi (kısa yola yönelim)
DEFAULT_EVAPORATION = 0.5      # Feromon buharlaşma oranı (0 ile 1 arası)
DEFAULT_ANT_COUNT = 20         # Her iterasyondaki karınca sayısı
DEFAULT_ITERATIONS = 100       # Toplam iterasyon (tur) sayısı
DEFAULT_Q = 100.0              # Karıncaların bıraktığı feromon sabiti


def get_api_key() -> str:
    """Google Maps API anahtarını .env dosyasından veya ortam değişkenlerinden okur."""
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_MAPS_API_KEY bulunamadı! .env dosyasını kontrol edin.")
    return api_key