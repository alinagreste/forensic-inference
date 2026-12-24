"""Build the Katyń inference network from the case CSV datasets."""

from pathlib import Path
import textwrap

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import networkx as nx
import pandas as pd


REPO_ROOT = Path(__file__).resolve().parents[3]
CASE_DIR = REPO_ROOT / "cases" / "katyn"
FIGURE_DIR = CASE_DIR / "figures"

SOURCE_CSV = CASE_DIR / "source-catalog.csv"
EVIDENCE_CSV = CASE_DIR / "evidence-matrix.csv"
CLAIMS_CSV = CASE_DIR / "claims.csv"
GRAPH_CSV = CASE_DIR / "inference-graph.csv"

# Visualization metadata only: these explicit IDs classify analytical context.
# SRC-002 is 1943 context because the later Nuremberg record preserves 1943 material.
# These mappings are not research evidence, and color does not encode credibility.
NODE_CONTEXT = {
    "SRC-001": "1943",
    "SRC-002": "1943",
    "SRC-003": "1944",
    "SRC-004": "later",
    "SRC-005": "later",
    "SRC-006": "later",
    "SRC-008": "later",
    "KAT-001": "1943",
    "KAT-002": "1943",
    "KAT-004": "1944",
    "KAT-005": "1943",
    "KAT-006": "1943",
    "KAT-007": "1944",
    "KAT-008": "1944",
    "CLM-001": "shared",
    "CLM-002": "1943",
    "CLM-003": "1944",
    "CLM-004": "1943",
    "CLM-005": "1944",
}

CONTEXT_COLORS = {
    "1943": "#4C78A8",
    "1944": "#D97732",
    "shared": "#8172B3",
    "later": "#27856B",
}

SHORT_LABELS = {
    "SRC-001": "1943 International\nMedical Commission",
    "SRC-002": "1943 findings preserved\nin Nuremberg record",
    "SRC-003": "1944 Soviet Special\nCommission",
    "SRC-004": "Nuremberg challenges\nto interpretation",
    "SRC-005": "U.S. congressional\nreassessment",
    "SRC-006": "Later medicolegal\nreassessment",
    "SRC-008": "Post-Soviet archival\ndocumentary history",
    "KAT-001": "Repeated gunshot\ntrauma",
    "KAT-002": "Dated documents\nwith remains",
    "KAT-004": "Preservation and\ndecomposition",
    "KAT-005": "Grave and burial\ncontext",
    "KAT-006": "Forestry chronology\nevidence",
    "KAT-007": "Reported post-1940\ndated documents",
    "KAT-008": "Close-range gunshot\ncharacteristics",
    "CLM-001": "Shared execution-style\nmechanism",
    "CLM-002": "Spring 1940\nchronology",
    "CLM-003": "Autumn 1941\nchronology",
    "CLM-004": "Soviet\nresponsibility",
    "CLM-005": "German\nresponsibility",
}

NODE_POSITIONS = {
    "SRC-001": (0.0, 4.05),
    "SRC-002": (0.0, 2.0),
    "SRC-003": (0.0, -2.7),
    "SRC-004": (8.35, 1.15),
    "SRC-005": (8.35, 2.95),
    "SRC-006": (8.35, -0.2),
    "SRC-008": (8.35, -1.75),
    "KAT-001": (2.05, 4.3),
    "KAT-002": (2.05, 2.85),
    "KAT-004": (2.05, -4.15),
    "KAT-005": (2.05, 1.4),
    "KAT-006": (2.05, 0.0),
    "KAT-007": (2.05, -2.7),
    "KAT-008": (2.05, -1.25),
    "CLM-001": (4.45, 0.0),
    "CLM-002": (4.15, 2.55),
    "CLM-003": (4.15, -2.45),
    "CLM-004": (6.2, 2.55),
    "CLM-005": (6.2, -2.45),
}

NODE_SHAPES = {"SRC": "o", "KAT": "s", "CLM": "D"}
NODE_SIZES = {"SRC": 600, "KAT": 600, "CLM": 800}

RELATIONSHIP_STYLE = {
    "documents": ("#586B7A", "-"),
    "preserves": ("#586B7A", "-"),
    "supports": ("#4C78A8", "-"),
    "contradicts": ("#B64C4C", "--"),
    "contests_interpretation": ("#B64C4C", "--"),
    "reassesses_and_supports": ("#27856B", "-."),
    "archivally_corroborates": ("#27856B", "-."),
}

CONTEXTUAL_ATTRIBUTION_EDGES = {
    ("CLM-002", "CLM-004"),
    ("CLM-003", "CLM-005"),
}


