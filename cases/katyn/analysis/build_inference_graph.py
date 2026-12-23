"""Build the Katyń source-evidence-claim inference network from the CSV datasets."""

from pathlib import Path
import textwrap

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import networkx as nx
import pandas as pd


# Resolve paths from the repository root so the script works from any working directory.
REPO_ROOT = Path(__file__).resolve().parents[3]
CASE_DIR = REPO_ROOT / "cases" / "katyn"
FIGURE_DIR = CASE_DIR / "figures"

SOURCE_CSV = CASE_DIR / "source-catalog.csv"
EVIDENCE_CSV = CASE_DIR / "evidence-matrix.csv"
CLAIMS_CSV = CASE_DIR / "claims.csv"
GRAPH_CSV = CASE_DIR / "inference-graph.csv"

MEMBERSHIP_COLORS = {
    "1943_investigation": "#4C78A8",
    "1944_soviet_investigation": "#D55E00",
    "competing_investigations": "#8172B3",
    "both_investigations": "#8172B3",
    "shared": "#8172B3",
    "postwar_review": "#E69F00",
    "later_forensic_review": "#009E73",
    "later_historical_review": "#009E73",
    "later_reassessment": "#009E73",
}

RELATIONSHIP_STYLE = {
    "documents": ("#4C78A8", "-"),
    "preserves": ("#4C78A8", "-"),
    "supports": ("#4C78A8", "-"),
    "contradicts": ("#C44E52", "--"),
    "contests_interpretation": ("#E69F00", ":"),
    "reassesses_and_supports": ("#009E73", "-."),
    "archivally_corroborates": ("#009E73", "-."),
}


def wrap_label(text: str, node_id: str, width: int = 28) -> str:
    """Create a readable two-line label with the stable node ID."""
    clean = " ".join(str(text).split())
    lines = textwrap.wrap(clean, width=width, break_long_words=False)
    if not lines:
        lines = [node_id]
    if len(lines) > 3:
        lines = lines[:3]
        lines[-1] = lines[-1].rstrip(" .") + "..."
    return f"{node_id}\n" + "\n".join(lines)


def membership_for_node(node_id: str, sources: pd.DataFrame,
                        evidence: pd.DataFrame, claims: pd.DataFrame,
                        edges: pd.DataFrame) -> str:
    """Infer a restrained analytical membership class from the existing datasets."""
    if node_id.startswith("SRC"):
        row = sources.loc[sources["source_id"] == node_id]
        if row.empty:
            return "shared"
        position = str(row.iloc[0]["investigation_position"]).lower()
        if "1943" in position or "commission" in position and "1943" in str(row.iloc[0]["date"]):
            return "1943_investigation"
        if "1944" in position or "soviet" in position:
            return "1944_soviet_investigation"
        if any(word in position for word in ("reassessment", "retrospective", "later", "archival")):
            return "later_reassessment"
        if "contested" in position:
            return "postwar_review"
        return "shared"

    if node_id.startswith("KAT"):
        row = evidence.loc[evidence["evidence_id"] == node_id]
        if row.empty:
            return "shared"
        institution = str(row.iloc[0]["investigator_or_institution"]).lower()
        if "international medical commission" in institution or "1943" in institution:
            return "1943_investigation"
        if "soviet" in institution or "1944" in institution:
            return "1944_soviet_investigation"
        incident_edges = edges.loc[
            (edges["source_node"] == node_id) | (edges["target_node"] == node_id),
            "investigation",
        ]
        if incident_edges.eq("1943_investigation").any() and incident_edges.eq("1944_soviet_investigation").any():
            return "competing_investigations"
        return "shared"

    if node_id.startswith("CLM"):
        row = claims.loc[claims["claim_id"] == node_id]
        if row.empty:
            return "shared"
        membership = str(row.iloc[0]["associated_investigation"])
        if membership in MEMBERSHIP_COLORS:
            return membership

    incident_edges = edges.loc[
        (edges["source_node"] == node_id) | (edges["target_node"] == node_id),
        "investigation",
    ]
    memberships = set(incident_edges.dropna())
    if memberships <= {"1943_investigation"}:
        return "1943_investigation"
    if memberships <= {"1944_soviet_investigation"}:
        return "1944_soviet_investigation"
    if "competing_investigations" in memberships:
        return "competing_investigations"
    if memberships & {"postwar_review", "later_forensic_review", "later_historical_review"}:
        return "later_reassessment"
    return "shared"


