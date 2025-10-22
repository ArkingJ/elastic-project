import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { User, Mail, Phone, ShoppingCart, Loader } from 'lucide-react';
import api from '../services/api';
import './CustomerProfile.css';

function CustomerProfile() {
  const { id } = useParams();
  const [customer, setCustomer] = useState(null);
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchCustomerData();
  }, [id]);

  const fetchCustomerData = async () => {
    setLoading(true);
    setError(null);

    try {
      const [customerRes, ordersRes] = await Promise.all([
        api.get(`/api/customer/${id}`),
        api.get(`/api/orders/${id}`)
      ]);

      setCustomer(customerRes.data);
      setOrders(ordersRes.data.orders || []);
    } catch (err) {
      setError('Failed to load customer data');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <Loader className="spinner" size={40} />
        <p>Loading customer profile...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-container">
        <p>{error}</p>
      </div>
    );
  }

  return (
    <div className="customer-profile">
      {customer && (
        <>
          <div className="profile-header">
            <div className="profile-avatar">
              <User size={40} />
            </div>
            <div className="profile-info">
              <h1>{customer.customer_name}</h1>
              <div className="contact-info">
                {customer.email && (
                  <div className="info-item">
                    <Mail size={16} />
                    <span>{customer.email}</span>
                  </div>
                )}
                {customer.phone && (
                  <div className="info-item">
                    <Phone size={16} />
                    <span>{customer.phone}</span>
                  </div>
                )}
              </div>
            </div>
          </div>

          <div className="profile-content">
            <section className="orders-section">
              <h2>
                <ShoppingCart size={20} />
                Order History ({orders.length})
              </h2>
              {orders.length > 0 ? (
                <div className="orders-list">
                  {orders.map((order, index) => (
                    <div key={index} className="order-card">
                      <div className="order-header">
                        <h3>{order.order_id}</h3>
                        <span className={`status ${order.order_status}`}>
                          {order.order_status}
                        </span>
                      </div>
                      <p className="order-date">
                        {new Date(order.order_date).toLocaleDateString()}
                      </p>
                      <p className="order-details">{order.order_details}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="no-data">No orders found</p>
              )}
            </section>
          </div>
        </>
      )}
    </div>
  );
}

export default CustomerProfile;
