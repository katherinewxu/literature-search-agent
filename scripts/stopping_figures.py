"""Figures for the stopping result, rebuilt offline from the committed analysis tables.

    python scripts/stopping_figures.py [analysis/webfp] [docs/figures]

Reads analysis/webfp/stopping_ablation.md (T=0, closed graph + live web) and
analysis/webfp/ablation_repeats.md (T=0.7, 3 repeats, closed graph). Writes:
  figS1_stopping_tradeoff.png   recall vs F1 per arm (agent, no-stop, prompt-only, no-loop)
  figS2_gap_decomposition.png   no-loop - agent recall gap split into stopping vs the rest
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, MaxNLocator  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
ARM_STYLE = {  # arm -> (label, color, marker); no-loop is the neutral reference
    "agent": ("agent", "#2a78d6", "o"),
    "no-stop": ("agent, STOP rejected", "#eb6834", "s"),
    "prompt-only": ("agent, 'use full budget' prompt", "#1baf7a", "D"),
    "no-loop": ("no-loop query list", MUTED, "^"),
}
SHORT = FuncFormatter(lambda v, _: f"{v:.2f}".replace("0.", "."))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "pdf.fonttype": 42})


def sections(path: Path) -> dict[str, dict[str, dict[str, float]]]:
    """'## title' -> arm -> {column: value} from the first arm table of each section."""
    out, title, header = {}, None, None
    for line in path.read_text().splitlines():
        if line.startswith("#"):
            title, header = line.lstrip("# ").strip(), None
            continue
        if not line.startswith("|") or title is None:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] == "arm":
            header = cells
        elif header and cells[0] in ARM_STYLE and not set(cells[1]) <= set("-"):
            vals = {}
            for k, v in zip(header[1:], cells[1:]):
                try:
                    vals[k] = float(v)
                except ValueError:
                    pass
            out.setdefault(title, {})[cells[0]] = vals
        elif cells[0].startswith("comparison"):
            header = None
    return out


def find(secs, *needles):
    for t, arms in secs.items():
        if all(n in t for n in needles):
            return t, arms
    raise KeyError(needles)


def style(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, length=2)
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def fig_tradeoff(abl, rep, out: Path):
    # Drawn at the report's text width (5.5 in) so the type prints at its nominal size.
    panels = [
        ("Closed, transfer", find(rep, "Haiku, transfer: T=0.7")[1]),
        ("Closed, eval", find(rep, "Haiku, eval: T=0.7")[1]),
        ("Live web, transfer", find(abl, "web transfer, B=40")[1]),
        ("Live web, eval", find(abl, "web eval, B=40")[1]),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(5.5, 1.95), facecolor=SURFACE)
    for ax, (title, arms) in zip(axes, panels):
        style(ax)
        a = arms["agent"]
        for arm in ("no-stop", "prompt-only"):
            if arm in arms:
                b = arms[arm]
                ax.annotate("", xy=(b["recall"], b["f1"]), xytext=(a["recall"], a["f1"]),
                            arrowprops=dict(arrowstyle="-|>", color=ARM_STYLE[arm][1], lw=1.2,
                                            shrinkA=5, shrinkB=5))
        for arm, m in arms.items():
            label, color, marker = ARM_STYLE[arm]
            ax.scatter(m["recall"], m["f1"], s=34, color=color, marker=marker, zorder=3,
                       edgecolors=SURFACE, linewidths=0.8, label=label)
        xs = [m["recall"] for m in arms.values()]
        ys = [m["f1"] for m in arms.values()]
        px, py = (max(xs) - min(xs)) * 0.25 + 0.01, (max(ys) - min(ys)) * 0.35 + 0.01
        ax.set_xlim(min(xs) - px, max(xs) + px)
        ax.set_ylim(min(ys) - py, max(ys) + py)
        ax.set_title(title, color=INK, fontsize=7.5, loc="left")
        ax.xaxis.set_major_locator(MaxNLocator(3))
        ax.yaxis.set_major_locator(MaxNLocator(4))
        ax.xaxis.set_major_formatter(SHORT)
        ax.yaxis.set_major_formatter(SHORT)
        ax.set_xlabel("recall", color=MUTED)
    axes[0].set_ylabel("F1", color=MUTED)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.03),
               columnspacing=1.0, handletextpad=0.2)
    fig.tight_layout(rect=(0, 0, 1, 0.91), w_pad=0.6)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)


def fig_decomposition(abl, out: Path):
    rows = [
        ("closed, transfer, B=20", "Haiku, transfer, B=20"),
        ("closed, transfer, B=40", "Haiku, transfer, B=40"),
        ("closed, eval, B=20", "Haiku, eval, B=20"),
        ("closed, eval, B=40", "Haiku, eval, B=40"),
        ("live web, transfer, B=40", "web transfer, B=40"),
        ("live web, eval, B=40", "web eval, B=40"),
    ]
    fig, ax = plt.subplots(figsize=(6.2, 2.6), facecolor=SURFACE)
    style(ax)
    ax.grid(True, axis="x", color=GRID, linewidth=0.6)
    ax.grid(False, axis="y")
    stop_c, rest_c = ARM_STYLE["no-stop"][1], "#c3c2b7"
    for i, (label, key) in enumerate(reversed(rows)):
        arms = find(abl, key)[1]
        stop = arms["no-stop"]["recall"] - arms["agent"]["recall"]
        rest = arms["no-loop"]["recall"] - arms["no-stop"]["recall"]
        ax.barh(i, stop, color=stop_c, height=0.6, edgecolor=SURFACE, linewidth=2,
                label="recovered by rejecting STOP" if i == 0 else None)
        ax.barh(i, rest, left=stop, color=rest_c, height=0.6, edgecolor=SURFACE, linewidth=2,
                label="remaining (fewer inclusions)" if i == 0 else None)
        total = stop + rest
        share = f"{stop / total:.0%} from stopping" if total > 0 else ""
        ax.text(max(total, stop) + 0.004, i, f"gap {total:.3f}  ·  {share}", va="center", color=MUTED)
    ax.set_yticks(range(len(rows)), [r[0] for r in reversed(rows)], color=INK)
    ax.set_xlabel("recall gap, no-loop minus agent (Haiku 5.5, T=0)", color=MUTED)
    ax.set_xlim(0, ax.get_xlim()[1] * 1.45)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False)
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)


def fig_anytime(curves_path: Path, out: Path):
    """Mean recall vs budget spent per arm (an early-stopped episode keeps its final recall)."""
    import json
    curves = json.loads(curves_path.read_text())
    panels = [(t, curves[k]) for t, k in (("Transfer (24 reviews)", "Haiku closed transfer (T=0.7x3)"),
                                          ("Eval (8 reviews)", "Haiku closed eval (T=0.7x3)"),
                                          ("Training split (40 reviews)", "Haiku closed train40 (T=0.7x3)"))
              if k in curves]
    fig, axes = plt.subplots(1, len(panels), figsize=(5.5, 1.95), facecolor=SURFACE, squeeze=False)
    for ax, (title, arms) in zip(axes[0], panels):
        style(ax)
        for arm in ("no-loop", "prompt-only", "no-stop", "agent"):
            if arm in arms:
                label, color, _ = ARM_STYLE[arm]
                ax.plot(range(len(arms[arm])), arms[arm], color=color, lw=1.6, label=label)
        ax.set_title(title, color=INK, fontsize=7.5, loc="left")
        ax.yaxis.set_major_formatter(SHORT)
        ax.set_xlabel("paid calls spent", color=MUTED)
        ax.set_xlim(0, 40)
    axes[0][0].set_ylabel("mean recall", color=MUTED)
    h, l = axes[0][0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.03),
               columnspacing=1.0, handletextpad=0.4, handlelength=1.4)
    fig.tight_layout(rect=(0, 0, 1, 0.91), w_pad=0.8)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "analysis/webfp"
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "docs/figures"
    abl, rep = sections(src / "stopping_ablation.md"), sections(src / "ablation_repeats.md")
    fig_tradeoff(abl, rep, dst / "figS1_stopping_tradeoff.png")
    fig_decomposition(abl, dst / "figS2_gap_decomposition.png")
    curves = REPO / "analysis/scale/anytime.json"
    if curves.exists():
        fig_anytime(curves, dst / "figA1_anytime.png")
    print("wrote", dst / "figS1_stopping_tradeoff.png", dst / "figS2_gap_decomposition.png")


if __name__ == "__main__":
    main()
