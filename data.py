# data.py
import random
import networkx as nx

SEED = 42           # pour avoir toujours les mêmes données (reproductible)
GRID_SIZE = 10      # ville de 10 x 10 intersections
N_AMBULANCES = 5
N_CALLS = 10

def build_city(seed=SEED):
    """Crée une ville fictive en grille, avec un temps de trajet (minutes) sur chaque route."""
    random.seed(seed)
    G = nx.grid_2d_graph(GRID_SIZE, GRID_SIZE)   # nœuds = (x, y)
    for u, v in G.edges:
        G.edges[u, v]["time"] = random.randint(1, 4)
    return G

def generate_data(G, seed=SEED):
    """Place les ambulances et les appels sur des intersections différentes."""
    random.seed(seed)
    nodes = random.sample(list(G.nodes), N_AMBULANCES + N_CALLS)

    ambulances = [{"id": f"A{i+1}", "pos": nodes[i]} for i in range(N_AMBULANCES)]

    calls = []
    for j in range(N_CALLS):
        priority = random.choices([1, 2, 3], weights=[0.2, 0.3, 0.5])[0]
        calls.append({"id": f"C{j+1}", "pos": nodes[N_AMBULANCES + j], "priority": priority})
    return ambulances, calls

if __name__ == "__main__":
    G = build_city()
    ambulances, calls = generate_data(G)
    print(f"Ville : {G.number_of_nodes()} intersections, {G.number_of_edges()} routes")
    for a in ambulances: print(a)
    for c in calls: print(c)