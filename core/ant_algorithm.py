import numpy as np


class AntColonyOptimizer:
    """
    Gezgin Satıcı Problemi (TSP) için Karınca Kolonisi Algoritması (ACO).
    Belirlenen başlangıç noktasından (0: Belediye) çıkıp tüm lokasyonları
    birer kez gezerek tekrar başlangıca dönen en kısa rotayı bulur.
    """

    def __init__(
        self,
        distance_matrix: np.ndarray,
        ant_count: int = 20,
        iterations: int = 100,
        alpha: float = 1.0,
        beta: float = 2.0,
        evaporation_rate: float = 0.5,
        q: float = 100.0,
        start_node: int = 0,
    ):
        self.distance_matrix = np.array(distance_matrix, dtype=float)
        self.n_nodes = len(distance_matrix)
        self.ant_count = ant_count
        self.iterations = iterations
        self.alpha = alpha
        self.beta = beta
        self.evaporation_rate = evaporation_rate
        self.q = q
        self.start_node = start_node

        # Başlangıç feromon matrisi (tüm yollar başlangıçta eşit)
        self.pheromone = np.ones((self.n_nodes, self.n_nodes), dtype=float)

        # Sezgisel bilgi matrisi: eta = 1 / mesafe (sıfıra bölme hatasını önlemek için köşegen 0)
        with np.errstate(divide="ignore"):
            self.heuristic = np.where(self.distance_matrix > 0, 1.0 / self.distance_matrix, 0.0)

    def _select_next_node(self, current: int, unvisited: list[int]) -> int:
        """Mevcut noktadan gidilmemiş noktalara geçiş olasılıklarını hesaplar ve birini seçer."""
        pheromone_vals = self.pheromone[current, unvisited] ** self.alpha
        heuristic_vals = self.heuristic[current, unvisited] ** self.beta
        attractiveness = pheromone_vals * heuristic_vals

        total = attractiveness.sum()
        if total == 0:
            # Çok nadir durumda tüm ağırlıklar 0 olursa eşit olasılıkla seç
            probabilities = np.ones(len(unvisited)) / len(unvisited)
        else:
            probabilities = attractiveness / total

        return int(np.random.choice(unvisited, p=probabilities))

    def _construct_tour(self) -> tuple[list[int], float]:
        """Tek bir karınca için tam tur (başlangıç -> tüm okullar -> başlangıç) oluşturur."""
        tour = [self.start_node]
        unvisited = [i for i in range(self.n_nodes) if i != self.start_node]
        total_distance = 0.0

        current = self.start_node
        while unvisited:
            next_node = self._select_next_node(current, unvisited)
            total_distance += self.distance_matrix[current, next_node]
            tour.append(next_node)
            unvisited.remove(next_node)
            current = next_node

        # Başlangıç noktasına (Belediye) geri dönüş
        total_distance += self.distance_matrix[current, self.start_node]
        tour.append(self.start_node)

        return tour, total_distance

    def _update_pheromones(self, all_tours: list[tuple[list[int], float]]) -> None:
        """Feromon buharlaşması ve karıncaların bıraktığı yeni feromonların eklenmesi."""
        # 1. Buharlaşma
        self.pheromone *= (1.0 - self.evaporation_rate)

        # 2. Yeni feromon bırakma (kısa turlar daha fazla feromon bırakır)
        for tour, dist in all_tours:
            if dist <= 0:
                continue
            deposit = self.q / dist
            for i in range(len(tour) - 1):
                u, v = tour[i], tour[i + 1]
                self.pheromone[u, v] += deposit

    def run(self) -> tuple[list[int], float, list[float]]:
        """
        Algoritmayı çalıştırır.
        Döndürür: (en_iyi_rota, en_iyi_mesafe, iterasyon_bazli_en_iyi_mesafeler)
        """
        best_tour = []
        best_distance = float("inf")
        history = []

        for _ in range(self.iterations):
            all_tours = []
            for _ in range(self.ant_count):
                tour, dist = self._construct_tour()
                all_tours.append((tour, dist))

                if dist < best_distance:
                    best_distance = dist
                    best_tour = tour

            self._update_pheromones(all_tours)
            history.append(best_distance)

        return best_tour, best_distance, history


# Test etmek için:
if __name__ == "__main__":
    import os
    import sys
    from dotenv import load_dotenv

    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from data.coordinates import fetch_coordinates
    from core.matrix_utils import build_driving_matrices

    load_dotenv()
    key = os.getenv("GOOGLE_MAPS_API_KEY")
    locs = fetch_coordinates(key)
    dist_mat, dur_mat = build_driving_matrices(key, locs)

    aco = AntColonyOptimizer(
        distance_matrix=dist_mat,
        ant_count=20,
        iterations=100,
        alpha=1.0,
        beta=2.0,
        evaporation_rate=0.5,
    )
    best_tour, best_dist, history = aco.run()

    # Bulunan rotanın toplam sürüş süresini de hesaplayalım
    total_duration = sum(dur_mat[best_tour[i], best_tour[i + 1]] for i in range(len(best_tour) - 1))

    print(f"En Kısa Toplam Mesafe: {best_dist:.2f} km")
    print(f"Tahmini Toplam Süre:   {total_duration:.1f} dakika")
    print("\nEn Verimli Geri Dönüşüm Rotası:")
    for step, idx in enumerate(best_tour):
        print(f"  {step + 1:2d}. {locs[idx]['name']}")