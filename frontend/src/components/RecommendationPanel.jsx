import React, { useState, useEffect } from 'react';
import { Lightbulb, Loader } from 'lucide-react';
import api from '../services/api';
import './RecommendationPanel.css';

function RecommendationPanel({ result, customerId }) {
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (customerId) {
      fetchRecommendations();
    }
  }, [customerId]);

  const fetchRecommendations = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await api.post('/api/recommendations', {
        customer_id: customerId,
        type: 'products'
      });

      setRecommendations(response.data.recommendations || []);
    } catch (err) {
      setError('Failed to fetch recommendations');
      console.error('Recommendations error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="recommendation-panel">
      <div className="panel-header">
        <Lightbulb size={20} />
        <h2>AI-Powered Recommendations</h2>
      </div>

      {loading && (
        <div className="loading">
          <Loader className="spinner" size={24} />
          <p>Generating recommendations...</p>
        </div>
      )}

      {error && (
        <div className="error">
          <p>{error}</p>
        </div>
      )}

      {!loading && recommendations.length > 0 && (
        <div className="recommendations-list">
          {recommendations.map((rec, index) => (
            <div key={index} className="recommendation-item">
              <div className="rec-header">
                <h3>{rec.title}</h3>
                <span className="score">{(rec.score * 100).toFixed(0)}%</span>
              </div>
              <p className="rec-description">{rec.description}</p>
              <button className="action-button">View Details</button>
            </div>
          ))}
        </div>
      )}

      {!loading && recommendations.length === 0 && !error && (
        <div className="no-recommendations">
          <p>No recommendations available at this time</p>
        </div>
      )}
    </div>
  );
}

export default RecommendationPanel;
