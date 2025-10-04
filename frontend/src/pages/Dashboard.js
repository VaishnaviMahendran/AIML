import React, { useState, useEffect } from 'react';
import { 
  Box, 
  Typography, 
  Paper, 
  Grid, 
  Card,
  CardContent,
  LinearProgress
} from '@mui/material';
import { 
  SentimentSatisfiedAlt as PositiveIcon, 
  SentimentNeutral as NeutralIcon, 
  SentimentVeryDissatisfied as NegativeIcon,
  InsertChart as ChartIcon
} from '@mui/icons-material';
import { Doughnut } from 'react-chartjs-2';

const Dashboard = () => {
  const [stats, setStats] = useState({
    total: 0,
    positive: 0,
    neutral: 0,
    negative: 0,
    loading: true
  });

  useEffect(() => {
    const fetchStats = async () => {
      try {
        // In a real app, replace with actual API call
        // const response = await axios.get('/api/reviews/stats');
        // setStats({ ...response.data, loading: false });
        
        // Mock data for now
        setTimeout(() => {
          setStats({
            total: 42,
            positive: 25,
            neutral: 12,
            negative: 5,
            loading: false
          });
        }, 1000);
      } catch (error) {
        console.error('Error fetching stats:', error);
        setStats(prev => ({ ...prev, loading: false }));
      }
    };

    fetchStats();
  }, []);

  const data = {
    labels: ['Positive', 'Neutral', 'Negative'],
    datasets: [
      {
        data: [stats.positive, stats.neutral, stats.negative],
        backgroundColor: [
          'rgba(46, 125, 50, 0.7)',
          'rgba(251, 192, 45, 0.7)',
          'rgba(198, 40, 40, 0.7)',
        ],
        borderColor: [
          'rgba(46, 125, 50, 1)',
          'rgba(251, 192, 45, 1)',
          'rgba(198, 40, 40, 1)',
        ],
        borderWidth: 1,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom',
      },
    },
  };

  const StatCard = ({ title, value, icon, color }) => (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box display="flex" alignItems="center" mb={2}>
          <Box
            sx={{
              backgroundColor: `${color}20`,
              borderRadius: '50%',
              width: 48,
              height: 48,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              marginRight: 2,
              color: color,
            }}
          >
            {icon}
          </Box>
          <Box>
            <Typography variant="h4" component="div">
              {value}
            </Typography>
            <Typography variant="body2" color="textSecondary">
              {title}
            </Typography>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );

  if (stats.loading) {
    return (
      <Box sx={{ width: '100%' }}>
        <LinearProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>
      
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={4}>
          <StatCard
            title="Total Reviews"
            value={stats.total}
            icon={<ChartIcon />}
            color="#1976d2"
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <StatCard
            title="Positive"
            value={stats.positive}
            icon={<PositiveIcon />}
            color="#2e7d32"
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <StatCard
            title="Neutral"
            value={stats.neutral}
            icon={<NeutralIcon />}
            color="#fbc02d"
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <StatCard
            title="Negative"
            value={stats.negative}
            icon={<NegativeIcon />}
            color="#c62828"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: '400px' }}>
            <Typography variant="h6" gutterBottom>
              Sentiment Distribution
            </Typography>
            <Box sx={{ height: 'calc(100% - 40px)', position: 'relative' }}>
              <Doughnut data={data} options={options} />
            </Box>
          </Paper>
        </Grid>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: '400px', overflow: 'auto' }}>
            <Typography variant="h6" gutterBottom>
              Recent Activity
            </Typography>
            <Typography color="textSecondary" variant="body2">
              Recent reviews and activities will appear here.
            </Typography>
            {/* Add recent reviews list here */}
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
