import math
import numpy as np


def haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """İki enlem-boylam noktası arasındaki kuş uçuşu mesafeyi (km) hesaplar."""
    R = 6371.0  # Dünya'nın ortalama yarıçapı (km)
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def build_haversine_matrix(locations: list[dict]) -> np.ndarray:
    """Tüm lokasyonlar arası kuş uçuşu mesafe matrisini (km) oluşturur."""
    n = len(locations)
    matrix = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            if i != j:
                matrix[i][j] = haversine_distance(
                    locations[i]["lat"], locations[i]["lng"],
                    locations[j]["lat"], locations[j]["lng"]
                )
    return matrix