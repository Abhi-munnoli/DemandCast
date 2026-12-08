import plotly.graph_objects as go


COLORS = {
    "background": "#071521",
    "sidebar": "#101A2B",
    "active": "#173D5C",
    "card": "#17283A",
    "card_secondary": "#1D3445",
    "cyan": "#19B5E8",
    "teal": "#27D6BD",
    "blue": "#268BEA",
    "text": "#F3F7FC",
    "muted": "#A5B5C7",
    "border": "rgba(130,190,220,0.18)",
}


def apply_plot_theme(fig: go.Figure, height: int = 330) -> go.Figure:
    fig.update_layout(
        height=height,
        autosize=True,
        margin=dict(l=16, r=16, t=40, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=COLORS["muted"]),
        colorway=[COLORS["cyan"], COLORS["teal"], COLORS["blue"], "#9B8AFB", "#F5B85B"],
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=COLORS["muted"]),
        ),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor=COLORS["card_secondary"],
            bordercolor=COLORS["border"],
            font=dict(color=COLORS["text"], family="Inter, Segoe UI, sans-serif"),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=COLORS["border"],
        tickfont=dict(color=COLORS["muted"]),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(130,190,220,0.10)",
        zeroline=False,
        linecolor=COLORS["border"],
        tickfont=dict(color=COLORS["muted"]),
    )
    return fig
