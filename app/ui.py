import streamlit as st
import requests
import pandas as pd
import plotly.graph_objs as go
import plotly.io as pio

st.title("AI-Powered Sales Anomaly Detector")

# File uploader
st.markdown('<div data-test-id="file-uploader">', unsafe_allow_html=True)
uploaded_file = st.file_uploader("Upload Sales Data (CSV)", type="csv")
st.markdown('</div>', unsafe_allow_html=True)

# Analyze button
st.markdown('<div data-test-id="analyze-button">', unsafe_allow_html=True)
analyze_btn = st.button("Analyze")
st.markdown('</div>', unsafe_allow_html=True)

if analyze_btn and uploaded_file is not None:
    with st.spinner("Analyzing data..."):
        try:
            # Send file to the FastAPI backend
            # Since docker-compose puts them in the same container for this setup, localhost works
            # Or if they were separate, it would be http://app:8000/analyze
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")}
            response = requests.post("http://localhost:8000/analyze", files=files)
            
            if response.status_code == 200:
                data = response.json()
                
                # Chart
                st.subheader("Sales Revenue with Anomalies")
                st.markdown('<div data-test-id="plotly-chart">', unsafe_allow_html=True)
                fig_json = data.get("chart", {})
                
                # Reconstruct figure properly
                if "data" in fig_json and "layout" in fig_json:
                    fig = go.Figure(data=fig_json["data"], layout=fig_json["layout"])
                    st.plotly_chart(fig, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Explanation
                st.subheader("Anomaly Explanation")
                explanation = data.get("explanation", "No explanation available.")
                st.markdown(f'<div data-test-id="llm-explanation">{explanation}</div>', unsafe_allow_html=True)
                
            else:
                st.error(f"Error from API: {response.status_code} - {response.text}")
        except Exception as e:
            st.error(f"Failed to connect to backend API: {str(e)}")
elif analyze_btn:
    st.warning("Please upload a CSV file first.")

