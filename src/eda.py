"""
Module 1 - Exploratory Data Analysis (EDA)
============================================
Generates 10 enterprise-grade charts using Plotly to visualise demand,
lead-time, inventory, cost, and service-level patterns.

Charts (10 total, saved to results/charts/):
    01. Company-wise total order quantity          (bar)
    02. Product-wise total demand                  (horizontal bar)
    03. Daily demand trend + 7-day MA              (line + markers)
    04. Lead-time distribution + Mean/Median lines (histogram + marginal box)
    05. Opening vs Closing stock (with 45° ref)    (scatter)
    06. Safety stock vs Demand (with OLS trend)    (scatter)
    07. Stockout quantity by company               (bar)
    08. Service level by company                   (violin + box + points)
    09. Total cost breakdown (donut + bar)         (2-subplot figure)
    10. Demand vs Lead-time (r annotated + trend)  (scatter)

Uses a numpy-based OLS trendline helper to avoid the optional statsmodels
dependency. Saves PNG if kaleido works, otherwise falls back to HTML.
"""

import os
import pandas as pd
import numpy as np
from typing import Dict

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
# Styling constants (SaaS enterprise teal palette)
# ---------------------------------------------------------------------------
TEAL_PRIMARY   = '#0F766E'
TEAL_SECONDARY = '#14B8A6'
COLOR_PALETTE  = [TEAL_PRIMARY, TEAL_SECONDARY, '#33415C',
                  '#94A3B8', '#F59E0B', '#EF4444']


# ---------------------------------------------------------------------------
# Helper: manual OLS trendline (no statsmodels required)
# ---------------------------------------------------------------------------
def _add_ols_trendline(fig: go.Figure, x: pd.Series, y: pd.Series,
                       line_color: str = '#EF4444',
                       name: str = 'OLS Trendline') -> None:
    """Compute slope/intercept with np.polyfit and draw a dashed trendline."""
    xc = np.asarray(x, dtype=float)
    yc = np.asarray(y, dtype=float)
    mask = np.isfinite(xc) & np.isfinite(yc)
    xc, yc = xc[mask], yc[mask]
    if len(xc) < 2:
        return
    slope, intercept = np.polyfit(xc, yc, 1)
    x_line = np.linspace(float(xc.min()), float(xc.max()), 200)
    y_line = slope * x_line + intercept
    fig.add_trace(go.Scatter(
        x=x_line, y=y_line, mode='lines', name=name,
        line=dict(color=line_color, width=3, dash='dash'),
    ))


# ---------------------------------------------------------------------------
# Helpers: output dir + figure save
# ---------------------------------------------------------------------------
def ensure_output_dir(output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)


def save_plotly_figure(fig: go.Figure, filename: str, output_dir: str,
                       width: int = 1400, height: int = 800) -> str:
    """Save as PNG if possible, otherwise HTML fallback."""
    ensure_output_dir(output_dir)
    file_path = os.path.join(output_dir, filename)
    try:
        fig.write_image(file_path, width=width, height=height, scale=2)
    except Exception:
        html_path = file_path.replace('.png', '.html')
        try:
            fig.write_html(html_path)
            print(f"  Warning: Could not save PNG for {filename}. Saved HTML instead.")
        except Exception as e:
            print(f"  Warning: Could not save chart {filename}: {e}")
    return file_path


# ===========================================================================
# CHART 01 — Company-wise total order quantity
# ===========================================================================
def chart_company_order_quantity(df, output_dir):
    g = (df.groupby('Company_Name', as_index=False)['Order_Qty_PCS']
           .sum().sort_values('Order_Qty_PCS', ascending=False))
    fig = px.bar(g, x='Company_Name', y='Order_Qty_PCS', color='Company_Name',
                 color_discrete_sequence=COLOR_PALETTE,
                 title='Company-wise Total Order Quantity', text='Order_Qty_PCS')
    fig.update_layout(xaxis_title='Company Name', yaxis_title='Total Order Quantity (PCS)',
                      showlegend=False, title_x=0.5,
                      plot_bgcolor='#F4F7FB', paper_bgcolor='white')
    fig.update_traces(texttemplate='%{text:,}', textposition='outside')
    return save_plotly_figure(fig, '01_company_order_quantity.png', output_dir)


