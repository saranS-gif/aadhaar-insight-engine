import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
from database import init_db, save_to_db

# Initialize Faker with Indian locale
fake = Faker('en_IN')

# --- Configuration & Realistic Mappings ---
NUM_RECORDS = 10000  # Increased for better analytics

# Top states and some major districts for realism
STATE_DISTRICT_MAP = {
    "Uttar Pradesh": ["Lucknow", "Kanpur", "Varanasi", "Prayagraj", "Agra", "Ghaziabad", "Meerut"],
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Thane", "Nashik", "Aurangabad", "Solapur"],
    "Bihar": ["Patna", "Gaya", "Bhagalpur", "Muzaffarpur", "Purnia", "Darbhanga"],
    "West Bengal": ["Kolkata", "Howrah", "Durgapur", "Asansol", "Siliguri", "Malda"],
    "Madhya Pradesh": ["Bhopal", "Indore", "Jabalpur", "Gwalior", "Ujjain", "Sagar"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem", "Tirunelveli"],
    "Rajasthan": ["Jaipur", "Jodhpur", "Kota", "Bikaner", "Ajmer", "Udaipur"],
    "Karnataka": ["Bengaluru", "Mysuru", "Hubballi", "Dharwad", "Belagavi", "Mangaluru"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Bhavnagar", "Jamnagar"],
    "Andhra Pradesh": ["Visakhapatnam", "Vijayawada", "Guntur", "Nellore", "Kurnool", "Tirupati"],
    "Telangana": ["Hyderabad", "Warangal", "Nizamabad", "Khammam", "Karimnagar"],
    "Kerala": ["Thiruvananthapuram", "Kochi", "Kozhikode", "Thrissur", "Kollam"],
    "Punjab": ["Ludhiana", "Amritsar", "Jalandhar", "Patiala", "Bathinda"],
    "Haryana": ["Faridabad", "Gurugram", "Panipat", "Ambala", "Karnal"]
}

STATES = list(STATE_DISTRICT_MAP.keys())

REQUEST_TYPES = [
    "New Enrolment", 
    "Update - Biometric (Fingerprint/Iris/Photo)", 
    "Update - Demographic (Name/Gender/DOB)", 
    "Update - Address",
    "Update - Mobile/Email"
]

STATUS_CHOICES = ["Completed", "Rejected", "In-Process"]
REJECTION_REASONS = [
    "Biometric Exception Not Captured", 
    "Incomplete Mandatory Documents", 
    "Photo Quality (Grainy/Dark)", 
    "Duplicate Enrolment Detected", 
    "Invalid Proof of Address (PoA)", 
    "Invalid Proof of Identity (PoI)",
    "Operator Error / Technical Failure",
    "Data Mismatch (Documents vs Portal)"
]

def generate_timestamp(start_date, days_range):
    """Generates a timestamp with a realistic bias towards business hours."""
    days_offset = random.randint(0, days_range)
    base_timestamp = start_date + timedelta(days=days_offset)
    
    # Bias: 80% of requests happen between 9 AM and 6 PM
    if random.random() < 0.8:
        hour = random.randint(9, 17)
    else:
        hour = random.choice([7, 8, 18, 19, 20])
    
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    return base_timestamp.replace(hour=hour, minute=minute, second=second)

def generate_aadhaar_data(num_records=NUM_RECORDS):
    data = []
    start_date = datetime(2023, 1, 1)
    
    print(f"Generating {num_records} realistic Aadhaar records...")
    
    for i in range(num_records):
        # 1. Identity & Geography
        state = random.choices(STATES, weights=[15, 12, 10, 9, 8, 7, 7, 6, 6, 5, 5, 4, 3, 3])[0]
        district = random.choice(STATE_DISTRICT_MAP[state])
        
        # 2. Age & Gender
        # Realistic Indian demographic pyramid (roughly)
        age = random.choices(
            [random.randint(0, 5), random.randint(6, 18), random.randint(19, 45), random.randint(46, 75), random.randint(76, 100)],
            weights=[8, 18, 45, 23, 6]
        )[0]
        gender = random.choices(["Male", "Female", "Transgender"], weights=[51, 48, 1])[0]
        
        # 3. Request logic
        # Younger kids usually have New Enrolments, adults do more updates
        if age <= 5:
            req_type = random.choices(REQUEST_TYPES, weights=[90, 2, 3, 3, 2])[0]
        else:
            req_type = random.choices(REQUEST_TYPES, weights=[20, 20, 25, 20, 15])[0]
            
        # 4. Status & Processing
        # Default success rate 82%, rejections 14%, pending 4%
        status = random.choices(STATUS_CHOICES, weights=[82, 14, 4])[0]
        
        rejection_reason = None
        if status == "Rejected":
            rejection_reason = random.choice(REJECTION_REASONS)
            
        processing_time = None
        if status != "In-Process":
            # New enrolment takes longer than address update
            if req_type == "New Enrolment":
                processing_time = random.randint(7, 30)
            else:
                processing_time = random.randint(3, 15)
        
        # 5. Timestamp
        timestamp = generate_timestamp(start_date, 365 + 180) # Past 1.5 years
        
        # 6. Inject specific anomalies for the AI model to catch
        # Anomaly case: Specific operator in a district has 90% rejection rate (fraud/error)
        if district == "Lucknow" and random.random() < 0.05: # Lucknow 'bad' operator simulation
            status = "Rejected"
            rejection_reason = "Operator Error / Technical Failure"
            
        record = {
            "RecordID": f"AID-{200000 + i}",
            "Timestamp": timestamp,
            "State": state,
            "District": district,
            "Age": age,
            "Gender": gender,
            "RequestType": req_type,
            "Status": status,
            "RejectionReason": rejection_reason,
            "ProcessingTimeDays": processing_time
        }
        data.append(record)
    
    df = pd.DataFrame(data)
    
    # Sort by timestamp for better time-series visualization
    df = df.sort_values(by="Timestamp").reset_index(drop=True)
    
    return df

def save_data(df, filename="aadhaar_data.csv"):
    df.to_csv(filename, index=False)
    print(f"Dataset successfully exported to {filename} ({len(df)} rows)")

if __name__ == "__main__":
    init_db()
    df = generate_aadhaar_data()
    save_data(df)
    save_to_db(df)
    print("\nSample Data Preview:")
    print(df.head())
