import React, { useState } from 'react';
import { Search, Loader, AlertCircle } from 'lucide-react';
import api from '../services/api';
import RecommendationPanel from './RecommendationPanel';
import './SearchInterface.css';

function SearchInterface({ onCustomerSelect, selectedCustomer }) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedResult, setSelectedResult] = useState(null);

  const handleSearch = async (e) => {
    e.preventDefault();
    
    if (!query.trim()) {
      setError('Please enter a search query');
      return;
    }

    setLoading(true);
    setError(null);
    setResults([]);

    try {
      const response = await api.post('/api/search', {
        query: query,
        customer_id: selectedCustomer?.customer_id
      });

      setResults(response.data.results || []);
      
      if (response.data.results.length === 0) {
        setError('No results found');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Search failed. Please try again.');
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectResult = (result) => {
    setSelectedResult(result);
    if (result.customer_id) {
      onCustomerSelect(result);
    }
  };

  return (
    <div className="search-interface">
      <div className="search-container">
        <h1>Customer Support Intelligence</h1>
        
        <form onSubmit={handleSearch} className="search-form">
          <div className="search-input-wrapper">
            <Search className="search-icon" size={20} />
            <input
              type="text"
              placeholder="Search customer data, orders, products, or interactions..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="search-input"
            />
            <button type="submit" className="search-button" disabled={loading}>
              {loading ? <Loader className="spinner" size={20} /> : 'Search'}
            </button>
          </div>
        </form>

        {error && (
          <div className="error-message">
            <AlertCircle size={18} />
            <span>{error}</span>
          </div>
        )}

        <div className="results-container">
          <div className="results-list">
            <h2>Results ({results.length})</h2>
            {results.length > 0 ? (
              <div className="results">
                {results.map((result, index) => (
                  <div
                    key={index}
                    className={`result-item ${selectedResult === result ? 'selected' : ''}`}
                    onClick={() => handleSelectResult(result)}
                  >
                    <div className="result-header">
                      <h3>{result.customer_name || result.product_name || 'Unknown'}</h3>
                      <span className="result-type">
                        {result.order_id ? 'Order' : result.product_id ? 'Product' : 'Customer'}
                      </span>
                    </div>
                    <p className="result-details">
                      {result.order_details || result.product_info || result.interaction_history}
                    </p>
                    <div className="result-meta">
                      {result.order_status && <span className="badge">{result.order_status}</span>}
                      {result.sentiment && <span className="badge sentiment">{result.sentiment}</span>}
                      {result.satisfaction_score && (
                        <span className="badge score">Score: {result.satisfaction_score}</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="no-results">
                {!loading && !error && <p>Enter a search query to get started</p>}
              </div>
            )}
          </div>

          {selectedResult && (
            <RecommendationPanel 
              result={selectedResult}
              customerId={selectedResult.customer_id}
            />
          )}
        </div>
      </div>
    </div>
  );
}

export default SearchInterface;
