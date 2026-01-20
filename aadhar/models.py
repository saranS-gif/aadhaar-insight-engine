import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LinearRegression
from datetime import datetime

def detect_anomalies(df):
    """Uses Isolation Forest to detect unusual patterns in application data."""
    if df is None or df.empty:
        return pd.DataFrame()

    # Selecting features for anomaly detection
    features_to_encode = ['State', 'District', 'RequestType', 'Status']
    analysis_df = df.copy()
    
    # Fill NAs
    for col in features_to_encode + ['Age', 'ProcessingTimeDays']:
        if col in analysis_df.columns:
            if analysis_df[col].dtype == 'object':
                analysis_df[col] = analysis_df[col].fillna('Unknown')
            else:
                analysis_df[col] = analysis_df[col].fillna(analysis_df[col].median())

    # Encoding
    encoders = {}
    encoded_features = []
    for col in features_to_encode:
        if col in analysis_df.columns:
            le = LabelEncoder()
            analysis_df[f'{col}_Enc'] = le.fit_transform(analysis_df[col].astype(str))
            encoders[col] = le
            encoded_features.append(f'{col}_Enc')
    
    features = encoded_features + ['Age']
    if 'ProcessingTimeDays' in analysis_df.columns:
        features.append('ProcessingTimeDays')
    
    model = IsolationForest(contamination=0.03, random_state=42)
    df.loc[:, 'AnomalyScore'] = model.fit_predict(analysis_df[features])
    
    # -1 is anomaly, 1 is normal
    anomalies = df[df['AnomalyScore'] == -1].copy()
    return anomalies

def predict_future_demand(df):
    # Aggregating by date to get daily counts
    df['Date'] = df['Timestamp'].dt.date
    daily_counts = df.groupby('Date').size().reset_index(name='Counts')
    
    # Prepare data for regression (using ordinal date as feature)
    daily_counts['Date_Ordinal'] = pd.to_datetime(daily_counts['Date']).map(datetime.toordinal)
    
    X = daily_counts[['Date_Ordinal']]
    y = daily_counts['Counts']
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Predict for next 30 days
    last_date = daily_counts['Date'].max()
    future_dates = [last_date + pd.Timedelta(days=i) for i in range(1, 31)]
    future_ordinals = np.array([d.toordinal() for d in future_dates]).reshape(-1, 1)
    
    predictions = model.predict(future_ordinals)
    
    return pd.DataFrame({'Date': future_dates, 'PredictedDemand': predictions})

if __name__ == "__main__":
    from analytics import load_data
    df = load_data()
    if df is not None:
        anomalies = detect_anomalies(df)
        print(f"Detected {len(anomalies)} potential anomalies.")
        
        forecast = predict_future_demand(df)
        print("\nFuture Demand Forecast (first 5 days):\n", forecast.head())
        print("\nModel initialization complete.")
