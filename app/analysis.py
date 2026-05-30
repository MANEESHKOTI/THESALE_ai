import os
import pandas as pd
import requests

def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Detects anomalies using z-scores on a 30-day rolling window.
    """
    df = df.copy()
    
    # Ensure date is sorted
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')
    
    # Calculate rolling mean and standard deviation
    rolling_mean = df['revenue'].rolling(window=30, min_periods=1).mean()
    rolling_std = df['revenue'].rolling(window=30, min_periods=1).std()
    
    # Fill NA for std where rolling window has size 1
    rolling_std = rolling_std.fillna(0)
    
    # Avoid division by zero
    std_safe = rolling_std.replace(0, 1e-9)
    
    # Calculate z-score
    df['z_score'] = (df['revenue'] - rolling_mean) / std_safe
    
    # Identify anomalies
    df['is_anomaly'] = df['z_score'].abs() > 2.5
    
    return df

def generate_explanation(anomaly_data: pd.Series, context_df: pd.DataFrame) -> str:
    """
    Queries an LLM to generate an explanation for a given anomaly.
    """
    prompt = f"""
    You are an expert sales analyst. We detected an anomaly in sales data.
    On {anomaly_data['date']}, the revenue was ${anomaly_data['revenue']:.2f}, 
    with a z-score of {anomaly_data['z_score']:.2f}.
    
    Please provide a brief, insightful explanation of what this anomaly might indicate. 
    Keep it concise but informative.
    """
    
    anthropic_api_key = os.environ.get("ANTHROPIC_API_KEY")
    ollama_base_url = os.environ.get("OLLAMA_BASE_URL")
    
    if anthropic_api_key:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=anthropic_api_key)
            message = client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=150,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text
        except Exception as e:
            return f"Error communicating with Anthropic API: {str(e)}"
    elif ollama_base_url:
        try:
            response = requests.post(
                f"{ollama_base_url}/api/generate",
                json={
                    "model": "llama3", # or "llama2", depending on availability
                    "prompt": prompt,
                    "stream": False
                },
                timeout=120
            )
            response.raise_for_status()
            return response.json().get("response", "No response from local LLM.")
        except Exception as e:
            return f"Error communicating with local LLM (Ollama): {str(e)}"
    else:
        return "No LLM configuration found. Cannot generate explanation."
