import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import nltk
from nltk.corpus import movie_reviews
import joblib

# Download required NLTK data
print("Downloading NLTK data...")
nltk.download('movie_reviews')
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('omw-1.4')

def load_movie_reviews():
    """Load the NLTK movie reviews dataset"""
    print("Loading movie reviews dataset...")
    
    # Get file IDs for positive and negative reviews
    pos_reviews = [(movie_reviews.raw(fileid), 'positive') 
                  for fileid in movie_reviews.fileids('pos')]
    neg_reviews = [(movie_reviews.raw(fileid), 'negative') 
                  for fileid in movie_reviews.fileids('neg')]
    
    # Combine and shuffle the reviews
    all_reviews = pos_reviews + neg_reviews
    np.random.shuffle(all_reviews)
    
    # Convert to DataFrame
    df = pd.DataFrame(all_reviews, columns=['text', 'sentiment'])
    print(f"Loaded {len(df)} reviews")
    print("\nClass distribution:")
    print(df['sentiment'].value_counts())
    
    return df

def preprocess_text(text):
    """Preprocess text data"""
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    import re
    import string
    
    if not isinstance(text, str):
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))
    
    # Remove numbers
    text = re.sub(r'\d+', '', text)
    
    # Tokenization
    tokens = text.split()
    
    # Remove stopwords and lemmatize
    stop_words = set(stopwords.words('english'))
    lemmatizer = WordNetLemmatizer()
    
    tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words]
    
    return ' '.join(tokens)

def train_and_evaluate():
    """Train and evaluate the sentiment analysis model"""
    # Load and preprocess data
    df = load_movie_reviews()
    
    print("\nPreprocessing text data (this may take a few minutes)...")
    df['cleaned_text'] = df['text'].apply(preprocess_text)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        df['cleaned_text'],
        df['sentiment'],
        test_size=0.2,
        random_state=42,
        stratify=df['sentiment']
    )
    
    # Vectorize text
    print("\nVectorizing text data...")
    vectorizer = TfidfVectorizer(max_features=5000)
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    # Train model
    print("\nTraining model...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train_vec, y_train)
    
    # Evaluate model
    print("\nEvaluating model...")
    y_pred = model.predict(X_test_vec)
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    print("\nAccuracy:", accuracy_score(y_test, y_pred))
    
    # Save model
    os.makedirs('models', exist_ok=True)
    model_path = os.path.join('models', 'simple_sentiment_model.joblib')
    vectorizer_path = os.path.join('models', 'tfidf_vectorizer.joblib')
    
    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)
    
    print(f"\nModel saved to {model_path}")
    print(f"Vectorizer saved to {vectorizer_path}")

if __name__ == "__main__":
    print("Starting sentiment analysis model training...")
    train_and_evaluate()
