# Aadhaar Insight Engine

A comprehensive data analytics and AI project to analyze Aadhaar enrolment and update patterns. This project uses synthetic data to identify societal trends, detect anomalies, and predict future demand.

## 🚀 Features
- **Data Generation**: Realistic mock data for India-wide Aadhaar activities.
- **Analytics**: Deep-dive EDA into registration volumes, rejection rates, and state-wise performance.
- **Anomaly Detection**: AI-powered identification of suspicious or inefficient enrolment patterns using Isolation Forest.
- **Demand Forecasting**: Predictive modeling to estimate future registration and update requirements.
- **Streamlit Dashboard**: A beautiful, interactive dashboard for data exploration.

## 🛠️ Tech Stack
- **Language**: Python 3.x
- **Libraries**: Pandas, NumPy, Scikit-learn, Plotly, Streamlit, Faker
- **Visuals**: Plotly Express & Graph Objects

## 📋 Installation & Setup

1. **Clone the repository** (or copy the files):
   ```bash
   mkdir aadhaar-insight-engine
   cd aadhaar-insight-engine
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Generate Data**:
   ```bash
   python data_generator.py
   ```

4. **Run the Dashboard**:
   ```bash
   streamlit run app.py
   ```

## 📂 Project Structure
- `data_generator.py`: Script to generate synthetic Aadhaar data.
- `analytics.py`: Core logic for data cleaning and EDA.
- `models.py`: AI models for anomalies and forecasting.
- `app.py`: Streamlit dashboard implementation.
- `report.md`: Technical project report.
- `presentation.md`: Presentation outline.
