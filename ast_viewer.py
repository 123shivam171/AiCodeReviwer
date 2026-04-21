import ast
import streamlit as st
import plotly.graph_objects as go
import networkx as nx
from typing import Dict, Any
from analyzer import analyze_code


def ast_to_network(code: str) -> nx.DiGraph:
    """Build network graph from AST - treelib-free."""
    G = nx.DiGraph()
    try:
        root = ast.parse(code)

        def add_node(parent_id, node):
            node_id = str(id(node))
            node_type = type(node).__name__
            G.add_node(node_id, label=node_type[:20], type=node_type)
            if parent_id:
                G.add_edge(parent_id, node_id)

            for child in ast.iter_child_nodes(node):
                add_node(node_id, child)

        add_node(None, root)
        return G
    except SyntaxError:
        G.add_node("error", label="Parse Error", type="error")
        return G


def ast_sunburst_chart(G: nx.DiGraph) -> go.Figure:
    """Sunburst from networkx tree."""
    # Simple hierarchy for sunburst
    labels = list(nx.get_node_attributes(G, "label").values())
    parents = [""] * len(labels)  # Root level

    fig = go.Figure(
        go.Sunburst(
            labels=labels,
            parents=parents,
            branchvalues="total",
        )
    )

    fig.update_layout(
        title="🌳 CodeFlix AST Scene Breakdown (Interactive!)",
        height=500,
        margin=dict(t=60),
        font=dict(size=12),
    )
    return fig


def interactive_ast_viewer(code: str, results: Dict[str, Any]):
    """Robust CodeFlix AST explorer - no treelib issues."""
    st.header("🌳 Script Scene Breakdown")

    col1, col2 = st.columns([1, 3])

    with col1:
        st.subheader("Node Stats")
        G = ast_to_network(code)
        st.metric("Total Nodes", len(G.nodes))
        st.metric("Edges", len(G.edges))
        if results.get("ml_patterns"):
            st.success(f"🎓 ML Scenes: {results['ml_patterns']}")

    with col2:
        fig = ast_sunburst_chart(G)
        st.plotly_chart(fig, use_container_width=True)

    # Code snippet
    st.subheader("Sample Code Structure")
    if code:
        st.code(code, language="python")


if __name__ == "__main__":
    code = st.text_area(
        "Test AST", height=200, value='def hello():\n    print("Action!")'
    )
    if code:
        results = analyze_code(code)
        interactive_ast_viewer(code, results)
