import os
import pandas as pd

def check_file(filepath):
    print(f"Checking file: {filepath}")
    print(f"File exists: {os.path.exists(filepath)}")
    print(f"File size: {os.path.getsize(filepath) / (1024 * 1024):.2f} MB")
    
    try:
        # Try reading with pandas
        print("\nTrying to read with pandas...")
        df = pd.read_csv(filepath, nrows=5)
        print("\nFirst 5 rows:")
        print(df)
        
    except Exception as e:
        print(f"\nError reading with pandas: {str(e)}")
        
        # Try reading as plain text
        print("\nTrying to read as text...")
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                first_lines = [next(f) for _ in range(5)]
            print("\nFirst 5 lines:")
            for i, line in enumerate(first_lines, 1):
                print(f"{i}: {line.strip()}")
        except Exception as e2:
            print(f"Error reading as text: {str(e2)}")

if __name__ == "__main__":
    filepath = os.path.join('data', '1429_1.csv')
    check_file(filepath)
