"""
Plotly Dash app: Line graph with markers from a DataFrame.

Data source: retail_db/orders — daily order revenue aggregated from order_items.
Layout and callbacks are defined in separate sections for clarity.

Run:
    pip install dash plotly pandas
    python dash_linegraph_app.py
Then open http://127.0.0.1:8050 in a browser.
"""

import pandas as pd
import plotly.graph_objects as go
import dash
from dash import dcc, html
from dash.dependencies import Input, Output

# ---------------------------------------------------------------------------
# 1. Data preparation
# ---------------------------------------------------------------------------

def load_data() -> pd.DataFrame:
    """
    Load and merge retail_db orders + order_items, then aggregate by date.
    Returns a DataFrame with columns:
        order_date, COMPLETE, CLOSED, PENDING, PENDING_PAYMENT, PROCESSING, ON_HOLD, CANCELED, SUSPECTED_FRAUD
    (i.e. daily order counts per status).
    """
    orders = pd.read_csv(
        "retail_db/orders/part-00000",
        header=None,
        names=["order_id", "order_date", "customer_id", "order_status"],
    )
    orders["order_date"] = pd.to_datetime(orders["order_date"]).dt.date

    order_items = pd.read_csv(
        "retail_db/order_items/part-00000",
        header=None,
        names=[
            "order_item_id",
            "order_item_order_id",
            "order_item_product_id",
            "order_item_quantity",
            "order_item_subtotal",
            "order_item_product_price",
        ],
    )

    # Merge to get revenue per order
    merged = orders.merge(
        order_items.groupby("order_item_order_id")["order_item_subtotal"].sum().reset_index(),
        left_on="order_id",
        right_on="order_item_order_id",
        how="left",
    )
    merged["order_item_subtotal"] = merged["order_item_subtotal"].fillna(0)

    # Aggregate daily revenue and order count
    daily = (
        merged.groupby("order_date")
        .agg(
            daily_revenue=("order_item_subtotal", "sum"),
            order_count=("order_id", "count"),
        )
        .reset_index()
        .sort_values("order_date")
    )
    daily["order_date"] = pd.to_datetime(daily["order_date"])
    return daily


DF = load_data()

# Metric options exposed in the dropdown
METRICS = {
    "Daily Revenue ($)": "daily_revenue",
    "Order Count": "order_count",
}

# ---------------------------------------------------------------------------
# 2. Layout (defined separately)
# ---------------------------------------------------------------------------

def build_layout() -> html.Div:
    """Return the full app layout as a Dash component tree."""
    return html.Div(
        style={"fontFamily": "Arial, sans-serif", "maxWidth": "1100px", "margin": "0 auto", "padding": "20px"},
        children=[
            html.H2("Retail Orders — Line Graph with Markers", style={"textAlign": "center"}),

            # Controls row
            html.Div(
                style={"display": "flex", "gap": "30px", "alignItems": "center", "marginBottom": "20px"},
                children=[
                    html.Div([
                        html.Label("Metric", style={"fontWeight": "bold"}),
                        dcc.Dropdown(
                            id="metric-dropdown",
                            options=[{"label": k, "value": v} for k, v in METRICS.items()],
                            value="daily_revenue",
                            clearable=False,
                            style={"minWidth": "200px"},
                        ),
                    ]),

                    html.Div([
                        html.Label("Date range", style={"fontWeight": "bold"}),
                        dcc.DatePickerRange(
                            id="date-range",
                            min_date_allowed=DF["order_date"].min(),
                            max_date_allowed=DF["order_date"].max(),
                            start_date=DF["order_date"].min(),
                            end_date=DF["order_date"].max(),
                            display_format="YYYY-MM-DD",
                        ),
                    ]),

                    html.Div([
                        html.Label("Aggregation", style={"fontWeight": "bold"}),
                        dcc.RadioItems(
                            id="agg-radio",
                            options=[
                                {"label": "Daily", "value": "D"},
                                {"label": "Weekly", "value": "W"},
                                {"label": "Monthly", "value": "ME"},
                            ],
                            value="D",
                            inline=True,
                            style={"marginTop": "4px"},
                        ),
                    ]),
                ],
            ),

            # Graph
            dcc.Graph(id="line-graph", style={"height": "520px"}),

            # Summary stats
            html.Div(id="summary-stats", style={"marginTop": "10px", "color": "#555"}),
        ],
    )


# ---------------------------------------------------------------------------
# 3. App initialisation
# ---------------------------------------------------------------------------

app = dash.Dash(__name__, title="Retail Line Graph")
app.layout = build_layout()

# ---------------------------------------------------------------------------
# 4. Callbacks (defined separately)
# ---------------------------------------------------------------------------

@app.callback(
    Output("line-graph", "figure"),
    Output("summary-stats", "children"),
    Input("metric-dropdown", "value"),
    Input("date-range", "start_date"),
    Input("date-range", "end_date"),
    Input("agg-radio", "value"),
)
def update_graph(metric: str, start_date: str, end_date: str, agg_freq: str):
    """
    Rebuild the line-graph figure whenever any control changes.

    Parameters
    ----------
    metric      : column name to plot (daily_revenue or order_count)
    start_date  : ISO date string for the left bound of the filter
    end_date    : ISO date string for the right bound of the filter
    agg_freq    : pandas resample frequency ('D', 'W', 'ME')

    Returns
    -------
    figure      : Plotly Figure dict
    summary     : summary string for the stats div
    """
    # --- Filter by date range ---
    dff = DF.copy()
    if start_date:
        dff = dff[dff["order_date"] >= pd.to_datetime(start_date)]
    if end_date:
        dff = dff[dff["order_date"] <= pd.to_datetime(end_date)]

    # --- Resample / aggregate ---
    dff = dff.set_index("order_date")
    if agg_freq == "D":
        resampled = dff[[metric]].resample("D").sum().reset_index()
    else:
        resampled = dff[[metric]].resample(agg_freq).sum().reset_index()

    # --- Build trace ---
    metric_label = next(k for k, v in METRICS.items() if v == metric)

    trace = go.Scatter(
        x=resampled["order_date"],
        y=resampled[metric],
        mode="lines+markers",          # line graph WITH markers
        name=metric_label,
        line=dict(color="#1f77b4", width=2),
        marker=dict(
            size=6,
            color="#1f77b4",
            symbol="circle",
            line=dict(width=1, color="white"),
        ),
        hovertemplate="<b>%{x|%Y-%m-%d}</b><br>" + metric_label + ": %{y:,.2f}<extra></extra>",
    )

    # --- Layout ---
    layout = go.Layout(
        title=dict(
            text=f"{metric_label} over Time",
            x=0.5,
            xanchor="center",
        ),
        xaxis=dict(
            title="Date",
            showgrid=True,
            gridcolor="#e8e8e8",
            tickformat="%b %Y",
        ),
        yaxis=dict(
            title=metric_label,
            showgrid=True,
            gridcolor="#e8e8e8",
            tickformat=",.0f",
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hovermode="x unified",
        margin=dict(l=60, r=30, t=60, b=60),
    )

    figure = go.Figure(data=[trace], layout=layout)

    # --- Summary stats ---
    total = resampled[metric].sum()
    avg = resampled[metric].mean()
    peak_row = resampled.loc[resampled[metric].idxmax()]
    summary = (
        f"Total: {total:,.0f}  |  "
        f"Avg per period: {avg:,.0f}  |  "
        f"Peak: {peak_row[metric]:,.0f} on {peak_row['order_date'].date()}"
    )

    return figure, summary


# ---------------------------------------------------------------------------
# 5. Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)
