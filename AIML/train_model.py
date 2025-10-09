import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import re
import string
import joblib

# Download required NLTK data
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('omw-1.4')

def load_data(filepath):
    """Load and preprocess the dataset"""
    print(f"Loading dataset from: {filepath}")
    
    # Check if file exists
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"The file {filepath} does not exist.")
    
    try:
        # Try reading with different encodings if needed
        try:
            df = pd.read_csv(filepath, low_memory=False)
        except UnicodeDecodeError:
            print("UTF-8 encoding failed, trying with 'latin-1'...")
            df = pd.read_csv(filepath, encoding='latin-1', low_memory=False)
        
        # Display basic info
        print("\nDataset loaded successfully!")
        print("\nDataset shape:", df.shape)
        print("\nColumn names:", df.columns.tolist())
        print("\nFirst few rows:")
        print(df.head())
        
        return df
    
    except Exception as e:
        print(f"\nError loading the dataset: {str(e)}")
        print("\nPlease check if the file is a valid CSV and not corrupted.")
        raise

def preprocess_text(text):
    """Preprocess text data"""
    if not isinstance(text, str):
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove URLs
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    
    # Remove HTML tags
    text = re.sub(r'<.*?>', '', text)
    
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

def prepare_data(df):
    """Prepare data for training"""
    print("\nPreparing data...")
    
    # Select relevant columns (adjust based on your CSV structure)
    # Assuming 'reviewText' contains the review text and 'overall' contains the rating
    if 'reviewText' not in df.columns or 'overall' not in df.columns:
        raise ValueError("Required columns 'reviewText' and 'overall' not found in the dataset")
    
    # Create a copy to avoid SettingWithCopyWarning
    df_clean = df[['reviewText', 'overall']].copy()
    
    # Drop rows with missing values
    df_clean = df_clean.dropna()
    
    # Convert ratings to sentiment (1-2: negative, 3: neutral, 4-5: positive)
    df_clean['sentiment'] = df_clean['overall'].apply(
        lambda x: 'positive' if x > 3 else ('neutral' if x == 3 else 'negative')
    )
    
    # Preprocess text
    print("Preprocessing text (this may take a while)...")
    df_clean['cleaned_text'] = df_clean['reviewText'].apply(preprocess_text)
    
    return df_clean

def train_model(X_train, y_train):
    """Train a Random Forest classifier"""
    print("\nTraining model...")
    
    # Vectorize text data
    vectorizer = TfidfVectorizer(max_features=5000)
    X_train_vec = vectorizer.fit_transform(X_train)
    
    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train_vec, y_train)
    
    return model, vectorizer

def evaluate_model(model, vectorizer, X_test, y_test):
    """Evaluate the model"""
    print("\nEvaluating model...")
    
    # Vectorize test data
    X_test_vec = vectorizer.transform(X_test)
    
    # Make predictions
    y_pred = model.predict(X_test_vec)
    
    # Print evaluation metrics
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    print("\nAccuracy:", accuracy_score(y_test, y_pred))

def save_model(model, vectorizer, model_dir='models'):
    """Save the trained model and vectorizer"""
    # Create models directory if it doesn't exist
    os.makedirs(model_dir, exist_ok=True)
    
    # Save model and vectorizer
    model_path = os.path.join(model_dir, 'sentiment_model.joblib')
    vectorizer_path = os.path.join(model_dir, 'tfidf_vectorizer.joblib')
    
    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)
    
    print(f"\nModel saved to {model_path}")
    print(f"Vectorizer saved to {vectorizer_path}")

def ensure_data_available():
    """Ensure the data file is available in the expected location"""
    source_file = os.path.join('data', '1429_1.csv', 'amazon_reviews.csv')
    target_dir = os.path.join('data', 'processed_data')
    target_file = os.path.join(target_dir, 'reviews.csv')
    
    # Create target directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)
    
    # Copy the file if it doesn't exist in the target location
    if not os.path.exists(target_file) and os.path.exists(source_file):
        import shutil
        print(f"Copying data file to: {target_file}")
        shutil.copy2(source_file, target_file)
    
    return target_file

def main():
    # Get the data file path
    data_path = ensure_data_available()
    print(f"Using dataset at: {os.path.abspath(data_path)}")
    print(f"File exists: {os.path.exists(data_path)}")
    if os.path.exists(data_path):
        print(f"File size: {os.path.getsize(data_path) / (1024 * 1024):.2f} MB")
    
    try:
        # Check if data directory exists
        if not os.path.exists('data'):
            print("Error: 'data' directory not found. Please ensure the data directory exists.")
            return
            
        # Check if the specific file exists
        if not os.path.exists(data_path):
            print(f"Error: File not found at {data_path}")
            print("Please ensure the file exists at the specified path.")
            print("Current working directory:", os.getcwd())
            print("Contents of the data directory:")
            print(os.listdir('data'))
            if os.path.exists(os.path.join('data', '1429_1.csv')):
                print("\nContents of 1429_1.csv directory:")
                print(os.listdir(os.path.join('data', '1429_1.csv')))
            return
        
        print(f"\n{'='*50}")
        print("STARTING MODEL TRAINING")
        print(f"{'='*50}\n")
        
        # Load and preprocess data
        print("\n[1/5] Loading dataset...")
        df = load_data(data_path)
        
        print("\n[2/5] Preparing data...")
        df_clean = prepare_data(df)
        
        # Split data into train and test sets
        X_train, X_test, y_train, y_test = train_test_split(
            df_clean['cleaned_text'],
            df_clean['sentiment'],
            test_size=0.2,
            random_state=42,
            stratify=df_clean['sentiment']
        )
        
        # Train model
        print("\n[3/5] Training model...")
        model, vectorizer = train_model(X_train, y_train)
        
        # Evaluate model
        print("\n[4/5] Evaluating model...")
        evaluate_model(model, vectorizer, X_test, y_test)
        
        # Save model
        print("\n[5/5] Saving model...")
        save_model(model, vectorizer)
        
        print(f"\n{'='*50}")
        print("MODEL TRAINING COMPLETED SUCCESSFULLY!")
        print(f"{'='*50}")
        
    except Exception as e:
        print(f"\nAn error occurred: {str(e)}")
        if 'df' in locals():
            print("\nAvailable columns in the dataset:")
            print(df.columns.tolist())

if __name__ == "__main__":
    main()
