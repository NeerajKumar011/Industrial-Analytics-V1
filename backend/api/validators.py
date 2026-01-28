import pandas as pd
from django.core.exceptions import ValidationError

def validate_csv_security(file):
    # 1. Extension Check
    if not file.name.endswith('.csv'):
        raise ValidationError("Only CSV files are allowed.")
    
    # 2. Content Sanitization
    try:
        df = pd.read_csv(file)
        required_cols = ['Equipment Name', 'Pressure', 'Temperature']
        for col in required_cols:
            if col not in df.columns:
                raise ValidationError(f"Missing column: {col}")
        
        # Check for Script Tags (XSS Prevention)
        if df.astype(str).apply(lambda x: x.str.contains('<script')).any().any():
            raise ValidationError("Security Violation: Script tags detected.")
            
    except Exception:
        raise ValidationError("Malformed or unreadable CSV file.")