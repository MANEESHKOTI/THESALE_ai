from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import pandas as pd
import io

from .analysis import detect_anomalies, generate_explanation
from .plotting import generate_anomaly_chart

app = FastAPI()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Invalid file format. Only CSV is supported.")
    
    try:
        content = await file.read()
        df = pd.read_csv(io.BytesIO(content))
        
        # Verify required columns
        required_cols = {"date", "department", "region", "revenue", "units_sold"}
        if not required_cols.issubset(df.columns):
            raise HTTPException(status_code=400, detail=f"CSV must contain columns: {', '.join(required_cols)}")
            
        # Detect anomalies
        df_anomalies = detect_anomalies(df)
        
        # Generate chart
        chart_json = generate_anomaly_chart(df_anomalies)
        
        # Get the first anomaly for explanation
        anomalies_only = df_anomalies[df_anomalies['is_anomaly']]
        explanation = "No anomalies detected."
        
        if not anomalies_only.empty:
            first_anomaly = anomalies_only.iloc[0]
            # Context could be a 7-day window around the anomaly, but for now we just pass the dataframe or some context
            context_df = df_anomalies[(df_anomalies['date'] <= first_anomaly['date'])].tail(7)
            explanation = generate_explanation(first_anomaly, context_df)
            
        return JSONResponse(content={
            "chart": chart_json,
            "explanation": explanation
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