def wrapped_label(label: str) -> str:
    return "\n".join(
        textwrap.fill(line, width=22, break_long_words=False)
        for line in label.splitlines()
    )


def validate_graph_nodes(graph: nx.DiGraph, sources: pd.DataFrame,
                         evidence: pd.DataFrame, claims: pd.DataFrame) -> None:
    known_ids = (
        set(sources["source_id"])
        | set(evidence["evidence_id"])
        | set(claims["claim_id"])
    )
    missing_records = sorted(set(graph.nodes) - known_ids)
    if missing_records:
        raise ValueError(f"Inference graph references missing records: {missing_records}")

    unmapped = sorted(set(graph.nodes) - set(NODE_CONTEXT))
    if unmapped:
        raise ValueError(f"Add explicit visualization context metadata for: {unmapped}")

    unlabeled = sorted(set(graph.nodes) - set(SHORT_LABELS))
    if unlabeled:
        raise ValueError(f"Add short display labels for: {unlabeled}")

    unpositioned = sorted(set(graph.nodes) - set(NODE_POSITIONS))
    if unpositioned:
        raise ValueError(f"Add layout positions for: {unpositioned}")


def draw_graph_edge(ax, graph: nx.DiGraph, source: str, target: str) -> None:
    relationship = graph.edges[source, target]["relationship"]
    color, linestyle = RELATIONSHIP_STYLE.get(relationship, ("#777777", "-"))
    is_contextual_attribution = (source, target) in CONTEXTUAL_ATTRIBUTION_EDGES
    if is_contextual_attribution:
        linestyle = (0, (5, 3))

    nx.draw_networkx_edges(
        graph,
        NODE_POSITIONS,
        edgelist=[(source, target)],
        width=1.8 if is_contextual_attribution else 1.45,
        edge_color=color,
        style=linestyle,
        arrows=True,
        arrowsize=15,
        arrowstyle="-|>",
        connectionstyle="arc3,rad=0.04",
        min_source_margin=20,
        min_target_margin=22,
        ax=ax,
    )


