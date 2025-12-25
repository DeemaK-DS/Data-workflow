import plotly.express as px
from pathlib import Path

def bar_sorted(df, x, y, title):
    fig = px.bar(
        df.sort_values(y, ascending=False),
        x=x,
        y=y,
        title=title,
    )
    fig.update_layout(xaxis_title=x, yaxis_title=y)
    return fig

def time_line(df, x, y, title):
    fig = px.line(df, x=x, y=y, title=title)
    fig.update_layout(xaxis_title=x, yaxis_title=y)
    return fig

def histogram_chart(df, x, nbins, title):
    fig = px.histogram(df, x=x, nbins=nbins, title=title)
    fig.update_layout(xaxis_title=x, yaxis_title="count")
    return fig

def save_fig(fig, path: Path, *, scale: int = 2) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(str(path), scale=scale)

