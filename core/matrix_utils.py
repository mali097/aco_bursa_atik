import numpy as np
import requests


def build_driving_matrices(api_key: str, locations: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    """
    Google Maps Routes API (computeRouteMatrix) kullanarak gerçek sürüş mesafesi (km)
    ve sürüş süresi (dakika) matrislerini oluşturur.
    """
    url = "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix"

    waypoints = [
        {
            "waypoint": {
                "location": {
                    "latLng": {
                        "latitude": loc["lat"],
                        "longitude": loc["lng"],
                    }
                }
            }
        }
        for loc in locations
    ]

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": "originIndex,destinationIndex,distanceMeters,duration,condition",
    }

    payload = {
        "origins": waypoints,
        "destinations": waypoints,
        "travelMode": "DRIVE",
    }

    response = requests.post(url, json=payload, headers=headers, timeout=30)
    if response.status_code != 200:
        raise RuntimeError(f"Routes API hatası ({response.status_code}): {response.text}")

    data = response.json()
    n = len(locations)
    distance_matrix = np.zeros((n, n), dtype=float)
    duration_matrix = np.zeros((n, n), dtype=float)

    for item in data:
        i = item["originIndex"]
        j = item["destinationIndex"]
        if i == j:
            distance_matrix[i][j] = 0.0
            duration_matrix[i][j] = 0.0
        elif item.get("condition") == "ROUTE_EXISTS":
            distance_matrix[i][j] = item.get("distanceMeters", 0) / 1000.0  # metre -> km
            dur_str = item.get("duration", "0s")  # örn: "742s"
            duration_matrix[i][j] = float(dur_str.rstrip("s")) / 60.0       # saniye -> dakika
        else:
            raise RuntimeError(f"Rota bulunamadı ({i} -> {j}): {item}")

    return distance_matrix, duration_matrix


# Test etmek için:
if __name__ == "__main__":
    import os
    import sys
    from dotenv import load_dotenv

    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from data.coordinates import fetch_coordinates

    load_dotenv()
    key = os.getenv("GOOGLE_MAPS_API_KEY")
    locs = fetch_coordinates(key)
    dist_mat, dur_mat = build_driving_matrices(key, locs)

    print("Mesafe Matrisi Boyutu:", dist_mat.shape)
    print("Belediye -> Bursa Anadolu Lisesi:", f"{dist_mat[0][1]:.2f} km, {dur_mat[0][1]:.1f} dk")
    print("Belediye -> Tofaş Fen Lisesi:", f"{dist_mat[0][3]:.2f} km, {dur_mat[0][3]:.1f} dk")