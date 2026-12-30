"""MarketPulse dashboard: the instruments and their benchmark in base 100.

Nothing is calculated here: everything comes from main.build_market_snapshot().
"""

import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from marketpulse import main

PERIODS = ["1mo", "3mo", "6mo", "1y"]
CARD_STYLE = {
    "border": "1px solid #ccc",
    "borderRadius": "6px",
    "padding": "10px 16px",
    "minWidth": "180px",
}


def format_value(value, suffix=""):
    """Show N/A when an indicator is missing (for example a series that is too short)."""
    if value is None:
        return "N/A"
    return f"{value:+.2f}{suffix}" if suffix == "%" else f"{value:.2f}{suffix}"


def build_figure(snapshot):
    """Line chart of the three series in base 100."""
    figure = go.Figure()
    for asset in snapshot["assets"]:
        figure.add_trace(
            go.Scatter(
                x=[point["date"] for point in asset["base_100"]],
                y=[point["value"] for point in asset["base_100"]],
                mode="lines",
                name=f"{asset['ticker']} - {asset['name']}",
            )
        )
    figure.update_layout(
        title=f"Base 100 ({snapshot['first_date']} to {snapshot['last_date']})",
        xaxis_title="Date",
        yaxis_title="Base 100",
    )
    return figure


def build_cards(snapshot):
    """One card per asset: performance, volatility and Sharpe ratio."""
    cards = []
    for asset in snapshot["assets"]:
        volatility = asset.get("volatility")
        sharpe = asset.get("sharpe")
        cards.append(
            html.Div(
                [
                    html.H4(f"{asset['ticker']} ({asset['role']})"),
                    html.P(f"Performance : {format_value(asset['performance'], '%')}"),
                    html.P(f"vs benchmark : {asset['relative_performance']:+.2f} pp"),
                    html.P(f"Volatility : {format_value(volatility, ' %')}"),
                    html.P(f"Sharpe : {format_value(sharpe)}"),
                ],
                style=CARD_STYLE,
            )
        )
    return cards


def build_source_message(snapshot):
    """Warn the user when the prices come from the saved copy and not from Yahoo."""
    if snapshot["from_cache"]:
        return html.P(
            "Warning: Yahoo Finance is unavailable, these prices come from the saved copy.",
            style={"color": "#b00020", "fontWeight": "bold"},
        )
    return html.P(f"Source : {snapshot['provider']}")


def update_chart(period):
    """Callback of the period selector: reload the snapshot for that period."""
    try:
        snapshot = main.build_market_snapshot(period)
    except Exception as error:
        return go.Figure(), f"No data for {period}: {error}"
    return build_figure(snapshot), ""


def create_app():
    """Build the Dash app. The cards always use one year of data."""
    app = Dash(__name__)
    try:
        snapshot = main.build_market_snapshot("1y")
    except Exception as error:
        app.layout = html.Div(
            [html.H1("MarketPulse"), html.P(f"Data unavailable: {error}", style={"color": "red"})]
        )
        return app

    app.layout = html.Div(
        [
            html.H1("MarketPulse"),
            build_source_message(snapshot),
            html.P(
                f"Indicators over one year: {snapshot['first_date']} to {snapshot['last_date']}"
            ),
            html.Div(build_cards(snapshot), style={"display": "flex", "gap": "12px"}),
            html.Label("Chart period", style={"display": "block", "marginTop": "20px"}),
            dcc.Dropdown(id="period", options=PERIODS, value="1y", clearable=False),
            html.P(id="chart-message", style={"color": "red"}),
            dcc.Graph(id="chart"),
        ],
        style={"fontFamily": "sans-serif", "margin": "20px"},
    )
    app.callback(
        Output("chart", "figure"), Output("chart-message", "children"), Input("period", "value")
    )(update_chart)
    return app


if __name__ == "__main__":
    create_app().run(debug=False)