# ===========================================================================
# CHART 02 — Product-wise total demand
# ===========================================================================
def chart_product_demand(df, output_dir):
    g = (df.groupby('Product_Name', as_index=False)['Demand_PCS']
           .sum().sort_values('Demand_PCS', ascending=True))
    fig = px.bar(g, x='Demand_PCS', y='Product_Name', orientation='h',
                 color='Product_Name', color_discrete_sequence=COLOR_PALETTE,
                 title='Product-wise Total Demand', text='Demand_PCS')
    fig.update_layout(xaxis_title='Total Demand (PCS)', yaxis_title='Product Name',
                      showlegend=False, title_x=0.5, height=900,
                      plot_bgcolor='#F4F7FB', paper_bgcolor='white')
    fig.update_traces(texttemplate='%{text:,}', textposition='outside')
    return save_plotly_figure(fig, '02_product_demand.png', output_dir)


# ===========================================================================
# CHART 03 — Daily demand trend + 7-day MA
# ===========================================================================
def chart_daily_demand_trend(df, output_dir):
    daily = (df.groupby('Date', as_index=False)['Demand_PCS']
               .sum().sort_values('Date'))
    daily['7_Day_MA'] = daily['Demand_PCS'].rolling(7, min_periods=1).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=daily['Date'], y=daily['Demand_PCS'],
                             mode='lines+markers', name='Daily Demand',
                             marker=dict(color=TEAL_PRIMARY, size=4),
                             line=dict(color=TEAL_PRIMARY, width=1.5)))
    fig.add_trace(go.Scatter(x=daily['Date'], y=daily['7_Day_MA'],
                             mode='lines', name='7-Day Moving Average',
                             line=dict(color=TEAL_SECONDARY, width=3, dash='dash')))
    fig.update_layout(title='Daily Demand Trend with 7-Day Moving Average',
                      xaxis_title='Date', yaxis_title='Demand (PCS)', title_x=0.5,
                      plot_bgcolor='#F4F7FB', paper_bgcolor='white',
                      legend=dict(orientation='h', yanchor='bottom', y=1.02,
                                  xanchor='right', x=1))
    return save_plotly_figure(fig, '03_daily_demand_trend.png', output_dir)


# ===========================================================================
# CHART 04 — Lead-time distribution
# ===========================================================================
def chart_lead_time_distribution(df, output_dir):
    fig = px.histogram(df, x='Lead_Time_Days', nbins=20,
                       color_discrete_sequence=[TEAL_PRIMARY],
                       title='Lead-Time Distribution', marginal='box')
    mean_lt   = df['Lead_Time_Days'].mean()
    median_lt = df['Lead_Time_Days'].median()
    fig.add_vline(x=mean_lt,   line_dash='dash', line_color='#EF4444',
                  annotation_text=f'Mean: {mean_lt:.1f}d',
                  annotation_position='top right')
    fig.add_vline(x=median_lt, line_dash='dot',  line_color='#F59E0B',
                  annotation_text=f'Median: {median_lt:.1f}d',
                  annotation_position='top left')
    fig.update_layout(xaxis_title='Lead Time (Days)',
                      yaxis_title='Frequency (Number of Records)',
                      title_x=0.5,
                      plot_bgcolor='#F4F7FB', paper_bgcolor='white')
    return save_plotly_figure(fig, '04_lead_time_distribution.png', output_dir)


