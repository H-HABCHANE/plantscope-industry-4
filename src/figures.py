"""Dessine les graphiques du README à partir des CSV. Nécessite matplotlib."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from data import ROOT, load
from matplotlib.colors import LinearSegmentedColormap

FIG = ROOT / "docs/figures"
BLUE, ORANGE, CONTEXT = "#257de0", "#f47230", "#b9bfc6"
INK, SOFT, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "text.color": INK,
        "axes.edgecolor": AXIS,
        "xtick.color": SOFT,
        "ytick.color": SOFT,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
    }
)


def canvas(title, subtitle, height, left, right, bottom):
    fig, ax = plt.subplots(figsize=(9, height))
    fig.subplots_adjust(left=left, right=right, bottom=bottom, top=1 - 0.95 / height)
    fig.text(0.02, 1 - 0.32 / height, title, size=13.5, weight="bold")
    fig.text(0.02, 1 - 0.60 / height, subtitle, size=9.5, color=SOFT)
    return fig, ax


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def ratio(rows, top, bottom):
    return sum(r[top] for r in rows) / sum(r[bottom] for r in rows)


def fr(value, digits=1, sign=False):
    return f"{value:{'+' if sign else ''}.{digits}f}".replace(".", ",").replace("-", "−")


def label(month):
    return f"{month[5:]}/{month[2:4]}"


def heatmap(sites, facts, months):
    """Écart mensuel à la cible, usine par usine. Échelle divergente centrée sur zéro."""
    names = {s["Code"]: s["Usine"] for s in sites}
    gap = {
        c: [
            100
            * (
                ratio([r for r in facts if r["Code"] == c and r["Mois"] == m], "KWh", "CibleKWh")
                - 1
            )
            for m in months
        ]
        for c in names
    }
    order = sorted(names, key=lambda c: -sum(gap[c][-5:]))
    fig, ax = canvas(
        "Valmont est la seule usine durablement au-dessus de sa cible",
        "Écart mensuel de consommation (kWh/t) par rapport à la cible, en %. Données simulées.",
        4.6,
        0.12,
        0.9,
        0.1,
    )
    limit = max(abs(v) for row in gap.values() for v in row)
    cmap = LinearSegmentedColormap.from_list(
        "ecart", ["#1757ac", "#84b9f3", "#efefef", "#f6a57c", "#c9480d"]
    )
    image = ax.pcolormesh(
        [gap[c] for c in order], cmap=cmap, vmin=-limit, vmax=limit, edgecolors="white", linewidth=2
    )
    ax.invert_yaxis()
    ax.set_yticks([i + 0.5 for i in range(len(order))], [names[c] for c in order], color=INK)
    ax.set_xticks([i + 0.5 for i in range(0, len(months), 3)], [label(m) for m in months[::3]])
    ax.spines[["left", "bottom"]].set_visible(False)
    bar = fig.colorbar(image, cax=fig.add_axes([0.925, 0.1, 0.014, 0.69]))
    bar.outline.set_visible(False)
    bar.set_ticks([-15, 0, 15], labels=["−15 %", "0", "+15 %"])
    save(fig, "ecart-cible-usines")


def intensity(facts, months):
    rows = [[r for r in facts if r["Code"] == "FR02" and r["Mois"] == m] for m in months]
    real = [ratio(r, "KWh", "Tonnes") for r in rows]
    goal = [ratio(r, "CibleKWh", "Tonnes") for r in rows]
    late = [r for r in facts if r["Code"] == "FR02" and r["Mois"] >= "2026-07"]
    excess = 100 * (ratio(late, "KWh", "CibleKWh") - 1)
    fig, ax = canvas(
        f"À Valmont, la consommation dépasse la cible de {fr(excess)} % depuis juillet 2026",
        "Énergie par tonne produite (kWh/t), décembre 2024 à novembre 2026. L'axe ne part pas de zéro.",
        4.2,
        0.09,
        0.85,
        0.12,
    )
    x = range(len(months))
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.plot(x, goal, color=SOFT, lw=1.5, dashes=(4, 3))
    ax.plot(x, real, color=ORANGE, lw=2, solid_capstyle="round")
    ax.plot(x[-1], real[-1], "o", ms=8, color=ORANGE, mec="white", mew=1.5)
    for name, v in [("Consommation", real[-1]), ("Cible", goal[-1])]:
        ax.annotate(
            f"{name}\n{v:,.0f}".replace(",", " "),
            (x[-1], v),
            (12, 0),
            textcoords="offset points",
            va="center",
        )
    ax.set_xticks(list(x)[::3], [label(m) for m in months[::3]])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", " "))
    ax.spines["left"].set_visible(False)
    save(fig, "valmont-consommation")


def controls(facts, months):
    def share(rows):
        return [
            100 * ratio([r for r in rows if r["Mois"] == m], "Conformes", "Realises")
            for m in months
        ]

    valmont = share([r for r in facts if r["Code"] == "FR02"])
    others = share([r for r in facts if r["Code"] != "FR02"])
    fig, ax = canvas(
        "La conformité des contrôles baisse à Valmont sur la même période",
        "Contrôles conformes, en % des contrôles réalisés. L'axe ne part pas de zéro. Données simulées.",
        4.2,
        0.09,
        0.85,
        0.12,
    )
    x = range(len(months))
    ax.grid(axis="y", color=GRID, lw=0.8)
    for values, color, name in [
        (others, CONTEXT, "Sept autres\nusines"),
        (valmont, ORANGE, "Valmont"),
    ]:
        ax.plot(x, values, color=color, lw=2, solid_capstyle="round")
        ax.plot(x[-1], values[-1], "o", ms=8, color=color, mec="white", mew=1.5)
        ax.annotate(
            f"{name}\n{fr(values[-1])} %",
            (x[-1], values[-1]),
            (12, 0),
            textcoords="offset points",
            va="center",
        )
    ax.set_xticks(list(x)[::3], [label(m) for m in months[::3]])
    ax.set_ylim(top=100.6)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f} %")
    ax.spines["left"].set_visible(False)
    save(fig, "conformite-controles")


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    tables = load()
    periods = [r["Mois"] for r in tables["Calendrier"]]
    heatmap(tables["Sites"], tables["Production"], periods)
    intensity(tables["Production"], periods)
    controls(tables["Production"], periods)
