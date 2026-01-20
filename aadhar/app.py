import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from analytics import load_data, get_summary_stats, group_by_state, group_by_request_type, get_rejection_trends, time_series_analysis
from models import detect_anomalies, predict_future_demand
from database import init_db, save_to_db, load_from_db
import os

# Page Config
st.set_page_config(page_title="Aadhaar Insight Engine", layout="wide", page_icon="🆔")

# Custom CSS for Ultra-Premium Look
st.markdown("""
<style>
    /* Global Styles */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }

    /* Glassmorphism Card Effect */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.3);
        padding: 25px !important;
        border-radius: 20px !important;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.15) !important;
        transition: transform 0.3s ease-in-out;
    }
    
    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.2) !important;
    }

    /* Saffron Accent for Metrics */
    div[data-testid="stMetric"] > div:nth-child(1) {
        border-left: 6px solid #FF9933;
        padding-left: 10px;
    }

    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255, 255, 255, 0.5);
        backdrop-filter: blur(5px);
        padding: 10px;
        border-radius: 15px;
        gap: 15px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 10px 20px;
        color: #333 !important;
        transition: all 0.2s ease;
    }

    .stTabs [aria-selected="true"] {
        background: #138808 !important; /* Green */
        color: white !important;
        box-shadow: 0 4px 15px rgba(19, 136, 8, 0.3);
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 1px solid #e0e0e0;
    }

    /* Header Styling */
    h1 {
        color: #000080 !important;
        font-weight: 800 !important;
        letter-spacing: -1px;
    }

    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Title and Description
col_t1, col_t2 = st.columns([1, 6])
with col_t1:
    st.image("https://upload.wikimedia.org/wikipedia/en/thumb/c/cf/Aadhaar_Logo.svg/1200px-Aadhaar_Logo.svg.png", width=120)
with col_t2:
    st.title("Aadhaar Insight Engine")
    st.markdown("*Optimizing Citizen Services through AI & Data Analytics*")

# Load Data
if not os.path.exists("aadhaar_engine.db") and not os.path.exists("aadhaar_data.csv"):
    st.warning("⚠️ Database not found. Generating mock data for simulation...")
    from data_generator import generate_aadhaar_data, save_data
    init_db()
    df = generate_aadhaar_data()
    save_data(df)
    save_to_db(df)
else:
    df = load_data()

if df is not None:
    # Sidebar Filters
    st.sidebar.image("https://uidai.gov.in/images/logo/aadhaar_logo_english_230x100.png", width=150)
    st.sidebar.markdown("---")
    st.sidebar.header("🌍 Geography Filter")
    
    all_states = sorted(df['State'].unique())
    selected_states = st.sidebar.multiselect("Select States", options=all_states, default=all_states[:3])
    
    # District filter based on selected states
    if selected_states:
        relevant_districts = sorted(df[df['State'].isin(selected_states)]['District'].unique())
        selected_districts = st.sidebar.multiselect("Select Districts", options=relevant_districts, default=relevant_districts)
        filtered_df = df[df['State'].isin(selected_states) & df['District'].isin(selected_districts)]
    else:
        filtered_df = df
        st.sidebar.info("Select a state to see districts.")

    # Top Metrics
    stats = get_summary_stats(filtered_df)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📊 Total Records", f"{stats['Total Records']:,}")
    m2.metric("📝 New Enrolments", f"{stats['Total Enrolments']:,}")
    m3.metric("🔄 Updates", f"{stats['Total Updates']:,}")
    m4.metric("🚫 Rejection Rate", f"{stats['Overall Rejection Rate']:.1f}%")

    st.markdown("---")

    # Tabs for different analysis
    # Main Content Area with Shadow
    with st.container():
        tab1, tab2, tab3 = st.tabs(["📊 EDA & Trends", "⚠️ Anomaly Detection", "🔮 Future Predictions"])

        with tab1:
            st.markdown("### 📊 Market Penetration & Efficiency")
            c1, c2 = st.columns(2)
            
            with c1:
                state_data = group_by_state(filtered_df)
                fig_state = px.bar(state_data.reset_index(), x='State', y='Count', color='RejectionRate',
                                 title="<b>Volume vs. Rejection Efficiency</b>",
                                 color_continuous_scale='Turbo',
                                 labels={'RejectionRate': 'Rej %', 'Count': 'Records'})
                fig_state.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    margin=dict(l=20, r=20, t=50, b=20),
                    title_x=0.5
                )
                st.plotly_chart(fig_state, width='stretch')
                
            with c2:
                req_data = group_by_request_type(filtered_df)
                fig_req = px.pie(req_data, values='Count', names='RequestType', hole=0.6,
                               title="<b>Service Request Distribution</b>",
                               color_discrete_sequence=px.colors.qualitative.Pastel)
                fig_req.update_traces(textposition='outside', textinfo='percent+label')
                fig_req.update_layout(
                    showlegend=False,
                    paper_bgcolor='rgba(0,0,0,0)',
                    margin=dict(l=20, r=20, t=50, b=20),
                    title_x=0.5
                )
                st.plotly_chart(fig_req, width='stretch')

            st.markdown("---")
            st.markdown("### 🚫 Deep Dive: Rejection Causes")
            rejection_data = get_rejection_trends(filtered_df)
            fig_rej = px.bar(rejection_data, orientation='h', 
                            title="<b>Root Causes of Application Denial</b>",
                            color_discrete_sequence=['#FF4B4B'])
            fig_rej.update_layout(
                xaxis_title="Record Count", 
                yaxis_title="", 
                template="plotly_white",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=20, r=20, t=50, b=20),
                title_x=0.5
            )
            st.plotly_chart(fig_rej, width='stretch')

        with tab2:
            st.markdown("### 🕵️ AI-Driven Anomaly Detection")
            st.info("💡 Our Isolation Forest implementation identifies statistical outliers based on spatial, demographic, and temporal features.")
            
            anomalies = detect_anomalies(filtered_df)
            
            a_col1, a_col2, a_col3 = st.columns([1, 1, 1])
            a_col1.metric("Anomalies Found", len(anomalies))
            a_col2.metric("Anomaly Ratio", f"{(len(anomalies)/len(filtered_df)*100):.1f}%")
            a_col3.write("*Anomalies are flagged for administrative audit based on unusual pattern deviance.*")
            
            if not anomalies.empty:
                anomalies = anomalies.dropna(subset=['Age'])
                # Fill NaNs in size column to avoid Plotly errors
                if 'ProcessingTimeDays' in anomalies.columns:
                    anomalies['ProcessingTimeDays'] = anomalies['ProcessingTimeDays'].fillna(0)
                
                fig_anom = px.scatter(
                    anomalies,
                    x='Age',
                    y='State',
                    color='RequestType',
                    title="<b>Anomaly Distribution Across States</b>",
                    size='ProcessingTimeDays',
                    hover_data=['District', 'RejectionReason'],
                    color_discrete_sequence=px.colors.qualitative.Prism
                )
                fig_anom.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    title_x=0.5
                )
                st.plotly_chart(fig_anom, width='stretch')
                
                with st.expander("📄 View Anomaly Audit Log"):
                    st.dataframe(anomalies[['RecordID', 'State', 'District', 'Age', 'RequestType', 'Status', 'RejectionReason']], 
                                 width='stretch')

        with tab3:
            st.markdown("### 📈 Demand Forecasting & Capacity Planning")
            st.info("🔮 Scalable infrastructure planning requires proactive demand estimation. Below is our 30-day projection.")
            
            forecast = predict_future_demand(df)
            
            fig_forecast = go.Figure()
            historical = df.groupby(df['Timestamp'].dt.date).size().reset_index(name='Counts')
            
            fig_forecast.add_trace(go.Scatter(x=historical['Timestamp'], y=historical['Counts'], 
                                            name='Historical', line=dict(color='#000080', width=2)))
            
            fig_forecast.add_trace(go.Scatter(x=forecast['Date'], y=forecast['PredictedDemand'], 
                                            name='Forecast', line=dict(dash='dash', color='#FF9933', width=3)))
            
            fig_forecast.update_layout(
                title="<b>Next-Gen Application Volume Projection</b>",
                xaxis_title="Timeline",
                yaxis_title="Volume",
                plot_bgcolor='white',
                paper_bgcolor='rgba(0,0,0,0)',
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                title_x=0.5
            )
            st.plotly_chart(fig_forecast, width='stretch')
            
            p1, p2, p3 = st.columns(3)
            p1.metric("Avg daily Vol", f"{forecast['PredictedDemand'].mean():.0f}")
            p2.metric("Peak Expected", f"{forecast['PredictedDemand'].max():.0f}")
            p3.success("System Capacity: OK ✅")


else:
    st.error("❌ Could not connect to the Aadhaar Data Engine. Please check if 'aadhaar_data.csv' exists.")
