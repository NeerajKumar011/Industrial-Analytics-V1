import pandas as pd
import numpy as np
from scipy import stats

def analyze_industrial_data(file):
    """
    Performs Z-score anomaly detection on pressure data.
    """
    df = pd.read_csv(file)
    
    # Check for required columns from your specific CSV structure
    required = ['Pressure', 'Temperature', 'Equipment Name']
    if not all(col in df.columns for col in required):
        missing = [col for col in required if col not in df.columns]
        raise ValueError(f"CSV missing columns: {', '.join(missing)}")

    # Calculate Z-Scores for Pressure (Anomalies are > 2 Standard Deviations)
    if len(df) > 1:
        # We use ddof=0 to avoid division by zero on very small sets
        z_scores = np.abs(stats.zscore(df['Pressure'], ddof=0))
        df['is_anomaly'] = z_scores > 2.0
    else:
        df['is_anomaly'] = False
        
    return df