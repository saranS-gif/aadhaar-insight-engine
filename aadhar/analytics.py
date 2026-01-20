import pandas as pd
import numpy as np
from database import load_from_db

def load_data(filename="aadhaar_data.csv"):
    """Loads and performs initial cleaning of Aadhaar data (DB first, then CSV)."""
    # Try loading from DB first
    df = load_from_db()
    
    if df is not None:
        return df
        
    # Fallback to CSV
    try:
        df = pd.read_csv(filename)
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        # Ensure consistent types
        df['Age'] = pd.to_numeric(df['Age'], errors='coerce')
        return df
    except FileNotFoundError:
        return None

def get_summary_stats(df):
    """Returns high-level project KPIs."""
    if df is None or df.empty:
        return {
            "Total Records": 0,
            "Total Enrolments": 0,
            "Total Updates": 0,
            "Average Processing Time": 0,
            "Overall Rejection Rate": 0
        }
        
    total = len(df)
    enrolment_mask = df['RequestType'].str.contains('Enrolment', na=False)
    
    stats = {
        "Total Records": total,
        "Total Enrolments": int(enrolment_mask.sum()),
        "Total Updates": int((~enrolment_mask).sum()),
        "Average Processing Time": round(df['ProcessingTimeDays'].mean(), 2) if 'ProcessingTimeDays' in df else 0,
        "Overall Rejection Rate": round((df['Status'] == 'Rejected').mean() * 100, 2)
    }
    return stats

def group_by_state(df):
    """Aggregates volume and rejection rates by State."""
    state_perf = df.groupby('State').agg({
        'RecordID': 'count',
        'Status': lambda x: (x == 'Rejected').mean() * 100
    }).rename(columns={'RecordID': 'Count', 'Status': 'RejectionRate'}).sort_values(by='Count', ascending=False)
    return state_perf

def group_by_request_type(df):
    """Counts applications by request type."""
    return df.groupby('RequestType').size().reset_index(name='Count')

def get_rejection_trends(df):
    """Analyzes reasons for rejection."""
    rejected_df = df[df['Status'] == 'Rejected']
    return rejected_df.groupby('RejectionReason').size().sort_values(ascending=True)

def time_series_analysis(df):
    """Aggregates data for time-series visualization."""
    df['Date'] = df['Timestamp'].dt.date
    return df.groupby('Date').size().reset_index(name='Volume')

def get_demographic_analysis(df):
    """Analyzes age and gender distributions."""
    bins = [0, 5, 18, 45, 60, 100]
    labels = ['0-5', '6-18', '19-45', '46-60', '60+']
    df['AgeGroup'] = pd.cut(df['Age'], bins=bins, labels=labels, right=True)
    
    age_dist = df.groupby('AgeGroup', observed=True).size().reset_index(name='Count')
    gender_dist = df.groupby('Gender').size().reset_index(name='Count')
    
    return age_dist, gender_dist

if __name__ == "__main__":
    df = load_data()
    if df is not None:
        print("--- SUMMARY ---")
        print(get_summary_stats(df))
        
        print("\n--- STATE PERFORMANCE ---")
        print(group_by_state(df).head())
        
        print("\n--- REJECTION TRENDS ---")
        print(get_rejection_trends(df))
    else:
        print("Data file not found. Run data_generator.py first.")