def build_layout(graph: nx.DiGraph) -> dict:
    """Place sources, evidence, and claims in horizontal analytical layers."""
    groups = {
        "source": [node for node in graph if node.startswith("SRC")],
        "evidence": [node for node in graph if node.startswith("KAT")],
        "claim": [node for node in graph if node.startswith("CLM")],
    }

    x_positions = {"source": 0.0, "evidence": 1.0, "claim": 2.0}
    y_preferences = {
        # 1943 chain is placed above, 1944 chain below, with shared/competing claims in the middle.
        "SRC-001": 2.5, "SRC-002": 2.0, "KAT-001": 1.8, "KAT-002": 2.8,
        "KAT-005": 2.3, "KAT-006": 1.8, "CLM-002": 2.6, "CLM-004": 2.0,
        "SRC-003": -2.0, "KAT-004": -2.8, "KAT-007": -2.2, "KAT-008": -1.5,
        "CLM-003": -2.4, "CLM-005": -1.8,
        "CLM-001": 0.0, "SRC-004": 0.8, "SRC-005": 1.0,
        "SRC-006": 0.5, "SRC-008": 0.2,
    }

    layout = {}
    for class_name, nodes in groups.items():
        ordered = sorted(
            nodes,
            key=lambda node: (y_preferences.get(node, 0.0), node),
            reverse=True,
        )
        for index, node in enumerate(ordered):
            y = y_preferences.get(node)
            if y is None:
                y = (len(ordered) - 1) / 2 - index
            layout[node] = (x_positions[class_name], y)
    return layout


