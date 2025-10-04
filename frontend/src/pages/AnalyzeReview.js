import React, { useState } from 'react';
import {
  Box,
  Typography,
  TextField,
  Button,
  Paper,
  Card,
  CardContent,
  Grid,
  Chip,
  Divider,
  CircularProgress,
  Alert,
  Snackbar,
} from '@mui/material';
import { Send as SendIcon, Refresh as RefreshIcon } from '@mui/icons-material';

const AnalyzeReview = () => {
  const [reviewText, setReviewText] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [openSnackbar, setOpenSnackbar] = useState(false);

  const analyzeReview = async () => {
    if (!reviewText.trim()) {
      setError('Please enter a review to analyze');
      setOpenSnackbar(true);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // In a real app, uncomment this and replace with your actual API endpoint
      // const response = await axios.post('http://localhost:8000/api/analyze', {
      //   text: reviewText,
      // });
      
      // Mock response for demo purposes
      setTimeout(() => {
        const mockResponse = {
          data: {
            text: reviewText,
            sentiment: getMockSentiment(reviewText),
            confidence: (Math.random() * 0.5 + 0.5).toFixed(2) // Random confidence between 0.5 and 1.0
          }
        };
        setAnalysis(mockResponse.data);
        setLoading(false);
      }, 1000);
    } catch (err) {
      console.error('Error analyzing review:', err);
      setError('Failed to analyze review. Please try again.');
      setOpenSnackbar(true);
      setLoading(false);
    }
  };

  // Simple mock sentiment analysis
  const getMockSentiment = (text) => {
    const positiveWords = ['good', 'great', 'excellent', 'awesome', 'love', 'amazing', 'happy', 'perfect'];
    const negativeWords = ['bad', 'poor', 'terrible', 'awful', 'hate', 'worst', 'disappointed', 'waste'];
    
    const textLower = text.toLowerCase();
    const positiveCount = positiveWords.filter(word => textLower.includes(word)).length;
    const negativeCount = negativeWords.filter(word => textLower.includes(word)).length;
    
    if (positiveCount > negativeCount) return 'positive';
    if (negativeCount > positiveCount) return 'negative';
    return 'neutral';
  };

  const getSentimentColor = (sentiment) => {
    switch (sentiment) {
      case 'positive': return 'success';
      case 'negative': return 'error';
      default: return 'info';
    }
  };

  const resetForm = () => {
    setReviewText('');
    setAnalysis(null);
  };

  const handleCloseSnackbar = () => {
    setOpenSnackbar(false);
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Analyze Review
      </Typography>
      
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Enter Your Review
            </Typography>
            <TextField
              fullWidth
              multiline
              rows={8}
              variant="outlined"
              placeholder="Type or paste your product review here..."
              value={reviewText}
              onChange={(e) => setReviewText(e.target.value)}
              disabled={loading}
              sx={{ mb: 2 }}
            />
            <Box sx={{ display: 'flex', gap: 2 }}>
              <Button
                variant="contained"
                color="primary"
                startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <SendIcon />}
                onClick={analyzeReview}
                disabled={loading || !reviewText.trim()}
              >
                {loading ? 'Analyzing...' : 'Analyze'}
              </Button>
              <Button
                variant="outlined"
                startIcon={<RefreshIcon />}
                onClick={resetForm}
                disabled={loading}
              >
                Reset
              </Button>
            </Box>
          </Paper>
          
          {analysis && (
            <Paper sx={{ p: 3, mt: 3 }}>
              <Typography variant="h6" gutterBottom>
                Analysis Results
              </Typography>
              <Divider sx={{ mb: 2 }} />
              
              <Box sx={{ mb: 3 }}>
                <Typography variant="subtitle2" color="textSecondary" gutterBottom>
                  Review Text
                </Typography>
                <Typography paragraph>{analysis.text}</Typography>
              </Box>
              
              <Grid container spacing={2}>
                <Grid item xs={12} sm={6}>
                  <Card variant="outlined">
                    <CardContent>
                      <Typography color="textSecondary" gutterBottom>
                        Sentiment
                      </Typography>
                      <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                        <Chip
                          label={analysis.sentiment.charAt(0).toUpperCase() + analysis.sentiment.slice(1)}
                          color={getSentimentColor(analysis.sentiment)}
                          variant="outlined"
                          size="small"
                          sx={{ mr: 1 }}
                        />
                        <Typography variant="body2" color="textSecondary">
                          Confidence: {(analysis.confidence * 100).toFixed(0)}%
                        </Typography>
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
                
                <Grid item xs={12} sm={6}>
                  <Card variant="outlined">
                    <CardContent>
                      <Typography color="textSecondary" gutterBottom>
                        Key Aspects
                      </Typography>
                      <Box sx={{ mt: 1 }}>
                        {['Quality', 'Price', 'Delivery', 'Service'].map((aspect) => (
                          <Chip
                            key={aspect}
                            label={`${aspect}: ${getMockSentiment(analysis.text).charAt(0).toUpperCase() + getMockSentiment(analysis.text).slice(1)}`}
                            size="small"
                            sx={{ mr: 1, mb: 1 }}
                            variant="outlined"
                            color={getSentimentColor(getMockSentiment(analysis.text))}
                          />
                        ))}
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
              </Grid>
              
              <Box sx={{ mt: 3 }}>
                <Typography variant="subtitle2" color="textSecondary" gutterBottom>
                  Summary
                </Typography>
                <Typography variant="body2">
                  {analysis.sentiment === 'positive' 
                    ? 'This review expresses a positive sentiment overall.'
                    : analysis.sentiment === 'negative'
                    ? 'This review expresses a negative sentiment overall.'
                    : 'This review is neutral in sentiment.'}
                </Typography>
              </Box>
            </Paper>
          )}
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: '100%' }}>
            <Typography variant="h6" gutterBottom>
              How It Works
            </Typography>
            <Typography paragraph>
              Our sentiment analysis tool helps you understand customer feedback by analyzing the emotional tone of product reviews.
            </Typography>
            
            <Typography variant="subtitle1" sx={{ mt: 3, mb: 1, fontWeight: 'medium' }}>
              Features:
            </Typography>
            <ul>
              <li>Detects positive, negative, and neutral sentiment</li>
              <li>Measures confidence level of the analysis</li>
              <li>Identifies key aspects mentioned in the review</li>
              <li>Provides a summary of the review's sentiment</li>
            </ul>
            
            <Typography variant="subtitle1" sx={{ mt: 3, mb: 1, fontWeight: 'medium' }}>
              Try these example reviews:
            </Typography>
            <Box sx={{ '& > *': { mb: 1, cursor: 'pointer' } }}>
              <Paper 
                onClick={() => setReviewText("I absolutely love this product! It exceeded all my expectations and works perfectly. The quality is outstanding and I would definitely recommend it to others.")}
                sx={{ p: 2, '&:hover': { bgcolor: 'action.hover' } }}
              >
                <Typography variant="body2" fontStyle="italic">"I absolutely love this product! It exceeded all my expectations..."</Typography>
              </Paper>
              <Paper 
                onClick={() => setReviewText("The product is okay but not worth the price. It does the job but I expected better quality for what I paid. The delivery was fast though.")}
                sx={{ p: 2, '&:hover': { bgcolor: 'action.hover' } }}
              >
                <Typography variant="body2" fontStyle="italic">"The product is okay but not worth the price..."</Typography>
              </Paper>
              <Paper 
                onClick={() => setReviewText("Terrible experience. The item broke after one use and customer service was no help. I want a full refund immediately.")}
                sx={{ p: 2, '&:hover': { bgcolor: 'action.hover' } }}
              >
                <Typography variant="body2" fontStyle="italic">"Terrible experience. The item broke after one use..."</Typography>
              </Paper>
            </Box>
          </Paper>
        </Grid>
      </Grid>
      
      <Snackbar
        open={openSnackbar}
        autoHideDuration={6000}
        onClose={handleCloseSnackbar}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert onClose={handleCloseSnackbar} severity="error" sx={{ width: '100%' }}>
          {error}
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default AnalyzeReview;
