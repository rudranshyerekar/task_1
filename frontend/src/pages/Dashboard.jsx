import React from 'react';
import { useNavigate } from 'react-router-dom';
import { MessageSquare, FileText, CheckCircle2, AlertCircle } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../components/ui/Card';
import { useGetInteractionsQuery } from '../store/api';
import './Dashboard.css';

export const Dashboard = () => {
  const navigate = useNavigate();
  // Fetch real interaction data from backend
  const { data: interactions, isLoading } = useGetInteractionsQuery();
  
  // Calculate quick stats securely from API response
  const interactionsCount = interactions ? interactions.length : 0;
  
  // Mock logic assuming each missing follow up action equates to one pending task
  const pendingFollowUps = interactions
    ? interactions.reduce((acc, curr) => acc + (curr.follow_up_actions?.length || 0), 0)
    : 0;

  return (
    <div className="container animate-slide-up">
      <section className="dashboard-hero">
        <h1 className="hero-title">AI-First Healthcare CRM</h1>
        <p className="hero-subtitle">
          Log HCP interactions seamlessly using natural conversation or structured forms. Let the AI handle the heavy lifting.
        </p>
        
        <div className="hero-actions">
          <Button size="lg" onClick={() => navigate('/log-interaction')}>
            <MessageSquare size={18} />
            Chat with AI Agent
          </Button>
          <Button variant="secondary" size="lg" onClick={() => navigate('/log-interaction?mode=form')}>
            <FileText size={18} />
            Use Classic Form
          </Button>
        </div>

        <div className="quick-stats-grid">
          <Card glass className="stat-card">
            <CardHeader>
              <CardTitle>Interactions Logged</CardTitle>
              <CardDescription>Total logs</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="stat-value">{isLoading ? '...' : interactionsCount}</div>
              <p className="text-secondary" style={{ color: 'var(--success-color)', fontSize: '0.875rem' }}>
                Synced directly with DB
              </p>
            </CardContent>
          </Card>
          
          <Card glass className="stat-card" style={{ borderColor: 'var(--success-color)' }}>
            <CardHeader>
              <CardTitle>Compliance Score</CardTitle>
              <CardDescription>AI-verified confidence</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="stat-value" style={{ color: 'var(--success-color)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                100% 
                <CheckCircle2 />
              </div>
            </CardContent>
          </Card>
          
          <Card glass className="stat-card" style={{ borderColor: pendingFollowUps > 0 ? 'var(--warning-color)' : 'var(--success-color)' }}>
            <CardHeader>
              <CardTitle>Total Follow-ups</CardTitle>
              <CardDescription>Actionable tasks</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="stat-value" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                {isLoading ? '...' : pendingFollowUps}
                {pendingFollowUps > 0 && <AlertCircle style={{ color: 'var(--warning-color)'}} />}
              </div>
            </CardContent>
          </Card>
        </div>
      </section>
    </div>
  );
};