def main() -> None:
    sources = pd.read_csv(SOURCE_CSV)
    evidence = pd.read_csv(EVIDENCE_CSV)
    claims = pd.read_csv(CLAIMS_CSV)
    edges = pd.read_csv(GRAPH_CSV)

    source_ids = set(sources["source_id"])
    evidence_ids = set(evidence["evidence_id"])
    claim_ids = set(claims["claim_id"])

    missing = []
    for _, edge in edges.iterrows():
        source = edge["source_node"]
        target = edge["target_node"]
        for node_id in (source, target):
            if node_id.startswith("SRC") and node_id not in source_ids:
                missing.append(node_id)
            elif node_id.startswith("KAT") and node_id not in evidence_ids:
                missing.append(node_id)
            elif node_id.startswith("CLM") and node_id not in claim_ids:
                missing.append(node_id)

    if missing:
        unique_missing = ", ".join(sorted(set(missing)))
        raise ValueError(
            f"Inference graph references missing node IDs: {unique_missing}. "
            "No records were invented."
        )

    graph = nx.DiGraph()
    source_labels = {
        row["source_id"]: row["short_title"]
        for _, row in sources.iterrows()
    }
    evidence_labels = {
        row["evidence_id"]: row["trace_description"]
        for _, row in evidence.iterrows()
    }
    claim_labels = {
        row["claim_id"]: row["claim"]
        for _, row in claims.iterrows()
    }

    labels = {**source_labels, **evidence_labels, **claim_labels}
    memberships = {}

    for _, edge in edges.iterrows():
        graph.add_edge(edge["source_node"], edge["target_node"], relationship=edge["relationship"])

    for node_id in graph.nodes:
        memberships[node_id] = membership_for_node(
            node_id, sources, evidence, claims, edges
        )

    layout = build_layout(graph)
    wrapped_labels = {
        node_id: wrap_label(labels[node_id], node_id)
        for node_id in graph.nodes
    }

    plt.close("all")
    fig, ax = plt.subplots(figsize=(16, 10), dpi=150)
    ax.set_axis_off()
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Draw edges with styles that encode the relationship field, not evidentiary strength.
    for source, target, data in graph.edges(data=True):
        relationship = data["relationship"]
        color, linestyle = RELATIONSHIP_STYLE.get(relationship, ("#777777", "-"))
        investigation = edges.loc[
            (edges["source_node"] == source) & (edges["target_node"] == target),
            "investigation",
        ]
        inv = investigation.iloc[0] if not investigation.empty else "shared"
        if relationship in {"contradicts", "contests_interpretation"}:
            edge_color = RELATIONSHIP_STYLE[relationship][0]
        elif inv in {"later_forensic_review", "later_historical_review", "postwar_review"}:
            edge_color = MEMBERSHIP_COLORS.get(inv, "#777777")
        else:
            edge_color = color

        nx.draw_networkx_edges(
            graph,
            layout,
            edgelist=[(source, target)],
            width=1.6,
            edge_color=edge_color,
            style=linestyle,
            arrows=True,
            arrowsize=13,
            arrowstyle="-|>",
            connectionstyle="arc3,rad=0.03",
            ax=ax,
        )

    # Draw node classes with distinct shapes.
    node_groups = {
        "source": [node for node in graph if node.startswith("SRC")],
        "evidence": [node for node in graph if node.startswith("KAT")],
        "claim": [node for node in graph if node.startswith("CLM")],
    }
    node_shapes = {"source": "o", "evidence": "s", "claim": "D"}
    node_sizes = {"source": 2200, "evidence": 2600, "claim": 3100}

    for class_name, nodes in node_groups.items():
        membership_nodes = {}
        for node in nodes:
            membership_nodes.setdefault(memberships[node], []).append(node)
        for membership, grouped_nodes in membership_nodes.items():
            nx.draw_networkx_nodes(
                graph,
                layout,
                nodelist=grouped_nodes,
                node_shape=node_shapes[class_name],
                node_size=node_sizes[class_name],
                node_color=MEMBERSHIP_COLORS.get(membership, "#8172B3"),
                edgecolors="#333333",
                linewidths=0.8,
                alpha=0.94,
                ax=ax,
            )

    nx.draw_networkx_labels(
        graph,
        layout,
        labels=wrapped_labels,
        font_size=7,
        font_weight="normal",
        font_color="white",
        bbox=dict(
            boxstyle="round,pad=0.18",
            facecolor="#4A4A4A",
            edgecolor="none",
            alpha=0.82,
        ),
        ax=ax,
    )

    ax.set_title(
        "Competing Forensic Inference Chains at Katyń",
        fontsize=20,
        fontweight="bold",
        pad=28,
    )
    ax.text(
        0.5,
        1.035,
        "Relationships among historical sources, evidence records, and claims — "
        "not a numerical measure of evidentiary strength",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=10,
    )

    shape_legend = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#777777",
               markeredgecolor="#333333", markersize=9, label="Source"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor="#777777",
               markeredgecolor="#333333", markersize=9, label="Evidence record"),
        Line2D([0], [0], marker="D", color="none", markerfacecolor="#777777",
               markeredgecolor="#333333", markersize=9, label="Claim"),
    ]
    membership_legend = [
        Patch(facecolor=MEMBERSHIP_COLORS["1943_investigation"], label="1943 investigation"),
        Patch(facecolor=MEMBERSHIP_COLORS["1944_soviet_investigation"], label="1944 Soviet investigation"),
        Patch(facecolor=MEMBERSHIP_COLORS["competing_investigations"], label="Shared / competing"),
        Patch(facecolor=MEMBERSHIP_COLORS["later_reassessment"], label="Later reassessment"),
    ]
    relationship_legend = [
        Line2D([0], [0], color=RELATIONSHIP_STYLE[name][0],
               linestyle=RELATIONSHIP_STYLE[name][1], lw=2, label=name)
        for name in RELATIONSHIP_STYLE
    ]

    legend1 = ax.legend(
        handles=shape_legend,
        loc="lower left",
        bbox_to_anchor=(0.0, -0.12),
        frameon=False,
        ncol=3,
        title="Node class",
    )
    ax.add_artist(legend1)
    membership_artist = ax.legend(
        handles=membership_legend,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.14),
        frameon=False,
        ncol=4,
        title="Analytical context",
    )
    ax.add_artist(membership_artist)
    ax.legend(
        handles=relationship_legend,
        loc="lower right",
        bbox_to_anchor=(1.0, -0.20),
        frameon=False,
        ncol=2,
        title="Documented relationship",
    )

    fig.subplots_adjust(left=0.03, right=0.97, top=0.88, bottom=0.28)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    png_path = FIGURE_DIR / "katyn-inference-network.png"
    svg_path = FIGURE_DIR / "katyn-inference-network.svg"
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(svg_path, bbox_inches="tight")
    plt.close(fig)

    print(f"Wrote {png_path}")
    print(f"Wrote {svg_path}")


if __name__ == "__main__":
    main()
