import pandas as pd
import plotly.graph_objs as go
import json

def generate_anomaly_chart(df: pd.DataFrame) -> dict:
    """
    Generates a JSON-serializable Plotly figure.
    The chart contains:
      1. A line trace for revenue over date.
      2. A marker trace showing the detected anomalies.
    """
    
    # Trace 1: Line chart for revenue
    line_trace = go.Scatter(
        x=df['date'].astype(str).tolist(),
        y=df['revenue'].tolist(),
        mode='lines',
        name='Revenue',
        line=dict(color='blue')
    )
    
    # Trace 2: Markers for anomalies
    anomalies = df[df['is_anomaly']]
    marker_trace = go.Scatter(
        x=anomalies['date'].astype(str).tolist(),
        y=anomalies['revenue'].tolist(),
        mode='markers',
        name='Anomalies',
        marker=dict(color='red', size=10, symbol='x')
    )
    
    # Create the figure
    fig = go.Figure(data=[line_trace, marker_trace])
    
    fig.update_layout(
        title='Sales Revenue with Anomalies',
        xaxis_title='Date',
        yaxis_title='Revenue'
    )
    
    # Convert Plotly figure to a JSON-serializable dictionary
    fig_json = fig.to_plotly_json()
    
    return fig_json
