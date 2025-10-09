import joblib
import os

def load_model_and_vectorizer():
    model_path = os.path.join('models', 'simple_sentiment_model.joblib')
    vectorizer_path = os.path.join('models', 'tfidf_vectorizer.joblib')
    
    if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
        print("Error: Model or vectorizer not found. Please train the model first.")
        return None, None
    
    model = joblib.load(model_path)
    vectorizer = joblib.load(vectorizer_path)
    return model, vectorizer

def predict_sentiment(text, model, vectorizer):
    # Preprocess the input text (using the same preprocessing as during training)
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    import re
    import string
    import nltk
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    
    def preprocess_text(text):
        if not isinstance(text, str):
            return ""
        text = text.lower()
        text = text.translate(str.maketrans('', '', string.punctuation))
        text = re.sub(r'\d+', '', text)
        tokens = text.split()
        stop_words = set(stopwords.words('english'))
        lemmatizer = WordNetLemmatizer()
        tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words]
        return ' '.join(tokens)
    
    # Preprocess and predict
    cleaned_text = preprocess_text(text)
    text_vec = vectorizer.transform([cleaned_text])
    prediction = model.predict(text_vec)
    return prediction[0]

if __name__ == "__main__":
    # Load the model and vectorizer
    print("Loading model and vectorizer...")
    model, vectorizer = load_model_and_vectorizer()
    if model is None or vectorizer is None:
        exit(1)
    
    print("\nSentiment Analysis Model Loaded!")
    print("Type 'quit' to exit.")
    
    test_samples = [
        "I really enjoyed this movie! The acting was great.",
        "This was the worst experience I've ever had.",
        "The product is okay, but could be better.",
        "quit"
    ]
    
    for text in test_samples:
        if text.lower() == 'quit':
            break
            
        print(f"\nAnalyzing: {text}")
        sentiment = predict_sentiment(text, model, vectorizer)
        print(f"Predicted Sentiment: {sentiment}")
