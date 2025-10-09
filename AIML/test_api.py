import requests
import json

def test_sentiment_analysis():
    url = "http://localhost:8000/predict"
    
    # Test cases
    test_cases = [
        "I really enjoyed this movie! The acting was great.",
        "This was the worst experience I've ever had.",
        "The product is okay, but could be better."
    ]
    
    for text in test_cases:
        print(f"\nTesting: {text}")
        response = requests.post(
            url,
            json={"text": text},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"Sentiment: {result['sentiment']}")
            print(f"Confidence: {result['confidence']:.2f}")
        else:
            print(f"Error: {response.status_code}")
            print(response.text)

if __name__ == "__main__":
    test_sentiment_analysis()