# ===========================================================================
# CHART 05 — Opening vs Closing inventory
# ===========================================================================
def chart_opening_vs_closing(df, output_dir):
    fig = px.scatter(df, x='Opening_Stock_PCS', y='Closing_Stock_PCS',
                     color='Product_Category', color_discrete_sequence=COLOR_PALETTE,
                     title='Opening Stock vs Closing Stock by Product Category',
                     opacity=0.6)
    m = max(df['Opening_Stock_PCS'].max(), df['Closing_Stock_PCS'].max())
    fig.add_trace(go.Scatter(x=[0, m], y=[0, m], mode='lines',
                             name='Opening = Closing',
                             line=dict(color='black', width=2, dash='dash')))
    fig.update_layout(xaxis_title='Opening Stock (PCS)',
                      yaxis_title='Closing Stock (PCS)', title_x=0.5,
                      plot_bgcolor='#F4F7FB', paper_bgcolor='white')
    return save_plotly_figure(fig, '05_opening_vs_closing_inventory.png', output_dir)


# ===========================================================================
# CHART 06 — Safety stock vs demand (with manual OLS trendline)
# ===========================================================================
def chart_safety_stock_vs_demand(df, output_dir):
    fig = px.scatter(df, x='Demand_PCS', y='Safety_Stock_PCS',
                     color='Company_Name', color_discrete_sequence=COLOR_PALETTE,
                     title='Safety Stock vs Demand by Company', opacity=0.65)
    _add_ols_trendline(fig, df['Demand_PCS'], df['Safety_Stock_PCS'],
                       line_color='#EF4444', name='OLS Trendline (Overall)')
    fig.update_layout(xaxis_title='Demand (PCS)', yaxis_title='Safety Stock (PCS)',
                      title_x=0.5, plot_bgcolor='#F4F7FB', paper_bgcolor='white',
                      legend=dict(orientation='h', yanchor='bottom', y=1.02,
                                  xanchor='right', x=1))
    return save_plotly_figure(fig, '06_safety_stock_vs_demand.png', output_dir)


# ===========================================================================
# CHART 07 — Stockout quantity by company
# ===========================================================================
def chart_stockout_by_company(df, output_dir):
    g = (df.groupby('Company_Name', as_index=False)['Stockout_Qty_PCS']
           .sum().sort_values('Stockout_Qty_PCS', ascending=False))
    fig = px.bar(g, x='Company_Name', y='Stockout_Qty_PCS', color='Company_Name',
                 color_discrete_sequence=COLOR_PALETTE,
                 title='Total Stockout Quantity by Company', text='Stockout_Qty_PCS')
    fig.update_layout(xaxis_title='Company Name',
                      yaxis_title='Total Stockout Quantity (PCS)',
                      showlegend=False, title_x=0.5,
                      plot_bgcolor='#F4F7FB', paper_bgcolor='white')
    fig.update_traces(texttemplate='%{text:,}', textposition='outside')
    return save_plotly_figure(fig, '07_stockout_by_company.png', output_dir)


# ===========================================================================
# CHART 08 — Service level by company (violin + box + all points)
# ===========================================================================
def chart_service_level_by_company(df, output_dir):
    fig = px.violin(df, x='Company_Name', y='Service_Level_Percent',
                    color='Company_Name', color_discrete_sequence=COLOR_PALETTE,
                    box=True, points='all',
                    title='Service Level Distribution by Company')
    fig.update_layout(xaxis_title='Company Name', yaxis_title='Service Level (%)',
                      showlegend=False, title_x=0.5,
                      plot_bgcolor='#F4F7FB', paper_bgcolor='white',
                      yaxis=dict(range=[-2, 105]))
    return save_plotly_figure(fig, '08_service_level_by_company.png', output_dir)


