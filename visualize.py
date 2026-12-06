# visualize.py
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from graph import shortest_route

PRIORITY_COLORS = {1: "#d62728", 2: "#ff7f0e", 3: "#2ca02c"}   # critique / urgent / non urgent
PRIORITY_LABELS = {1: "Critique", 2: "Urgent", 3: "Non urgent"}
AMB_COLORS = ["#1f77b4", "#9467bd", "#8c564b", "#e377c2", "#17becf"]


def draw_city(ax, G):
    """Dessine les routes : plus le trait est épais et foncé, plus la route est lente."""
    for u, v, d in G.edges(data=True):
        t = d["time"]
        ax.plot([u[0], v[0]], [u[1], v[1]], color="grey",
                linewidth=0.5 + t * 0.6, alpha=0.12 + t * 0.07, zorder=1)


def draw_routes(ax, G, ambulances, calls, results):
    """Trace, pour chaque ambulance, son itinéraire Dijkstra : départ -> appel 1 -> appel 2."""
    pos = {a["id"]: a["pos"] for a in ambulances}
    pos.update({c["id"]: c["pos"] for c in calls})

    for i, amb in enumerate(ambulances):
        color = AMB_COLORS[i % len(AMB_COLORS)]
        stops = [r for r in results if r["ambulance"] == amb["id"]]
        stops.sort(key=lambda r: r["arrival"])                   # ordre de passage
        current = amb["id"]
        for k, r in enumerate(stops):
            path = shortest_route(G, pos[current], pos[r["call"]])
            xs, ys = zip(*path)
            ax.plot(xs, ys, color=color, linewidth=3,
                    linestyle="-" if k == 0 else "--", alpha=0.85, zorder=2)
            current = r["call"]


def draw_points(ax, ambulances, calls, results):
    arrival = {r["call"]: r["arrival"] for r in results}
    for i, a in enumerate(ambulances):
        x, y = a["pos"]
        ax.scatter(x, y, marker="s", s=260, color=AMB_COLORS[i % len(AMB_COLORS)],
                   edgecolor="black", zorder=4)
        ax.text(x, y, a["id"], color="white", ha="center", va="center",
                fontsize=7, fontweight="bold", zorder=5)
    for c in calls:
        x, y = c["pos"]
        ax.scatter(x, y, marker="o", s=230, color=PRIORITY_COLORS[c["priority"]],
                   edgecolor="black", zorder=4)
        ax.text(x, y, c["id"].replace("C", ""), color="white", ha="center", va="center",
                fontsize=7, fontweight="bold", zorder=5)
        ax.text(x + 0.22, y + 0.22, f"{arrival[c['id']]} min", fontsize=7, zorder=5,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))


def plot_comparison(G, ambulances, calls, methods, filename="comparaison.png"):
    """methods = liste de (titre, résultats, indicateurs)."""
    fig, axes = plt.subplots(1, len(methods), figsize=(8 * len(methods), 8.5))
    for ax, (title, results, metrics) in zip(axes, methods):
        draw_city(ax, G)
        draw_routes(ax, G, ambulances, calls, results)
        draw_points(ax, ambulances, calls, results)
        ax.set_title(f"{title}\nScore pondéré : {metrics['score pondéré']}  ·  "
                     f"temps moyen : {metrics['temps moyen']} min  ·  "
                     f"critiques : {metrics['temps moyen critiques']} min",
                     fontsize=11)
        ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)

    legend = [Line2D([0], [0], marker="o", color="w", markerfacecolor=PRIORITY_COLORS[p],
                     markeredgecolor="black", markersize=11, label=PRIORITY_LABELS[p]) for p in (1, 2, 3)]
    legend += [Line2D([0], [0], marker="s", color="w", markerfacecolor="lightgrey",
                      markeredgecolor="black", markersize=11, label="Ambulance (position de départ)"),
               Line2D([0], [0], color="black", linewidth=3, label="1er trajet"),
               Line2D([0], [0], color="black", linewidth=3, linestyle="--", label="2e trajet")]
    fig.legend(handles=legend, loc="lower center", ncol=6, frameon=False, fontsize=10)
    fig.suptitle("AmbuLink – Affectation de 10 appels à 5 ambulances "
                 "(itinéraires calculés avec Dijkstra)", fontsize=14, fontweight="bold")
    fig.tight_layout(rect=[0, 0.05, 1, 0.95])
    fig.savefig(filename, dpi=150)
    print(f"Carte enregistrée : {filename}")
    plt.show()


if __name__ == "__main__":
    from data import build_city, generate_data
    from graph import travel_time_matrix
    from dispatch import greedy_dispatch, hungarian_dispatch, evaluate

    G = build_city()
    ambulances, calls = generate_data(G)
    times = travel_time_matrix(G, ambulances, calls)

    greedy = greedy_dispatch(ambulances, calls, times)
    hungarian = hungarian_dispatch(ambulances, calls, times)
    plot_comparison(G, ambulances, calls, [
        ("Méthode gloutonne", greedy, evaluate(greedy)),
        ("Algorithme hongrois (par vagues)", hungarian, evaluate(hungarian)),
    ])