import pandas as pd
from pathlib import Path
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_csv_files(directory: str) -> pd.DataFrame:
    """
    Load all CSV files from the specified directory and combine them into a single DataFrame.
    
    Args:
        directory: Path to the directory containing CSV files
        
    Returns:
        Combined pandas DataFrame containing data from all CSV files
    """
    directory = Path(directory)
    if not directory.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")
        
    csv_files = list(directory.glob('*.csv'))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {directory}")
        
    logger.info(f"Found {len(csv_files)} CSV files in {directory}")
    
    # Load and combine all CSV files
    dfs = []
    for file in csv_files:
        try:
            logger.info(f"Loading {file.name}...")
            df = pd.read_csv(file)
            dfs.append(df)
            logger.info(f"Loaded {len(df)} rows from {file.name}")
        except Exception as e:
            logger.error(f"Error loading {file}: {str(e)}")
    
    if not dfs:
        raise ValueError("No valid CSV files could be loaded")
        
    # Combine all DataFrames
    combined_df = pd.concat(dfs, ignore_index=True)
    logger.info(f"Combined dataset contains {len(combined_df)} rows")
    
    return combined_df

def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Preprocess the combined DataFrame to match our Review model structure.
    
    Args:
        df: Raw combined DataFrame from CSV files
        
    Returns:
        Processed DataFrame with standardized column names and data types
    """
    # Make a copy to avoid modifying the original
    df = df.copy()
    
    # First, let's see what columns we have
    logger.info("Available columns in the data:")
    for col in df.columns:
        logger.info(f"- {col}")
    
    # Standardize column names (handle different column names in different files)
    column_mapping = {
        # Common columns across different CSV formats
        'id': 'id',
        'reviews.id': 'review_id',
        'reviews.rating': 'rating',
        'reviews.text': 'review_text',
        'reviews.title': 'title',
        'reviews.username': 'user_id',
        'reviews.date': 'created_at',
        'reviews.dateAdded': 'created_at',
        'reviews.doRecommend': 'do_recommend',
        'reviews.didPurchase': 'did_purchase',
        'reviews.numHelpful': 'helpful_votes',
        'reviews.userCity': 'user_city',
        'reviews.userProvince': 'user_province',
        'reviews.sourceURLs': 'source_url',
        
        # Product information
        'asins': 'product_id',
        'asin': 'product_id',
        'product_id': 'product_id',
        'name': 'product_name',
        'brand': 'brand',
        'categories': 'categories',
        'primaryCategories': 'primary_category',
        'manufacturer': 'manufacturer',
        'manufacturerNumber': 'manufacturer_number',
        'keys': 'key',
        'sourceURLs': 'source_urls',
        'dateAdded': 'date_added',
        'dateUpdated': 'date_updated',
        'imageURLs': 'image_urls',
        'ean': 'ean'
    }
    
    # Rename columns based on the mapping
    df = df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns})
    
    # Ensure required columns exist, create if missing
    required_columns = {
        'product_id': 'unknown',
        'review_text': '',
        'rating': 0,
        'title': '',
        'user_id': 'anonymous',
        'sentiment': 'neutral',
        'created_at': pd.Timestamp.now(),
        'product_name': 'Unknown Product',
        'brand': 'Unknown Brand'
    }
    
    for col, default in required_columns.items():
        if col not in df.columns:
            df[col] = default
    
    # Clean and convert data types
    if 'rating' in df.columns:
        df['rating'] = pd.to_numeric(df['rating'], errors='coerce').fillna(0).astype(float)
        # Ensure rating is between 1 and 5
        df['rating'] = df['rating'].clip(1, 5)
        # Convert to integer if all ratings are whole numbers
        if (df['rating'] % 1 == 0).all():
            df['rating'] = df['rating'].astype(int)
    
    if 'created_at' in df.columns:
        df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce').fillna(pd.Timestamp.now())
    
    # Clean text fields
    text_columns = ['review_text', 'title', 'product_name', 'brand', 'categories']
    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].fillna('').astype(str).str.strip()
    
    # Generate product_id if missing
    if 'product_id' not in df.columns or df['product_id'].isna().all():
        if 'product_name' in df.columns and 'brand' in df.columns:
            # Create a product ID from brand and product name
            df['product_id'] = (df['brand'] + ' ' + df['product_name']).str.replace(r'\s+', '-', regex=True).str.lower()
        else:
            # Fallback to index if we can't create a meaningful ID
            df['product_id'] = 'product-' + df.index.astype(str)
    
    # Generate user_id if missing
    if 'user_id' not in df.columns or df['user_id'].isna().all():
        df['user_id'] = 'user-' + pd.Series(range(len(df))).astype(str)
    
    # Generate title if missing
    if 'title' not in df.columns or df['title'].isna().all():
        if 'review_text' in df.columns:
            # Use first 50 chars of review text as title
            df['title'] = df['review_text'].str[:50] + ('...' if df['review_text'].str.len() > 50 else '')
    
    # Add updated_at timestamp
    df['updated_at'] = None
    
    # Ensure we have at least one row with valid data
    if df.empty:
        raise ValueError("No valid data found in the CSV files")
    
    return df

def load_and_preprocess_data(directory: str) -> List[Dict[str, Any]]:
    """
    Load and preprocess data from CSV files, returning a list of dictionaries
    that can be directly inserted into our database.
    """
    # Load raw data
    raw_df = load_csv_files(directory)
    
    # Preprocess the data
    processed_df = preprocess_data(raw_df)
    
    # Convert to list of dictionaries
    return processed_df.to_dict('records')

if __name__ == "__main__":
    try:
        # Example usage
        directory = r"D:\C Downloads\Projects"
        reviews = load_and_preprocess_data(directory)
        print(f"Successfully loaded and processed {len(reviews)} reviews")
        if reviews:
            print("\nFirst review sample:")
            for k, v in list(reviews[0].items())[:10]:  # Show first 10 fields
                print(f"{k}: {v}")
    except Exception as e:
        print(f"Error: {str(e)}")
        raise
