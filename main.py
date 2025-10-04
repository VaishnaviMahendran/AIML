from fastapi import FastAPI, HTTPException, Depends, status, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uvicorn
import pandas as pd
from datetime import datetime
import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Import the data loader
from data_loader import load_and_preprocess_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

app = FastAPI(title="Product Review Sentiment Analysis")

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory database (in production, use a real database)
reviews_db = []

# Load data from CSV files on startup
DATA_DIRECTORY = r"D:\C Downloads\Projects"
try:
    logger.info("Loading data from CSV files...")
    initial_data = load_and_preprocess_data(DATA_DIRECTORY)
    reviews_db = initial_data
    logger.info(f"Successfully loaded {len(reviews_db)} reviews from CSV files")
except Exception as e:
    logger.error(f"Error loading initial data: {str(e)}")
    reviews_db = []  # Start with empty database if loading fails

class ReviewBase(BaseModel):
    product_id: str
    review_text: str
    title: str
    user_id: str
    rating: int

class ReviewCreate(ReviewBase):
    pass

class Review(ReviewBase):
    id: int
    sentiment: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

class SentimentAnalysisRequest(BaseModel):
    text: str

class SentimentAnalysisResponse(BaseModel):
    text: str
    sentiment: str
    confidence: float

@app.get("/")
async def root():
    return {"message": "Welcome to Product Review Sentiment Analysis API"}

def analyze_text_sentiment(text: str) -> Dict[str, Any]:
    """
    Analyze the sentiment of the given text using rule-based analysis.
    
    Args:
        text: The text to analyze
        
    Returns:
        Dictionary with sentiment analysis results
    """
    if not text or not isinstance(text, str):
        return {
            "sentiment": "neutral",
            "confidence": 0.5
        }
    
    text = text.lower().strip()
    
    # Define sentiment indicators
    positive_words = {
        'good', 'great', 'excellent', 'amazing', 'awesome', 'love', 'loved', 'like', 'liked', 
        'wonderful', 'fantastic', 'perfect', 'best', 'favorite', 'recommend', 'recommended',
        'happy', 'satisfied', 'pleased', 'impressed', 'outstanding', 'superb', 'terrific',
        'brilliant', 'exceptional', 'phenomenal', 'stellar', 'splendid', 'delightful',
        'enjoy', 'enjoyed', 'enjoyable', 'smooth', 'easy', 'efficient', 'effective',
        'fast', 'quick', 'reliable', 'durable', 'quality', 'affordable', 'worth', 'value'
    }
    
    negative_words = {
        'bad', 'terrible', 'awful', 'horrible', 'worst', 'waste', 'wasted', 'wasting',
        'hate', 'hated', 'dislike', 'disliked', 'poor', 'cheap', 'cheaply', 'broke',
        'broken', 'damaged', 'defective', 'faulty', 'useless', 'junk', 'garbage',
        'rubbish', 'disappoint', 'disappointed', 'disappointing', 'disappointment',
        'fail', 'failed', 'failure', 'problem', 'problems', 'issue', 'issues',
        'defect', 'defects', 'return', 'returned', 'refund', 'refunded', 'scam',
        'fake', 'counterfeit', 'fraud', 'fraudulent', 'warn', 'warning', 'beware'
    }
    
    # Count positive and negative words
    words = set(text.split())
    positive_count = len(words.intersection(positive_words))
    negative_count = len(words.intersection(negative_words))
    
    # Check for negation (e.g., "not good")
    negations = {'not', 'no', 'never', 'none', 'nobody', 'nothing', 'neither', 'nor', 'nowhere'}
    for i, word in enumerate(text.split()):
        if word in negations and i < len(text.split()) - 1:
            next_word = text.split()[i + 1]
            if next_word in positive_words:
                positive_count -= 1
                negative_count += 1
            elif next_word in negative_words:
                negative_count -= 1
                positive_count += 1
    
    # Calculate sentiment score (-1 to 1)
    total_words = len(text.split())
    if total_words > 0:
        sentiment_score = (positive_count - negative_count) / total_words
    else:
        sentiment_score = 0
    
    # Determine sentiment and confidence
    if sentiment_score > 0.1:
        sentiment = "positive"
        confidence = min(1.0, 0.5 + abs(sentiment_score))
    elif sentiment_score < -0.1:
        sentiment = "negative"
        confidence = min(1.0, 0.5 + abs(sentiment_score))
    else:
        sentiment = "neutral"
        confidence = 0.5
    
    # Adjust confidence based on text length
    if total_words < 5:  # Very short texts get lower confidence
        confidence = max(0.3, confidence * 0.7)
    
    return {
        "sentiment": sentiment,
        "confidence": round(confidence, 2),
        "positive_words": positive_count,
        "negative_words": negative_count,
        "total_words": total_words
    }

