# API Documentation

## Base URL

```
http://localhost:5000
```

## Authentication

Currently, the API does not require authentication. In production, implement JWT or OAuth2.

## Endpoints

### Health Check

#### GET /health

Check if the API and Elasticsearch are healthy.

**Response:**
```json
{
  "status": "healthy",
  "elasticsearch": "connected"
}
```

**Status Codes:**
- `200` - Healthy
- `500` - Unhealthy

---

### Search

#### POST /api/search

Perform a semantic search across customer data.

**Request Body:**
```json
{
  "query": "laptop",
  "customer_id": "cust_001"
}
```

**Parameters:**
- `query` (string, required) - Search query
- `customer_id` (string, optional) - Filter by customer ID

**Response:**
```json
{
  "query": "laptop",
  "total_hits": 5,
  "results": [
    {
      "customer_id": "cust_001",
      "customer_name": "John Doe",
      "email": "john@example.com",
      "order_details": "Purchased laptop and accessories",
      "order_status": "delivered",
      "satisfaction_score": 4.5
    }
  ]
}
```

**Status Codes:**
- `200` - Success
- `400` - Bad request (missing query)
- `500` - Server error

---

### Customer Profile

#### GET /api/customer/{customer_id}

Get customer profile information.

**Parameters:**
- `customer_id` (string, required) - Customer ID

**Response:**
```json
{
  "customer_id": "cust_001",
  "customer_name": "John Doe",
  "email": "john@example.com",
  "phone": "555-0001",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-15T00:00:00Z"
}
```

**Status Codes:**
- `200` - Success
- `404` - Customer not found
- `500` - Server error

---

### Customer Orders

#### GET /api/orders/{customer_id}

Get all orders for a customer.

**Parameters:**
- `customer_id` (string, required) - Customer ID

**Query Parameters:**
- `limit` (integer, optional) - Number of orders to return (default: 50)
- `offset` (integer, optional) - Pagination offset (default: 0)

**Response:**
```json
{
  "customer_id": "cust_001",
  "total_orders": 3,
  "orders": [
    {
      "order_id": "ord_001",
      "order_date": "2024-01-15T00:00:00Z",
      "order_details": "Purchased laptop and accessories",
      "order_status": "delivered",
      "total_amount": 1299.99
    }
  ]
}
```

**Status Codes:**
- `200` - Success
- `404` - Customer not found
- `500` - Server error

---

### Recommendations

#### POST /api/recommendations

Get AI-powered recommendations for a customer.

**Request Body:**
```json
{
  "customer_id": "cust_001",
  "type": "products"
}
```

**Parameters:**
- `customer_id` (string, required) - Customer ID
- `type` (string, optional) - Recommendation type: "products", "solutions", "articles" (default: "products")

**Response:**
```json
{
  "customer_id": "cust_001",
  "type": "products",
  "recommendations": [
    {
      "id": "rec_1",
      "title": "Recommended Product",
      "description": "Based on purchase history",
      "score": 0.95
    }
  ]
}
```

**Status Codes:**
- `200` - Success
- `400` - Bad request (missing customer_id)
- `500` - Server error

---

### Metrics

#### GET /api/metrics

Get support metrics and KPIs.

**Response:**
```json
{
  "total_tickets": 150,
  "avg_resolution_time": 240,
  "customer_satisfaction": 85.5,
  "active_agents": 12
}
```

**Status Codes:**
- `200` - Success
- `500` - Server error

---

## Error Handling

All errors return a JSON response with an error message:

```json
{
  "error": "Error message describing what went wrong"
}
```

### Common Error Codes

- `400` - Bad Request (invalid parameters)
- `404` - Not Found (resource doesn't exist)
- `500` - Internal Server Error

---

## Rate Limiting

Currently, no rate limiting is implemented. In production, implement rate limiting to prevent abuse.

---

## Pagination

For endpoints that return lists, use pagination parameters:

```
GET /api/orders/cust_001?limit=20&offset=0
```

---

## Sorting

Supported sort parameters:

```
GET /api/orders/cust_001?sort=order_date&order=desc
```

- `sort` - Field to sort by
- `order` - Sort order: "asc" or "desc"

---

## Filtering

Filter results using query parameters:

```
GET /api/search?query=laptop&status=delivered
```

---

## Response Format

All responses are in JSON format with appropriate HTTP status codes.

### Success Response
```json
{
  "data": {},
  "status": "success"
}
```

### Error Response
```json
{
  "error": "Error message",
  "status": "error"
}
```

---

## Examples

### Search for Customer Data

```bash
curl -X POST http://localhost:5000/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "laptop issue",
    "customer_id": "cust_001"
  }'
```

### Get Customer Profile

```bash
curl http://localhost:5000/api/customer/cust_001
```

### Get Customer Orders

```bash
curl http://localhost:5000/api/orders/cust_001?limit=10
```

### Get Recommendations

```bash
curl -X POST http://localhost:5000/api/recommendations \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "cust_001",
    "type": "products"
  }'
```

### Get Metrics

```bash
curl http://localhost:5000/api/metrics
```

---

## Webhooks

Webhooks can be configured to receive real-time notifications for events:

- New support ticket created
- Customer interaction recorded
- Recommendation generated
- Metric threshold exceeded

To set up webhooks, contact the development team.

---

## SDK/Client Libraries

### Python

```python
import requests

api_url = "http://localhost:5000"

# Search
response = requests.post(f"{api_url}/api/search", json={
    "query": "laptop",
    "customer_id": "cust_001"
})
results = response.json()

# Get customer
response = requests.get(f"{api_url}/api/customer/cust_001")
customer = response.json()

# Get recommendations
response = requests.post(f"{api_url}/api/recommendations", json={
    "customer_id": "cust_001",
    "type": "products"
})
recommendations = response.json()
```

### JavaScript

```javascript
const API_URL = "http://localhost:5000";

// Search
async function search(query, customerId) {
  const response = await fetch(`${API_URL}/api/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, customer_id: customerId })
  });
  return response.json();
}

// Get customer
async function getCustomer(customerId) {
  const response = await fetch(`${API_URL}/api/customer/${customerId}`);
  return response.json();
}

// Get recommendations
async function getRecommendations(customerId, type = "products") {
  const response = await fetch(`${API_URL}/api/recommendations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ customer_id: customerId, type })
  });
  return response.json();
}
```

---

## Versioning

API version is specified in the URL path:

```
/api/v1/search
/api/v2/search
```

Current version: v1 (default)

---

## Support

For API support, contact: api-support@example.com