# ===========================================================================
# CHART 09 — Total cost breakdown (donut + bar)
# ===========================================================================
def chart_cost_breakdown(df, output_dir):
    costs = {'Holding Cost':  df['Holding_Cost'].sum(),
             'Ordering Cost': df['Ordering_Cost'].sum(),
             'Stockout Cost': df['Stockout_Cost'].sum()}
    cdf = pd.DataFrame(list(costs.items()), columns=['Cost_Type', 'Total'])
    fig = make_subplots(rows=1, cols=2,
                        specs=[[{'type': 'domain'}, {'type': 'xy'}]],
                        subplot_titles=('Cost Proportion', 'Cost Amounts'))
    fig.add_trace(go.Pie(labels=cdf['Cost_Type'], values=cdf['Total'],
                         marker=dict(colors=[TEAL_PRIMARY, TEAL_SECONDARY, '#EF4444']),
                         textinfo='label+percent', hole=0.4), row=1, col=1)
    fig.add_trace(go.Bar(x=cdf['Cost_Type'], y=cdf['Total'],
                         marker_color=[TEAL_PRIMARY, TEAL_SECONDARY, '#EF4444'],
                         text=cdf['Total'], texttemplate='%{text:,.0f}',
                         textposition='outside'), row=1, col=2)
    fig.update_layout(title_text='Total Inventory Cost Breakdown',
                      title_x=0.5, plot_bgcolor='#F4F7FB', paper_bgcolor='white',
                      showlegend=False)
    fig.update_yaxes(title_text='Total Cost (INR / Demo Currency)', row=1, col=2)
    return save_plotly_figure(fig, '09_total_cost_breakdown.png', output_dir)


# ===========================================================================
# CHART 10 — Demand vs Lead-Time relationship
# ===========================================================================
def chart_demand_vs_leadtime(df, output_dir):
    r = df['Demand_PCS'].corr(df['Lead_Time_Days'])
    fig = px.scatter(df, x='Lead_Time_Days', y='Demand_PCS', color='Priority',
                     color_discrete_map={'High': '#EF4444', 'Medium': '#F59E0B',
                                         'Low': TEAL_PRIMARY},
                     title=f'Demand vs Lead-Time Relationship (r = {r:.3f})',
                     opacity=0.7)
    _add_ols_trendline(fig, df['Lead_Time_Days'], df['Demand_PCS'],
                       line_color='#33415C', name='OLS Trendline (Overall)')
    fig.update_layout(xaxis_title='Lead Time (Days)', yaxis_title='Demand (PCS)',
                      title_x=0.5, plot_bgcolor='#F4F7FB', paper_bgcolor='white',
                      legend=dict(orientation='h', yanchor='bottom', y=1.02,
                                  xanchor='right', x=1))
    return save_plotly_figure(fig, '10_demand_vs_leadtime.png', output_dir)


# ===========================================================================
# ORCHESTRATOR — Generate all 10 charts
# ===========================================================================
def generate_all_eda_charts(df: pd.DataFrame, output_dir: str) -> Dict[str, str]:
    print("\n" + "=" * 60)
    print("           GENERATING EDA CHARTS")
    print("=" * 60)
    generators = [
        ('01 Company Order Quantity',       chart_company_order_quantity),
        ('02 Product Demand',               chart_product_demand),
        ('03 Daily Demand Trend',           chart_daily_demand_trend),
        ('04 Lead-Time Distribution',       chart_lead_time_distribution),
        ('05 Opening vs Closing Stock',     chart_opening_vs_closing),
        ('06 Safety Stock vs Demand',       chart_safety_stock_vs_demand),
        ('07 Stockout by Company',          chart_stockout_by_company),
        ('08 Service Level by Company',     chart_service_level_by_company),
        ('09 Total Cost Breakdown',         chart_cost_breakdown),
        ('10 Demand vs Lead-Time',          chart_demand_vs_leadtime),
    ]
    saved = {}
    for i, (name, fn) in enumerate(generators, 1):
        print(f"  [{i:02d}/10] Generating: {name} ...", end=" ")
        try:
            path = fn(df, output_dir)
            saved[name] = path
            print(f"OK -> {os.path.basename(path)}")
        except Exception as e:
            print(f"FAILED -> {e}")
            saved[name] = None
    n_ok = sum(1 for p in saved.values() if p)
    print(f"\nEDA charts generated: {n_ok}/10")
    print(f"Saved to: {output_dir}")
    print("=" * 60)
    return saved
