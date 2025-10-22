import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import SearchInterface from './components/SearchInterface';
import CustomerProfile from './components/CustomerProfile';
import Analytics from './components/Analytics';
import Navigation from './components/Navigation';
import './App.css';

function App() {
  const [selectedCustomer, setSelectedCustomer] = useState(null);

  return (
    <Router>
      <div className="app">
        <Navigation />
        <main className="main-content">
          <Routes>
            <Route 
              path="/" 
              element={
                <SearchInterface 
                  onCustomerSelect={setSelectedCustomer}
                  selectedCustomer={selectedCustomer}
                />
              } 
            />
            <Route 
              path="/customer/:id" 
              element={<CustomerProfile />} 
            />
            <Route 
              path="/analytics" 
              element={<Analytics />} 
            />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
