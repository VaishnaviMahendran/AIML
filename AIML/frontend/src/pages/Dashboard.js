import React, { useState, useEffect, useRef } from 'react';
import { 
  Box, 
  Typography, 
  Paper, 
  Grid,
  Card as MuiCard,
  CardContent,
} from '@mui/material';
import { 
  SentimentSatisfiedAlt as PositiveIcon, 
  SentimentNeutral as NeutralIcon, 
  SentimentVeryDissatisfied as NegativeIcon,
  InsertChart as ChartIcon
} from '@mui/icons-material';
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js';
import { Doughnut } from 'react-chartjs-2';

// Register ChartJS components
ChartJS.register(ArcElement, Tooltip, Legend);

const Dashboard = () => {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);
  const [stats, setStats] = useState({
    total: 0,
    positive: 0,
    neutral: 0,
    negative: 0,
    loading: true
  });

  // Cleanup chart on unmount
  useEffect(() => {
    return () => {
      if (chartInstance.current) {
        chartInstance.current.destroy();
        chartInstance.current = null;
      }
    };
  }, []);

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
    
    // Call the fetchStats function
    fetchStats();
  }, []);

  const chartData = {
    labels: ['Positive', 'Neutral', 'Negative'],
    datasets: [
      {
        data: [stats.positive, stats.neutral, stats.negative],
        backgroundColor: [
          'rgba(75, 192, 192, 0.6)',
          'rgba(255, 206, 86, 0.6)',
          'rgba(255, 99, 132, 0.6)',
        ],
        borderColor: [
          'rgba(75, 192, 192, 1)',
          'rgba(255, 206, 86, 1)',
          'rgba(255, 99, 132, 1)',
        ],
        borderWidth: 1,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom',
      },
    },
  };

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
            color="#7C3AED"
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <StatCard
            title="Positive"
            value={stats.positive}
            icon={<PositiveIcon />}
            color="#10B981"
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <StatCard
            title="Neutral"
            value={stats.neutral}
            icon={<NeutralIcon />}
            color="#3B82F6"
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <StatCard
            title="Negative"
            value={stats.negative}
            icon={<NegativeIcon />}
            color="#EF4444"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: '400px', boxShadow: '0 20px 40px rgba(124,58,237,0.15)' }}>
            <Typography variant="h6" gutterBottom>
              Sentiment Distribution
            </Typography>
            <Box sx={{ height: 'calc(100% - 40px)', position: 'relative' }}>
              <Doughnut 
                data={chartData} 
                options={chartOptions}
                ref={(element) => {
                  if (element && !chartInstance.current) {
                    chartInstance.current = element;
                  }
                }}
              />
            </Box>
          </Paper>
        </Grid>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: '400px', overflow: 'auto', boxShadow: '0 20px 40px rgba(59,130,246,0.15)' }}>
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

// StatCard component for displaying statistics
const StatCard = ({ title, value, icon, color }) => (
  <MuiCard sx={{
    height: '100%',
    borderLeft: `4px solid ${color}`,
    background: 'linear-gradient(180deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02))',
    border: '1px solid rgba(255,255,255,0.06)',
    boxShadow: '0 12px 30px rgba(0,0,0,0.25)'
  }}>
    <CardContent>
      <Box display="flex" alignItems="center" mb={1}>
        <Box sx={{ color, mr: 1 }}>{icon}</Box>
        <Typography color="textSecondary" variant="subtitle2">
          {title}
        </Typography>
      </Box>
      <Typography variant="h4" component="div">
        {value}
      </Typography>
    </CardContent>
  </MuiCard>
);

export default Dashboard;
