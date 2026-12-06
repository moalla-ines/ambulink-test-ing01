# benchmark.py
"""Compare les deux méthodes sur de nombreuses villes et situations aléatoires différentes."""
import sys
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from data import build_city, generate_data
from graph import travel_time_matrix
from dispatch import greedy_dispatch, hungarian_dispatch, evaluate

N_SCENARIOS = int(sys.argv[1]) if len(sys.argv) > 1 else 100

gains, better, equal, worse = [], 0, 0, 0
crit_g, crit_h = [], []
for seed in range(N_SCENARIOS):
    G = build_city(seed)
    ambulances, calls = generate_data(G, seed)
    times = travel_time_matrix(G, ambulances, calls)
    g = evaluate(greedy_dispatch(ambulances, calls, times))
    h = evaluate(hungarian_dispatch(ambulances, calls, times))
    gains.append(100 * (g["score pondéré"] - h["score pondéré"]) / g["score pondéré"])
    if g["temps moyen critiques"] is not None:
        crit_g.append(g["temps moyen critiques"]); crit_h.append(h["temps moyen critiques"])
    if h["score pondéré"] < g["score pondéré"]: better += 1
    elif h["score pondéré"] == g["score pondéré"]: equal += 1
    else: worse += 1

mean_gain = sum(gains) / len(gains)
print(f"=== {N_SCENARIOS} scénarios aléatoires ===")
print(f"Hongrois meilleur : {better}  |  égalité : {equal}  |  gloutonne meilleure : {worse}")
print(f"Gain moyen du hongrois sur le score pondéré : {mean_gain:.1f} %")
print(f"Gain maximal : {max(gains):.1f} %   |   pire cas : {min(gains):.1f} %")
print(f"Temps moyen des critiques : gloutonne {sum(crit_g)/len(crit_g):.1f} min, hongrois {sum(crit_h)/len(crit_h):.1f} min")

# ---------- Visualisation ----------
GREEN, GREY, RED, BLUE, ORANGE = "#2ca02c", "#9e9e9e", "#d62728", "#1f77b4", "#ff7f0e"
fig, axes = plt.subplots(1, 3, figsize=(17, 5.2))

# 1. Qui gagne ?
ax = axes[0]
labels = ["Hongrois\nmeilleur", "Égalité", "Gloutonne\nmeilleure"]
values = [better, equal, worse]
bars = ax.bar(labels, values, color=[GREEN, GREY, RED])
for b, v in zip(bars, values):
    ax.text(b.get_x() + b.get_width() / 2, v + 1, f"{v}", ha="center", fontweight="bold")
ax.set_title("Quelle méthode obtient le meilleur score ?")
ax.set_ylabel("Nombre de scénarios")
ax.set_ylim(0, max(values) * 1.15)

# 2. Distribution du gain
ax = axes[1]
ax.hist([x for x in gains if x > 0], bins=range(0, 40, 2), color=GREEN, label="Gain du hongrois")
ax.hist([x for x in gains if x < 0], bins=range(-12, 1, 2), color=RED, label="Perte du hongrois")
ax.bar(0, equal, width=0.8, color=GREY, label="Égalité (gain nul)", zorder=3)
ax.axvline(0, color="black", linewidth=1)
ax.axvline(mean_gain, color=BLUE, linestyle="--", linewidth=2, label=f"Gain moyen : {mean_gain:.1f} %")
ax.set_title("Gain du hongrois sur le score pondéré")
ax.set_xlabel("Gain (%) par rapport à la gloutonne")
ax.set_ylabel("Nombre de scénarios")
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.legend(frameon=False)

# 3. Cas critiques : scénario par scénario
ax = axes[2]
ax.scatter(crit_g, crit_h, alpha=0.6, color=ORANGE, edgecolor="black", linewidth=0.4)
lim = max(max(crit_g), max(crit_h)) + 1
ax.plot([0, lim], [0, lim], color="black", linestyle="--", linewidth=1, label="Temps égaux")
ax.set_xlim(0, lim); ax.set_ylim(0, lim); ax.set_aspect("equal")
ax.set_title("Temps moyen des cas critiques (min)")
ax.set_xlabel(f"Gloutonne (moyenne {sum(crit_g)/len(crit_g):.1f} min)")
ax.set_ylabel(f"Hongrois (moyenne {sum(crit_h)/len(crit_h):.1f} min)")
ax.text(0.04, 0.95, "au-dessus de la ligne :\nle hongrois est plus lent",
        transform=ax.transAxes, va="top", fontsize=9, color="dimgrey")
ax.legend(frameon=False, loc="lower right")

for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle(f"Validation sur {N_SCENARIOS} scénarios aléatoires : gloutonne vs algorithme hongrois",
             fontsize=14, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig("benchmark.png", dpi=150)
print("Graphique enregistré : benchmark.png")
plt.show()