@app.post("/api/analyze", response_model=SentimentAnalysisResponse)
async def analyze_sentiment(request: SentimentAnalysisRequest):
    """
    Analyze the sentiment of a given text
    """
    try:
        if not request.text or not isinstance(request.text, str):
            raise ValueError("Text must be a non-empty string")
            
        logger.info(f"Analyzing sentiment for text: {request.text[:100]}...")
        
        # Analyze sentiment using our improved function
        result = analyze_text_sentiment(request.text)
        
        # Ensure we have the required fields
        result['text'] = request.text
        if 'sentiment' not in result:
            result['sentiment'] = 'neutral'
        if 'confidence' not in result:
            result['confidence'] = 0.5
            
        logger.info(f"Sentiment analysis result: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in analyze_sentiment: {str(e)}", exc_info=True)
        # Return a neutral response with error information
        return {
            "text": request.text if hasattr(request, 'text') else "",
            "sentiment": "error",
            "confidence": 0.0,
            "error": str(e)
        }

@app.post("/api/reviews", response_model=Review, status_code=status.HTTP_201_CREATED)
async def create_review(review: ReviewCreate):
    """
    Create a new review with automatic sentiment analysis
    """
    try:
        logger.info(f"Creating new review for product: {review.product_id}")
        
        # Ensure required fields are present
        if not review.review_text or not isinstance(review.review_text, str):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Review text is required and must be a string"
            )
        
        # Analyze sentiment
        logger.info("Analyzing sentiment...")
        sentiment_result = analyze_text_sentiment(review.review_text)
        logger.info(f"Sentiment analysis result: {sentiment_result}")
        
        # Create review with sentiment analysis
        db_review = {
            'id': len(reviews_db) + 1,
            **review.dict(),
            'sentiment': sentiment_result.get('sentiment', 'neutral'),
            'confidence': float(sentiment_result.get('confidence', 0.5)),
            'created_at': datetime.utcnow(),
            'updated_at': None
        }
        
        # Add to database
        reviews_db.append(db_review)
        logger.info(f"Successfully created review with ID: {db_review['id']}")
        
        return db_review
        
    except HTTPException as he:
        # Re-raise HTTP exceptions
        raise he
    except KeyError as ke:
        error_msg = f"Missing required field: {str(ke)}"
        logger.error(error_msg, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    except Exception as e:
        error_msg = f"Error creating review: {str(e)}"
        logger.error(error_msg, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg
        )

@app.get("/api/reviews", response_model=List[Review])
async def get_reviews(
    skip: int = 0,
    limit: int = 10,
    product_id: Optional[str] = None,
    min_rating: Optional[float] = None,
    max_rating: Optional[float] = None,
    sentiment: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc"
):
    """
    Get reviews with optional filtering and sorting
    
    Args:
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return (for pagination, max 100)
        product_id: Filter by product ID
        min_rating: Minimum rating (1-5)
        max_rating: Maximum rating (1-5)
        sentiment: Filter by sentiment ('positive', 'negative', 'neutral')
        search: Search term to look for in review text and title
        sort_by: Field to sort by (e.g., 'rating', 'created_at', 'helpful_votes')
        sort_order: Sort order ('asc' or 'desc')
    """
    try:
        logger.info(f"Fetching reviews with filters: {locals()}")
        
        # Validate inputs
        if limit > 100:
            limit = 100
        if limit < 1:
            limit = 10
        if skip < 0:
            skip = 0
            
        # Make a copy of reviews to filter
        filtered_reviews = [dict(r) for r in reviews_db]
        
        # Apply filters
        if product_id:
            filtered_reviews = [r for r in filtered_reviews 
                              if r.get('product_id') and str(r['product_id']).lower() == str(product_id).lower()]
        
        if min_rating is not None:
            try:
                min_rating = float(min_rating)
                filtered_reviews = [r for r in filtered_reviews 
                                  if 'rating' in r and r['rating'] is not None 
                                  and float(r['rating']) >= min_rating]
            except (ValueError, TypeError):
                pass  # Ignore invalid min_rating
        
        if max_rating is not None:
            try:
                max_rating = float(max_rating)
                filtered_reviews = [r for r in filtered_reviews 
                                  if 'rating' in r and r['rating'] is not None 
                                  and float(r['rating']) <= max_rating]
            except (ValueError, TypeError):
                pass  # Ignore invalid max_rating
        
        if sentiment and sentiment.lower() in ['positive', 'negative', 'neutral']:
            sentiment = sentiment.lower()
            filtered_reviews = [r for r in filtered_reviews 
                              if r.get('sentiment', '').lower() == sentiment]
        
        # Apply search
        if search:
            search = search.lower()
            filtered_reviews = [
                r for r in filtered_reviews 
                if (isinstance(r.get('review_text'), str) and search in r['review_text'].lower()) or
                   (isinstance(r.get('title'), str) and search in r['title'].lower()) or
                   (isinstance(r.get('product_name'), str) and search in r['product_name'].lower())
            ]
        
        # Apply sorting
        def get_sort_key(review):
            # Handle different field types for sorting
            value = review.get(sort_by)
            if value is None:
                return (0, 0)  # Default value for missing fields
            
            # Handle different field types
            if isinstance(value, (int, float)):
                return (0, value)
            elif isinstance(value, str):
                return (1, value.lower())
            elif isinstance(value, datetime):
                return (2, value.timestamp())
            else:
                return (3, str(value).lower())
        
        # Sort the results
        reverse_sort = sort_order.lower() == 'desc'
        try:
            filtered_reviews.sort(key=get_sort_key, reverse=reverse_sort)
        except Exception as e:
            logger.warning(f"Error sorting by {sort_by}: {str(e)}")
            # Fallback to sorting by ID if the specified field causes issues
            filtered_reviews.sort(key=lambda x: x.get('id', 0), reverse=reverse_sort)
        
        # Apply pagination
        total_reviews = len(filtered_reviews)
        paginated_reviews = filtered_reviews[skip : skip + limit]
        
        # Log the response
        logger.info(f"Returning {len(paginated_reviews)} of {total_reviews} reviews")
        
        return paginated_reviews
        
    except Exception as e:
        error_msg = f"Error fetching reviews: {str(e)}"
        logger.error(error_msg, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg
        )

@app.get("/api/reviews/{product_id}", response_model=List[Review])
async def get_product_reviews(
    product_id: str,
    min_rating: Optional[float] = None,
    max_rating: Optional[float] = None,
    sentiment: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    skip: int = 0,
    limit: int = 10
):
    """
    Get reviews for a specific product with optional filtering and sorting
    
    Args:
        product_id: ID of the product to get reviews for
        min_rating: Minimum rating (1-5)
        max_rating: Maximum rating (1-5)
        sentiment: Filter by sentiment ('positive', 'negative', 'neutral')
        search: Search term to look for in review text and title
        sort_by: Field to sort by (e.g., 'rating', 'created_at', 'helpful_votes')
        sort_order: Sort order ('asc' or 'desc')
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return (for pagination, max 100)
    """
    try:
        logger.info(f"Fetching reviews for product {product_id} with filters: {locals()}")
        
        # Reuse the main get_reviews function with product_id filter
        return await get_reviews(
            product_id=product_id,
            min_rating=min_rating,
            max_rating=max_rating,
            sentiment=sentiment,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
            skip=skip,
            limit=limit
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        error_msg = f"Error fetching product reviews: {str(e)}"
        logger.error(error_msg, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg
        )
    
    return stats

# Add a new endpoint to reload data
@app.post("/api/reload-data", status_code=status.HTTP_200_OK)
async def reload_data():
    """Reload data from CSV files"""
    global reviews_db
    try:
        logger.info("Reloading data from CSV files...")
        reviews_db = load_and_preprocess_data(DATA_DIRECTORY)
        return {
            "status": "success",
            "message": f"Successfully reloaded {len(reviews_db)} reviews",
            "count": len(reviews_db)
        }
    except Exception as e:
        error_msg = f"Error reloading data: {str(e)}"
        logger.error(error_msg)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg
        )

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