def main() -> None:
    sources = pd.read_csv(SOURCE_CSV)
    evidence = pd.read_csv(EVIDENCE_CSV)
    claims = pd.read_csv(CLAIMS_CSV)
    edges = pd.read_csv(GRAPH_CSV)

    graph = nx.DiGraph()
    for _, edge in edges.iterrows():
        graph.add_edge(
            edge["source_node"],
            edge["target_node"],
            relationship=edge["relationship"],
        )
    validate_graph_nodes(graph, sources, evidence, claims)

    plt.close("all")
    fig, ax = plt.subplots(figsize=(19, 12), dpi=150)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_axis_off()
    ax.set_xlim(-1.0, 10.1)
    ax.set_ylim(-5.1, 5.55)

    ax.axhspan(0.55, 5.0, color=CONTEXT_COLORS["1943"], alpha=0.065, zorder=0)
    ax.axhspan(-5.0, -0.55, color=CONTEXT_COLORS["1944"], alpha=0.065, zorder=0)
    ax.axhspan(-0.45, 0.55, color=CONTEXT_COLORS["shared"], alpha=0.045, zorder=0)

    for source, target in graph.edges:
        draw_graph_edge(ax, graph, source, target)

    for node in graph.nodes:
        prefix = node.split("-", maxsplit=1)[0]
        context = NODE_CONTEXT[node]
        x, y = NODE_POSITIONS[node]
        ax.scatter(
            [x],
            [y],
            s=NODE_SIZES[prefix],
            marker=NODE_SHAPES[prefix],
            c=[CONTEXT_COLORS[context]],
            edgecolors="white",
            linewidths=1.8,
            zorder=3,
        )
        ax.text(
            x,
            y - 0.38,
            node,
            ha="center",
            va="top",
            fontsize=7.2,
            fontweight="bold",
            color="#4A4A4A",
            zorder=4,
        )
        ax.text(
            x,
            y - 0.53,
            wrapped_label(SHORT_LABELS[node]),
            ha="center",
            va="top",
            fontsize=8.1,
            linespacing=1.05,
            color="#20252A",
            zorder=4,
        )

    for x, heading in (
        (0.0, "SOURCES"),
        (2.05, "EVIDENCE"),
        (4.25, "INTERMEDIATE CLAIMS"),
        (6.2, "ATTRIBUTION"),
        (8.35, "POSTWAR REVIEW & LATER REASSESSMENT"),
    ):
        ax.text(
            x,
            5.2,
            heading,
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#525A60",
        )

    ax.text(
        -0.85,
        4.85,
        "1943 chain",
        ha="left",
        va="top",
        fontsize=9,
        fontweight="bold",
        color=CONTEXT_COLORS["1943"],
    )
    ax.text(
        -0.85,
        -4.8,
        "1944 Soviet chain",
        ha="left",
        va="top",
        fontsize=9,
        fontweight="bold",
        color=CONTEXT_COLORS["1944"],
    )
    ax.text(
        4.45,
        0.68,
        "EVIDENCE FROM BOTH INVESTIGATIONS",
        ha="center",
        va="bottom",
        fontsize=8.1,
        fontweight="bold",
        color=CONTEXT_COLORS["shared"],
    )

    # These are attribution links in the dataset, but they require historical
    # premises beyond the forensic chronology represented by the preceding edge.
    ax.text(
        5.18,
        2.85,
        "historical-context attribution",
        ha="center",
        va="bottom",
        fontsize=7.1,
        color="#555555",
    )
    ax.text(
        5.18,
        -2.75,
        "historical-context attribution",
        ha="center",
        va="top",
        fontsize=7.1,
        color="#555555",
    )

    fig.suptitle(
        "Competing Forensic Inference Chains at Katyń",
        y=0.975,
        fontsize=19,
        fontweight="bold",
    )
    fig.text(
        0.5,
        0.938,
        "Documented relationships among sources, evidence, and claims; "
        "structure does not represent quantitative evidentiary strength.",
        ha="center",
        fontsize=10,
        color="#40464B",
    )

    node_legend = [
        Line2D([0], [0], marker=NODE_SHAPES["SRC"], color="none",
               markerfacecolor="#A7ADB2", markeredgecolor="white",
               markersize=8, label="Source"),
        Line2D([0], [0], marker=NODE_SHAPES["KAT"], color="none",
               markerfacecolor="#A7ADB2", markeredgecolor="white",
               markersize=8, label="Evidence record"),
        Line2D([0], [0], marker=NODE_SHAPES["CLM"], color="none",
               markerfacecolor="#A7ADB2", markeredgecolor="white",
               markersize=8, label="Claim"),
    ]
    context_legend = [
        Patch(facecolor=CONTEXT_COLORS["1943"], label="1943 investigation"),
        Patch(facecolor=CONTEXT_COLORS["1944"], label="1944 Soviet investigation"),
        Patch(facecolor=CONTEXT_COLORS["shared"], label="Shared conclusion"),
        Patch(facecolor=CONTEXT_COLORS["later"], label="Later review"),
    ]
    relationship_legend = [
        Line2D([0], [0], color="#586B7A", lw=1.8, label="Documents / records"),
        Line2D([0], [0], color="#4C78A8", lw=1.8,
               label="Supports (contextual attribution links are dashed)"),
        Line2D([0], [0], color="#B64C4C", lw=1.8, linestyle="--",
               label="Contradicts / contests"),
        Line2D([0], [0], color="#27856B", lw=1.8, linestyle="-.",
               label="Later reassessment / corroboration"),
    ]
    fig.legend(
        handles=node_legend,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.165),
        frameon=False,
        ncol=3,
        title="Node class",
        fontsize=8,
    )
    fig.legend(
        handles=context_legend,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.115),
        frameon=False,
        ncol=4,
        title="Analytical context (color is not credibility)",
        fontsize=8,
    )
    fig.legend(
        handles=relationship_legend,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.052),
        frameon=False,
        ncol=3,
        title="Simplified relationship styling; exact labels remain in inference-graph.csv",
        fontsize=8,
    )

    fig.text(
        0.5,
        0.012,
        "Chronology alone does not establish perpetrator identity: attribution also depends on "
        "custody, territorial control, and the documented history of the prisoners. "
        "Only evidence records with explicit relationships in inference-graph.csv are shown; "
        "this is not a complete inventory of evidence-matrix.csv.",
        ha="center",
        va="bottom",
        fontsize=7.6,
        color="#40464B",
        wrap=True,
    )

    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.28)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    png_path = FIGURE_DIR / "katyn-inference-network.png"
    svg_path = FIGURE_DIR / "katyn-inference-network.svg"
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(svg_path, bbox_inches="tight")
    svg_lines = svg_path.read_text(encoding="utf-8").splitlines()
    svg_path.write_text(
        "\n".join(line.rstrip() for line in svg_lines) + "\n",
        encoding="utf-8",
    )
    plt.close(fig)

    print(f"Wrote {png_path}")
    print(f"Wrote {svg_path}")


if __name__ == "__main__":
    main()
