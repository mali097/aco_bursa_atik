import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from config import (
    DEFAULT_ALPHA,
    DEFAULT_ANT_COUNT,
    DEFAULT_BETA,
    DEFAULT_EVAPORATION,
    DEFAULT_ITERATIONS,
    DEFAULT_Q,
    get_api_key,
)
from core.ant_algorithm import AntColonyOptimizer
from core.haversine import build_haversine_matrix
from core.matrix_utils import build_driving_matrices
from data.coordinates import fetch_coordinates
from visual.plotting import create_route_map, plot_convergence, plot_route_static

st.set_page_config(page_title="Bursa Geri Dönüşüm Rota Optimizasyonu (ACO)", layout="wide")

st.title("♻️ Bursa Belediyesi Geri Dönüşüm Rota Optimizasyonu")
st.markdown(
    "**Senaryo 3:** Bursa Büyükşehir Belediyesine bağlı geri dönüşüm aracının 12 farklı liseden "
    "atık toplayıp merkeze dönmesi için **Google Maps API** ve **Karınca Kolonisi Algoritması (ACO)** "
    "kullanılarak en verimli rotanın belirlenmesi."
)


@st.cache_data(show_spinner="Google Maps API'den koordinat ve sürüş mesafeleri alınıyor...")
def load_route_data():
    api_key = get_api_key()
    locations = fetch_coordinates(api_key)
    dist_matrix, dur_matrix = build_driving_matrices(api_key, locations)
    haversine_matrix = build_haversine_matrix(locations)
    return locations, dist_matrix, dur_matrix, haversine_matrix


# Kenar çubuğu (Parametreler)
st.sidebar.header("⚙️ ACO Parametreleri")
objective = st.sidebar.radio("Optimizasyon Hedefi", ["En Kısa Mesafe (km)", "En Kısa Süre (dk)"])
ant_count = st.sidebar.slider("Karınca Sayısı", min_value=5, max_value=100, value=DEFAULT_ANT_COUNT, step=5)
iterations = st.sidebar.slider("İterasyon Sayısı", min_value=10, max_value=300, value=DEFAULT_ITERATIONS, step=10)
alpha = st.sidebar.slider("Alpha (α - Feromon Önemi)", min_value=0.1, max_value=5.0, value=DEFAULT_ALPHA, step=0.1)
beta = st.sidebar.slider("Beta (β - Mesafe Önemi)", min_value=0.1, max_value=5.0, value=DEFAULT_BETA, step=0.1)
evaporation = st.sidebar.slider(
    "Buharlaşma Oranı (ρ)", min_value=0.1, max_value=0.9, value=DEFAULT_EVAPORATION, step=0.05
)

# Verileri yükle
try:
    locations, dist_matrix, dur_matrix, haversine_matrix = load_route_data()
except Exception as e:
    st.error(f"Veri yüklenirken hata oluştu: {e}")
    st.stop()

# Lokasyon listesini göster
with st.expander("📍 Bursa Lokasyon Listesi (1 Merkez + 12 Lise)", expanded=False):
    df_locs = pd.DataFrame(locations)
    df_locs.index = range(len(df_locs))
    st.dataframe(df_locs[["name", "lat", "lng", "address"]], use_container_width=True)

# Algoritmayı başlatma butonu
if st.button("🚀 Rotayı Optimize Et", type="primary"):
    target_matrix = dist_matrix if objective == "En Kısa Mesafe (km)" else dur_matrix
    unit = "km" if objective == "En Kısa Mesafe (km)" else "dk"

    with st.spinner("Karınca Kolonisi Algoritması en iyi rotayı arıyor..."):
        aco = AntColonyOptimizer(
            distance_matrix=target_matrix,
            ant_count=ant_count,
            iterations=iterations,
            alpha=alpha,
            beta=beta,
            evaporation_rate=evaporation,
            q=DEFAULT_Q,
            start_node=0,
        )
        best_tour, best_cost, history = aco.run()

        total_km = sum(dist_matrix[best_tour[i], best_tour[i + 1]] for i in range(len(best_tour) - 1))
        total_min = sum(dur_matrix[best_tour[i], best_tour[i + 1]] for i in range(len(best_tour) - 1))
        total_hav = sum(haversine_matrix[best_tour[i], best_tour[i + 1]] for i in range(len(best_tour) - 1))

        plot_route_static(locations, best_tour)

        st.session_state["result"] = {
            "best_tour": best_tour,
            "history": history,
            "unit": unit,
            "total_km": total_km,
            "total_min": total_min,
            "total_hav": total_hav,
        }

# Sonuçları göster
if "result" in st.session_state:
    res = st.session_state["result"]
    best_tour = res["best_tour"]

    col1, col2, col3 = st.columns(3)
    col1.metric("🛣️ Toplam Gerçek Sürüş Mesafesi", f"{res['total_km']:.2f} km")
    col2.metric("⏱️ Tahmini Toplam Süre", f"{res['total_min']:.1f} dk")
    col3.metric("📏 Kuş Uçuşu (Haversine) Mesafesi", f"{res['total_hav']:.2f} km")

    left, right = st.columns([1.2, 1])

    with left:
        st.subheader("🗺️ Harita Üzerinde En Kısa Rota")
        route_map = create_route_map(locations, best_tour)
        st_folium(route_map, width=700, height=500, returned_objects=[])

    with right:
        st.subheader("📈 İterasyonlara Göre Yakınsama Grafiği")
        fig = plot_convergence(res["history"], unit=res["unit"])
        st.pyplot(fig)

    # Adım adım rota tablosu
    st.subheader("📋 Adım Adım Rota Sıralaması")
    steps = []
    for i in range(len(best_tour) - 1):
        u, v = best_tour[i], best_tour[i + 1]
        steps.append({
            "Adım": i + 1,
            "Çıkış Noktası": locations[u]["name"],
            "Varış Noktası": locations[v]["name"],
            "Mesafe (km)": round(dist_matrix[u, v], 2),
            "Süre (dk)": round(dur_matrix[u, v], 1),
        })
    st.dataframe(pd.DataFrame(steps), use_container_width=True, hide_index=True)