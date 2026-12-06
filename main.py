# main.py
"""AmbuLink – Test PFE ING-01 : affectation de 10 appels d'urgence à 5 ambulances.

Étapes :
1. Génération d'une ville fictive (graphe en grille) et des données (ambulances, appels).
2. Calcul des temps de trajet les plus courts avec Dijkstra.
3. Affectation avec deux méthodes : gloutonne et algorithme hongrois (par vagues).
4. Comparaison des résultats et visualisation des itinéraires.
"""
from data import build_city, generate_data
from graph import travel_time_matrix
from dispatch import greedy_dispatch, hungarian_dispatch, evaluate
from visualize import plot_comparison


def print_assignments(title, results):
    print(f"\n=== {title} ===")
    print(f"{'Appel':<6}{'Priorité':<10}{'Ambulance':<11}{'Arrivée (min)':>13}")
    for r in sorted(results, key=lambda r: (r["priority"], r["arrival"])):
        print(f"{r['call']:<6}{r['priority']:<10}{r['ambulance']:<11}{r['arrival']:>13}")


def print_comparison(metrics_by_method):
    names = list(metrics_by_method)
    rows = ["score pondéré", "temps moyen", "temps moyen critiques", "temps max"]
    print("\n=== Comparaison ===")
    print(f"{'Indicateur':<24}" + "".join(f"{n:>14}" for n in names))
    for row in rows:
        print(f"{row:<24}" + "".join(f"{metrics_by_method[n][row]:>14}" for n in names))

    base, opt = (metrics_by_method[n]["score pondéré"] for n in names)
    gain = round(100 * (base - opt) / base, 1)
    print(f"\nGain du hongrois sur le score pondéré : {gain} %")


def main():
    # 1. Données
    G = build_city()
    ambulances, calls = generate_data(G)
    print(f"Ville fictive : {G.number_of_nodes()} intersections, {G.number_of_edges()} routes")
    print(f"{len(ambulances)} ambulances, {len(calls)} appels "
          f"({sum(c['priority'] == 1 for c in calls)} critiques)")

    # 2. Temps de trajet (Dijkstra)
    times = travel_time_matrix(G, ambulances, calls)

    # 3. Affectations
    greedy = greedy_dispatch(ambulances, calls, times)
    hungarian = hungarian_dispatch(ambulances, calls, times)
    print_assignments("Méthode gloutonne", greedy)
    print_assignments("Algorithme hongrois (par vagues)", hungarian)

    # 4. Comparaison et carte
    metrics = {"Gloutonne": evaluate(greedy), "Hongrois": evaluate(hungarian)}
    print_comparison(metrics)
    plot_comparison(G, ambulances, calls, [
        ("Méthode gloutonne", greedy, metrics["Gloutonne"]),
        ("Algorithme hongrois (par vagues)", hungarian, metrics["Hongrois"]),
    ])


if __name__ == "__main__":
    main()