import React from 'react';
import { Drawer, List, ListItem, ListItemIcon, ListItemText, Divider } from '@mui/material';
import DashboardIcon from '@mui/icons-material/Dashboard';
import TextSnippetIcon from '@mui/icons-material/TextSnippet';
import { useNavigate, useLocation } from 'react-router-dom';
import { styled } from '@mui/material/styles';

const drawerWidth = 240;

const StyledDrawer = styled(Drawer)(({ theme }) => ({
  width: drawerWidth,
  flexShrink: 0,
  '& .MuiDrawer-paper': {
    width: drawerWidth,
    boxSizing: 'border-box',
    marginTop: '64px',
    background: 'linear-gradient(180deg, rgba(124,58,237,0.15), rgba(59,130,246,0.08))',
    borderRight: '1px solid rgba(255,255,255,0.08)'
  },
}));

const Navigation = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    { text: 'Dashboard', icon: <DashboardIcon />, path: '/' },
    { text: 'Analyze Review', icon: <TextSnippetIcon />, path: '/analyze' },
  ];

  return (
    <StyledDrawer variant="permanent">
      <Divider />
      <List>
        {menuItems.map((item, index) => (
          <ListItem
            button
            key={item.text}
            onClick={() => navigate(item.path)}
            selected={location.pathname === item.path}
            sx={{
              borderRadius: 2,
              mx: 1,
              my: 0.5,
              color: 'text.secondary',
              '& .MuiListItemIcon-root': {
                color: 'text.secondary'
              },
              '&.Mui-selected': {
                background: 'linear-gradient(90deg, rgba(124,58,237,0.25), rgba(59,130,246,0.20))',
                color: 'text.primary',
                '& .MuiListItemIcon-root': { color: 'text.primary' },
              },
              '&:hover': {
                backgroundColor: 'rgba(255,255,255,0.06)',
              },
            }}
          >
            <ListItemIcon sx={{ color: 'inherit' }}>{item.icon}</ListItemIcon>
            <ListItemText primary={item.text} />
          </ListItem>
        ))}
      </List>
    </StyledDrawer>
  );
};

export default Navigation;
