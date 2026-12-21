"""Build README charts from the same exports used for the delivery report."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "figures"
OUT.mkdir(exist_ok=True, parents=True)
orders = pd.read_csv(ROOT / "powerbi_data/fact_orders.csv")
scores = pd.read_csv(ROOT / "powerbi_data/model_comparison.csv")
eta = pd.read_csv(ROOT / "outputs/eta_scenarios.csv")
red, mint, gray, white = "#ff7857", "#81dfc9", "#777f93", "#f6f5f2"
plt.rcParams.update({
    "figure.facecolor": "#151519", "axes.facecolor": "#151519",
    "text.color": white, "xtick.color": "#d4d5dc", "ytick.color": "#d4d5dc",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.bottom": False, "axes.spines.left": False,
    "font.size": 11, "xtick.major.size": 0, "ytick.major.size": 0,
})


def panel(title, note, height=4.4):
    fig, ax = plt.subplots(figsize=(11, height))
    fig.text(.04, .90, title, fontsize=18, weight="bold")
    fig.text(.04, .815, note, fontsize=11, color="#c0c1cf")
    fig.subplots_adjust(left=.20, right=.94, top=.74, bottom=.12)
    return fig, ax


def save(fig, name):
    fig.savefig(OUT / (name + ".png"), dpi=155)
    plt.close(fig)


def bars(values, highlight, title, note, name, fmt):
    fig, ax = panel(title, note)
    colors = [red if key == highlight else gray for key in values.index]
    row = ax.barh(values.index, values, color=colors, height=.60)
    ax.bar_label(row, labels=[fmt.format(n) for n in values], padding=8, weight="bold")
    ax.set_xlim(0, values.max() * 1.16)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(axis="y", pad=11)
    save(fig, name)


bars(scores.set_index("model").mae.sort_values(ascending=False), "Gradient Boosting",
     "How far off were the estimates?", "Mean absolute error in minutes across the same five folds. Lower is better.",
     "model_mae", "{:.2f}")
bands = orders.sort_values("time_band_order").groupby("time_band", sort=False)
bars(bands.abs_error.mean(), "Over 60 min", "The biggest misses came on the longest deliveries",
     "Mean absolute error in minutes, grouped by actual delivery time.",
     "error_by_duration", "{:.2f}")
routes = orders.sort_values("distance_band_order").groupby("distance_band", sort=False)
bars(routes.is_over_45.mean() * 100, "8+ km", "How often did a delivery take over 45 minutes?",
     "Share of orders in each distance band. The last group covers routes longer than 8 km.",
     "route_delays", "{:.1f}%")

zone = ["suburbs_north", "suburbs_south", "uptown", "midtown", "downtown"]
weather = ["clear", "cloudy", "rain", "heavy_rain", "unknown"]
groups = orders.groupby(["city_zone", "weather"]).is_over_45
rates = groups.mean().unstack().loc[zone, weather] * 100
sizes = groups.size().unstack().loc[zone, weather]
fig, ax = panel("Where did deliveries take over 45 minutes?",
                "Percentage of orders in each zone and weather group. An asterisk marks fewer than 50 orders.", 5)
ax.imshow(rates, aspect="auto", vmin=0, cmap=LinearSegmentedColormap.from_list(
    "delay", ["#292931", "#8c3725", "#ba3a19"]))
ax.set_xticks(range(5), ["Clear", "Cloudy", "Rain", "Heavy rain", "Unknown"])
ax.set_yticks(range(5), ["North suburbs", "South suburbs", "Uptown", "Midtown", "Downtown"])
ax.tick_params(pad=10)
for i, j in np.ndindex(rates.shape):
    label = f"{rates.iloc[i, j]:.1f}%" + (" *" if sizes.iloc[i, j] < 50 else "")
    ax.text(j, i, label, ha="center", va="center", weight="bold")
save(fig, "zone_weather")

fig, ax = panel("What changes when every ETA gets a buffer?",
                "The same 8,000 orders at each setting. Each bar shows how many fell into each group.", 5.8)
fig.subplots_adjust(left=.10, right=.96, top=.68, bottom=.14)
bottom = np.zeros(len(eta))
for col, label, color in [
    ("late_over_5", "Over 5 min late", red),
    ("within_5", "Within 5 min", "#555d74"),
    ("early_over_5", "Over 5 min early", mint),
]:
    row = ax.bar(eta.extra_minutes, eta[col], bottom=bottom, color=color, label=label, width=.76)
    if col == "within_5":
        ax.bar_label(row, labels=[f"{v:,}" for v in eta[col]], label_type="center", weight="bold")
    bottom += eta[col].to_numpy()
ax.legend(ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(.5, 1.00))
ax.set_xticks(eta.extra_minutes, ["Original"] + [f"+{x} min" for x in eta.extra_minutes[1:]])
ax.tick_params(pad=9)
ax.set_yticks(range(0, 8001, 2000), ["0", "2,000", "4,000", "6,000", "8,000"])
ax.set_ylim(0, 8000)
save(fig, "eta_tradeoff")

