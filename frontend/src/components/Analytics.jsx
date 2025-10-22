import React, { useState, useEffect } from 'react';
import { BarChart3, TrendingUp, Users, Clock, Loader } from 'lucide-react';
import api from '../services/api';
import './Analytics.css';

function Analytics() {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchMetrics();
  }, []);

  const fetchMetrics = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await api.get('/api/metrics');
      setMetrics(response.data);
    } catch (err) {
      setError('Failed to load metrics');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <Loader className="spinner" size={40} />
        <p>Loading analytics...</p>
      </div>
    );
  }

  return (
    <div className="analytics-page">
      <h1>Support Analytics Dashboard</h1>

      {error && <div className="error-message">{error}</div>}

      {metrics && (
        <div className="metrics-grid">
          <div className="metric-card">
            <div className="metric-icon">
              <BarChart3 size={24} />
            </div>
            <div className="metric-content">
              <h3>Total Tickets</h3>
              <p className="metric-value">{metrics.total_tickets || 0}</p>
            </div>
          </div>

          <div className="metric-card">
            <div className="metric-icon">
              <Clock size={24} />
            </div>
            <div className="metric-content">
              <h3>Avg Resolution Time</h3>
              <p className="metric-value">
                {metrics.avg_resolution_time || 0} min
              </p>
            </div>
          </div>

          <div className="metric-card">
            <div className="metric-icon">
              <TrendingUp size={24} />
            </div>
            <div className="metric-content">
              <h3>Customer Satisfaction</h3>
              <p className="metric-value">
                {(metrics.customer_satisfaction || 0).toFixed(1)}%
              </p>
            </div>
          </div>

          <div className="metric-card">
            <div className="metric-icon">
              <Users size={24} />
            </div>
            <div className="metric-content">
              <h3>Active Agents</h3>
              <p className="metric-value">{metrics.active_agents || 0}</p>
            </div>
          </div>
        </div>
      )}

      <div className="dashboard-section">
        <h2>Real-Time Monitoring</h2>
        <p>Kibana dashboards will be embedded here for real-time metrics visualization.</p>
      </div>
    </div>
  );
}

export default Analytics;
