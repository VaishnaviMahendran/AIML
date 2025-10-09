from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import os
import uvicorn
from typing import Optional
import nltk

# Download required NLTK data
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)

app = FastAPI(title="Sentiment Analysis API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for model and vectorizer
model = None
vectorizer = None

class SentimentRequest(BaseModel):
    text: str

class SentimentResponse(BaseModel):
    text: str
    sentiment: str
    confidence: Optional[float] = None

def load_model_and_vectorizer():
    global model, vectorizer
    try:
        model_path = os.path.join('models', 'simple_sentiment_model.joblib')
        vectorizer_path = os.path.join('models', 'tfidf_vectorizer.joblib')
        
        if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
            raise Exception("Model or vectorizer not found. Please train the model first.")
            
        model = joblib.load(model_path)
        vectorizer = joblib.load(vectorizer_path)
        print("Model and vectorizer loaded successfully")
    except Exception as e:
        print(f"Error loading model: {str(e)}")
        raise

@app.on_event("startup")
async def startup_event():
    load_model_and_vectorizer()

@app.get("/")
async def root():
    return {
        "message": "Sentiment Analysis API",
        "endpoints": {
            "POST /predict": "Predict sentiment of a text",
            "GET /health": "Check if the API is running"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/predict", response_model=SentimentResponse)
async def predict_sentiment(request: SentimentRequest):
    if model is None or vectorizer is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        # Preprocess the input text with stronger normalization
        from nltk.corpus import stopwords
        from nltk.stem import WordNetLemmatizer
        import re
        import string

        def preprocess_text(text: str) -> str:
            if not isinstance(text, str):
                return ""
            # Normalize whitespace and accents
            text = text.strip()
            text = text.lower()
            # Remove URLs, emails, and usernames/hashtags
            text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
            text = re.sub(r'\S+@\S+\.\S+', ' ', text)
            text = re.sub(r'[@#]\w+', ' ', text)
            # Remove punctuation and numbers
            text = text.translate(str.maketrans('', '', string.punctuation))
            text = re.sub(r'\d+', ' ', text)
            # Collapse repeated characters (coooool -> cool)
            text = re.sub(r'(.)\1{2,}', r'\1\1', text)
            # Tokenize and lemmatize, remove stopwords and very short tokens
            tokens = text.split()
            stop_words = set(stopwords.words('english'))
            lemmatizer = WordNetLemmatizer()
            tokens = [
                lemmatizer.lemmatize(token)
                for token in tokens
                if token not in stop_words and len(token) > 2
            ]
            return ' '.join(tokens)

        cleaned_text = preprocess_text(request.text)
        text_vec = vectorizer.transform([cleaned_text])
        sentiment = model.predict(text_vec)[0]
        
        # Get prediction probabilities
        probas = model.predict_proba(text_vec)[0]
        confidence = max(probas)  # Confidence is the maximum probability
        # Map to canonical labels if needed
        if isinstance(sentiment, (list, tuple)):
            sentiment = sentiment[0]
        sentiment = str(sentiment).lower()
        if sentiment not in { 'positive', 'negative', 'neutral' }:
            # Fallback mapping for binary models
            sentiment = 'positive' if probas.argmax() == 1 else 'negative'

        return {
            "text": request.text,
            "sentiment": sentiment,
            "confidence": float(confidence)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("sentiment_api:app", host="0.0.0.0", port=8000, reload=True)
