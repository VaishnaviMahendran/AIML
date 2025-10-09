import os

def inspect_file(filepath):
    print(f"Inspecting file: {os.path.abspath(filepath)}")
    print(f"File exists: {os.path.exists(filepath)}")
    
    if not os.path.exists(filepath):
        print("File not found. Please check the path.")
        return
    
    # Get file stats
    file_size = os.path.getsize(filepath)
    print(f"File size: {file_size} bytes")
    
    # Try to read first 200 bytes to check the content
    try:
        with open(filepath, 'rb') as f:
            first_bytes = f.read(200)
            print("\nFirst 200 bytes (hex):")
            print(' '.join(f"{b:02x}" for b in first_bytes))
            
            print("\nFirst 200 bytes (as text):")
            try:
                print(first_bytes.decode('utf-8', errors='replace'))
            except Exception as e:
                print(f"Error decoding as UTF-8: {e}")
    except Exception as e:
        print(f"\nError reading file: {e}")

if __name__ == "__main__":
    filepath = os.path.join('data', '1429_1.csv', 'amazon_reviews.csv')
    inspect_file(filepath)
