# graph.py
import networkx as nx

def travel_time_matrix(G, ambulances, calls):
    """Calcule le temps de trajet le plus court (Dijkstra) entre tous les points utiles.
    Retourne un dictionnaire : times[(id_depart, id_arrivee)] = minutes."""
    points = {a["id"]: a["pos"] for a in ambulances}
    points.update({c["id"]: c["pos"] for c in calls})

    times = {}
    for src_id, src_pos in points.items():
        # Dijkstra depuis ce point vers toute la ville, en utilisant le poids "time"
        dist = nx.single_source_dijkstra_path_length(G, src_pos, weight="time")
        for dst_id, dst_pos in points.items():
            times[(src_id, dst_id)] = dist[dst_pos]
    return times

def shortest_route(G, start, end):
    """Retourne la liste des intersections du plus court chemin (pour la carte)."""
    return nx.dijkstra_path(G, start, end, weight="time")

if __name__ == "__main__":
    from data import build_city, generate_data
    G = build_city()
    ambulances, calls = generate_data(G)
    times = travel_time_matrix(G, ambulances, calls)

    # Affiche la matrice ambulances x appels
    print("Temps de trajet (minutes) ambulance -> appel :")
    print("      " + " ".join(f"{c['id']:>4}" for c in calls))
    for a in ambulances:
        print(f"{a['id']:>4}  " + " ".join(f"{times[(a['id'], c['id'])]:>4}" for c in calls))