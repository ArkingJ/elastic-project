import React from 'react';
import { Link } from 'react-router-dom';
import { Search, BarChart3, Home } from 'lucide-react';
import './Navigation.css';

function Navigation() {
  return (
    <nav className="navigation">
      <div className="nav-container">
        <Link to="/" className="nav-logo">
          <span className="logo-icon">⚡</span>
          Support Intelligence
        </Link>
        <ul className="nav-menu">
          <li className="nav-item">
            <Link to="/" className="nav-link">
              <Search size={18} />
              Search
            </Link>
          </li>
          <li className="nav-item">
            <Link to="/analytics" className="nav-link">
              <BarChart3 size={18} />
              Analytics
            </Link>
          </li>
        </ul>
      </div>
    </nav>
  );
}

export default Navigation;
