import pytest
import pandas as pd
import numpy as np
from app.analysis import detect_anomalies

def test_detect_anomalies_no_anomaly():
    # Create a perfectly normal dataset
    dates = pd.date_range("2024-01-01", periods=50)
    df = pd.DataFrame({
        "date": dates,
        "revenue": [100.0] * 50,
        "department": ["Sales"] * 50,
        "region": ["North"] * 50,
        "units_sold": [10] * 50
    })
    
    # Introduce small noise to avoid 0 standard deviation if needed, 
    # but our logic replaces 0 with 1e-9.
    
    result = detect_anomalies(df)
    
    assert "is_anomaly" in result.columns
    assert "z_score" in result.columns
    assert not result["is_anomaly"].any(), "No anomalies should be detected in constant data"

def test_detect_anomalies_with_spike():
    dates = pd.date_range("2024-01-01", periods=60)
    # Mean around 100, std around 5
    np.random.seed(42)
    revenue = np.random.normal(100, 5, 60)
    
    # Introduce a massive spike at index 45
    revenue[45] = 1000.0
    
    df = pd.DataFrame({
        "date": dates,
        "revenue": revenue,
        "department": ["Sales"] * 60,
        "region": ["North"] * 60,
        "units_sold": [10] * 60
    })
    
    result = detect_anomalies(df)
    
    # The point at index 45 should be flagged as anomaly
    assert result.loc[45, "is_anomaly"] == True
    
    # Z-score should be high
    assert abs(result.loc[45, "z_score"]) > 2.5
