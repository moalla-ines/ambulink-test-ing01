SERVICE_TIME = 15                  # minutes passées sur place
WEIGHTS = {1: 3, 2: 2, 3: 1}       # poids selon la priorité

def greedy_dispatch(ambulances, calls, times):
    """Méthode gloutonne : appels traités par priorité, ambulance qui arrive le plus tôt."""
    position = {a["id"]: a["id"] for a in ambulances}   # point où se trouve chaque ambulance
    free_at = {a["id"]: 0 for a in ambulances}          # minute à laquelle elle est libre

    results = []
    for call in sorted(calls, key=lambda c: c["priority"]):
        best_amb, best_arrival = None, float("inf")
        for a in ambulances:
            arrival = free_at[a["id"]] + times[(position[a["id"]], call["id"])]
            if arrival < best_arrival:
                best_amb, best_arrival = a["id"], arrival

        results.append({"call": call["id"], "priority": call["priority"],
                        "ambulance": best_amb, "arrival": best_arrival})
        position[best_amb] = call["id"]
        free_at[best_amb] = best_arrival + SERVICE_TIME
    return results
from scipy.optimize import linear_sum_assignment

def hungarian_dispatch(ambulances, calls, times):
    """Algorithme hongrois appliqué par vagues : les appels les plus prioritaires d'abord."""
    position = {a["id"]: a["id"] for a in ambulances}
    free_at = {a["id"]: 0 for a in ambulances}
    amb_ids = [a["id"] for a in ambulances]

    remaining = sorted(calls, key=lambda c: c["priority"])
    results = []
    while remaining:
        wave = remaining[:len(ambulances)]          # une vague = au plus 1 appel par ambulance
        remaining = remaining[len(ambulances):]

        # Matrice des coûts : poids x heure d'arrivée (ambulances en lignes, appels en colonnes)
        cost = [[WEIGHTS[c["priority"]] * (free_at[a] + times[(position[a], c["id"])])
                 for c in wave] for a in amb_ids]
        rows, cols = linear_sum_assignment(cost)

        for r, c in zip(rows, cols):
            amb, call = amb_ids[r], wave[c]
            arrival = free_at[amb] + times[(position[amb], call["id"])]
            results.append({"call": call["id"], "priority": call["priority"],
                            "ambulance": amb, "arrival": arrival})
            position[amb] = call["id"]
            free_at[amb] = arrival + SERVICE_TIME
    return sorted(results, key=lambda r: r["priority"])
def evaluate(results):
    """Indicateurs pour comparer les méthodes."""
    arrivals = [r["arrival"] for r in results]
    critical = [r["arrival"] for r in results if r["priority"] == 1]
    load = {}
    for r in results:
        load[r["ambulance"]] = load.get(r["ambulance"], 0) + 1
    return {
        "score pondéré": sum(WEIGHTS[r["priority"]] * r["arrival"] for r in results),
        "temps moyen": round(sum(arrivals) / len(arrivals), 1),
"temps moyen critiques": round(sum(critical) / len(critical), 1) if critical else None,
"temps max": max(arrivals),
        "appels par ambulance": dict(sorted(load.items())),
    }

if __name__ == "__main__":
    from data import build_city, generate_data
    from graph import travel_time_matrix
    G = build_city()
    ambulances, calls = generate_data(G)
    times = travel_time_matrix(G, ambulances, calls)

    for name, method in [("Méthode gloutonne", greedy_dispatch),
                         ("Algorithme hongrois (par vagues)", hungarian_dispatch)]:
        res = method(ambulances, calls, times)
        print(f"\n=== {name} ===")
        for r in res:
            print(f"{r['call']:>4} (prio {r['priority']}) -> {r['ambulance']}  arrivée à {r['arrival']} min")
        print(evaluate(res))