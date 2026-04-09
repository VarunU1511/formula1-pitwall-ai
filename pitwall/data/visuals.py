import logging
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import fastf1

logger = logging.getLogger(__name__)

# Design System colors (Dark Theme, High-Contrast)
THEME_COLORS = {
    "background": "#131313",  # surface container based on Stitch output
    "surface": "#201f1f",     # elevated surface
    "primary": "#E10600",     # F1 red
    "text": "#e5e2e1",
    "throttle": "#00C853",
    "brake": "#D50000"
}

def update_layout_dark(fig: go.Figure) -> go.Figure:
    """Applies the F1 PitWall AI dark theme aesthetic to a plotly figure."""
    fig.update_layout(
        plot_bgcolor=THEME_COLORS["surface"],
        paper_bgcolor=THEME_COLORS["background"],
        font_color=THEME_COLORS["text"],
        font_family="Space Grotesk, Inter, sans-serif",
        margin=dict(l=40, r=40, t=60, b=40),
        xaxis=dict(showgrid=True, gridcolor="#353534", zeroline=False),
        yaxis=dict(showgrid=True, gridcolor="#353534", zeroline=False),
        colorway=[THEME_COLORS["primary"], "#b4c5ff", "#0163ff", "#ffdad6", "#ffb4ab"]
    )
    return fig

def plot_speed_trace(lap: fastf1.core.Lap, output_file: str = "speed_trace.html") -> go.Figure:
    """Plot speed telemetry for a single lap."""
    telemetry = lap.get_telemetry()
    fig = px.line(telemetry, x="Distance", y="Speed", 
                  title=f"Speed Trace - {lap['Driver']} Lap {lap['LapNumber']}")
    fig = update_layout_dark(fig)
    fig.write_html(output_file)
    logger.info(f"Saved {output_file}")
    return fig

def plot_throttle_brake(lap: fastf1.core.Lap, output_file: str = "throttle_brake.html") -> go.Figure:
    """Plot throttle and brake trace overlay."""
    telemetry = lap.get_telemetry()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=telemetry["Distance"], y=telemetry["Throttle"], 
                             mode='lines', name="Throttle", line=dict(color=THEME_COLORS["throttle"])))
    fig.add_trace(go.Scatter(x=telemetry["Distance"], y=telemetry["Brake"] * 100, 
                             mode='lines', name="Brake", line=dict(color=THEME_COLORS["brake"])))
    fig.update_layout(title=f"Throttle & Brake Overlay - {lap['Driver']} Lap {lap['LapNumber']}")
    fig = update_layout_dark(fig)
    fig.write_html(output_file)
    logger.info(f"Saved {output_file}")
    return fig

def plot_position_changes(laps_df: pd.DataFrame, output_file: str = "position_changes.html") -> go.Figure:
    """Plot position changes across all laps for all drivers."""
    if 'Position' not in laps_df.columns:
        logger.error("laps_df does not contain 'Position' column.")
        return go.Figure()
        
    fig = px.line(laps_df, x="LapNumber", y="Position", color="Driver", 
                  title="Race Position Changes")
    fig.update_yaxes(autorange="reversed")
    fig = update_layout_dark(fig)
    fig.write_html(output_file)
    logger.info(f"Saved {output_file}")
    return fig

def plot_tyre_age_heatmap(laps_df: pd.DataFrame, output_file: str = "tyre_heatmap.html") -> go.Figure:
    """Plot a heatmap of tyre age over laps for each driver."""
    if 'TyreLife' not in laps_df.columns:
        logger.error("laps_df does not contain 'TyreLife' column.")
        return go.Figure()
        
    pivot = laps_df.pivot(index="Driver", columns="LapNumber", values="TyreLife")
    fig = px.imshow(pivot, title="Tyre Age Heatmap",
                    color_continuous_scale="Reds", aspect="auto")
    fig = update_layout_dark(fig)
    fig.write_html(output_file)
    logger.info(f"Saved {output_file}")
    return fig

def plot_gap_evolution(laps_df: pd.DataFrame, ref_driver: str, output_file: str = "gap_evolution.html") -> go.Figure:
    """Plot gap evolution relative to a reference driver."""
    if 'LapTime' not in laps_df.columns:
        return go.Figure()
        
    df = laps_df.copy()
    df['LapTimeSeconds'] = df['LapTime'].dt.total_seconds()
    df['CumulativeTime'] = df.groupby('Driver')['LapTimeSeconds'].cumsum()
    
    ref_times = df[df['Driver'] == ref_driver].set_index('LapNumber')['CumulativeTime']
    
    def calculate_gap(row):
        lap = row['LapNumber']
        if lap in ref_times.index:
            return row['CumulativeTime'] - ref_times[lap]
        return None
        
    df['GapToRef'] = df.apply(calculate_gap, axis=1)
    
    fig = px.line(df, x="LapNumber", y="GapToRef", color="Driver", 
                  title=f"Gap Evolution vs {ref_driver}")
    fig.update_yaxes(autorange="reversed")
    fig = update_layout_dark(fig)
    fig.write_html(output_file)
    logger.info(f"Saved {output_file}")
    return fig
