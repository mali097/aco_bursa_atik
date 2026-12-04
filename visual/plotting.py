import os
import folium
import matplotlib.pyplot as plt


def create_route_map(locations: list[dict], best_tour: list[int]) -> folium.Map:
    """En kısa rotayı etkileşimli Folium haritası üzerinde çizer."""
    avg_lat = sum(loc["lat"] for loc in locations) / len(locations)
    avg_lng = sum(loc["lng"] for loc in locations) / len(locations)

    m = folium.Map(location=[avg_lat, avg_lng], zoom_start=12, tiles="OpenStreetMap")

    # Rota çizgisi
    route_coords = [(locations[idx]["lat"], locations[idx]["lng"]) for idx in best_tour]
    folium.PolyLine(
        route_coords,
        color="#1f77b4",
        weight=4,
        opacity=0.85,
        tooltip="En Kısa Geri Dönüşüm Rotası",
    ).add_to(m)

    # Durak işaretçileri (başlangıç/bitiş yeşil, liseler mavi)
    for step, idx in enumerate(best_tour[:-1]):
        loc = locations[idx]
        is_depot = (step == 0)
        color = "green" if is_depot else "blue"
        icon = "home" if is_depot else "info-sign"
        label = f"Başlangıç / Bitiş: {loc['name']}" if is_depot else f"{step}. Durak: {loc['name']}"

        folium.Marker(
            location=[loc["lat"], loc["lng"]],
            popup=folium.Popup(f"<b>{label}</b><br>{loc['address']}", max_width=260),
            tooltip=label,
            icon=folium.Icon(color=color, icon=icon),
        ).add_to(m)

    return m


def plot_convergence(history: list[float], unit: str = "km", save_path: str = "figure/convergence.png"):
    """İterasyonlara göre en iyi mesafe/süre değişimini çizer ve kaydeder."""
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(range(1, len(history) + 1), history, color="#d62728", linewidth=2)
    ax.set_title("ACO Yakınsama Grafiği (İterasyonlara Göre En İyi Değer)", fontsize=12)
    ax.set_xlabel("İterasyon")
    ax.set_ylabel(f"En İyi Toplam Değer ({unit})")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()

    fig.savefig(save_path, dpi=150)
    return fig


def plot_route_static(locations: list[dict], best_tour: list[int], save_path: str = "figure/rota.png"):
    """Rotanın koordinat düzlemindeki özet grafiğini figure/rota.png olarak kaydeder."""
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    lats = [locations[i]["lat"] for i in best_tour]
    lngs = [locations[i]["lng"] for i in best_tour]

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(lngs, lats, "-o", color="#1f77b4", linewidth=2, markersize=7)
    ax.plot(lngs[0], lats[0], "s", color="green", markersize=11, label="Merkez (Belediye)")

    for step, idx in enumerate(best_tour[:-1]):
        ax.annotate(
            f"{step}",
            (locations[idx]["lng"], locations[idx]["lat"]),
            textcoords="offset points",
            xytext=(5, 5),
            fontsize=9,
            fontweight="bold",
        )

    ax.set_title("Bursa Geri Dönüşüm Aracı - En Kısa Rota")
    ax.set_xlabel("Boylam (Longitude)")
    ax.set_ylabel("Enlem (Latitude)")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()

    fig.savefig(save_path, dpi=150)
    plt.close(fig)