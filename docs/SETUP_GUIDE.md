# Setup Guide - Elastic-Powered Customer Support Intelligence

## Prerequisites

Before you begin, ensure you have the following installed:

- Docker and Docker Compose (v20.10+)
- Python 3.9+
- Node.js 16+
- Git
- A Fivetran account
- A Google BigQuery or Snowflake account
- An Elasticsearch cluster (or use the Docker setup provided)

## Local Development Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd elastic-support-intelligence
```

### 2. Environment Configuration

Create a `.env` file in the root directory:

```env
# Elasticsearch
ELASTICSEARCH_HOST=localhost
ELASTICSEARCH_PORT=9200
ELASTICSEARCH_USER=elastic
ELASTICSEARCH_PASSWORD=changeme

# Backend API
API_HOST=0.0.0.0
API_PORT=5000
API_ENV=development

# Data Warehouse
BQ_PROJECT_ID=your-gcp-project-id
BQ_DATASET_ID=support_intelligence
SNOWFLAKE_ACCOUNT=your-snowflake-account
SNOWFLAKE_USER=your-snowflake-user
SNOWFLAKE_PASSWORD=your-snowflake-password
SNOWFLAKE_DATABASE=support_intelligence

# Fivetran
FIVETRAN_API_KEY=your-fivetran-api-key
FIVETRAN_API_SECRET=your-fivetran-api-secret

# Frontend
REACT_APP_API_URL=http://localhost:5000
```

### 3. Start Services with Docker Compose

```bash
docker-compose up -d
```

This will start:
- Elasticsearch on `http://localhost:9200`
- Kibana on `http://localhost:5601`
- Backend API on `http://localhost:5000`
- Frontend on `http://localhost:3000`

### 4. Initialize Elasticsearch Indices

```bash
cd backend/elastic
python indexing.py
```

### 5. Backend Setup (Manual)

If not using Docker:

```bash
cd backend/api
pip install -r requirements.txt
python app.py
```

### 6. Frontend Setup (Manual)

If not using Docker:

```bash
cd frontend
npm install
npm start
```

## Fivetran Configuration

### Step 1: Create Fivetran Project

1. Log in to [Fivetran](https://fivetran.com)
2. Create a new project
3. Set up your data warehouse connection

### Step 2: Configure Data Warehouse Connection

#### For Google BigQuery:
1. Create a GCP service account
2. Generate a JSON key
3. In Fivetran, select BigQuery as destination
4. Upload the service account JSON key
5. Select your project and dataset

#### For Snowflake:
1. Create a Snowflake user with appropriate permissions
2. In Fivetran, select Snowflake as destination
3. Enter your account, user, and password
4. Select your database and schema

### Step 3: Add Data Source Connectors

For each data source (Shopify, Salesforce, HubSpot, etc.):

1. Click "Add Connector"
2. Select the connector type
3. Enter authentication credentials
4. Configure which tables to sync
5. Set sync schedule (recommended: every 2-6 hours)
6. Start the initial sync

### Step 4: Data Transformation

Create a transformation layer to unify data from different sources:

```sql
-- Example: Unified Customer Table
CREATE TABLE support_intelligence.unified_customers AS
SELECT
  customer_id,
  customer_name,
  email,
  phone,
  source,
  created_at,
  updated_at
FROM (
  SELECT
    CAST(id AS STRING) as customer_id,
    CONCAT(first_name, ' ', last_name) as customer_name,
    email,
    phone,
    'shopify' as source,
    created_at,
    updated_at
  FROM shopify_customers
  
  UNION ALL
  
  SELECT
    CAST(Id AS STRING) as customer_id,
    CONCAT(FirstName, ' ', LastName) as customer_name,
    Email,
    Phone,
    'salesforce' as source,
    CreatedDate,
    LastModifiedDate
  FROM salesforce_contact
);
```

## Elasticsearch Configuration

### 1. Create Indices

The indices are automatically created when you run `indexing.py`. They include:

- `support_data` - Consolidated customer support data
- `customers` - Customer profiles
- `orders` - Order information
- `products` - Product catalog
- `interactions` - Customer interactions
- `tickets` - Support tickets

### 2. Index Data from Data Warehouse

Create a script to periodically sync data from your data warehouse to Elasticsearch:

```python
from elasticsearch import Elasticsearch
from google.cloud import bigquery

es = Elasticsearch(['localhost:9200'])
bq_client = bigquery.Client()

query = """
SELECT * FROM `project.dataset.unified_customers`
"""

results = bq_client.query(query).result()

for row in results:
    es.index(index='customers', document=dict(row))
```

## Kibana Dashboard Setup

### 1. Access Kibana

Navigate to `http://localhost:5601`

### 2. Create Index Pattern

1. Go to Stack Management > Index Patterns
2. Click "Create index pattern"
3. Enter `support_data*` as the pattern
4. Select `created_at` as the time field
5. Click "Create index pattern"

### 3. Create Dashboards

#### Support Metrics Dashboard

1. Go to Analytics > Dashboards
2. Click "Create dashboard"
3. Add visualizations:
   - Total tickets (metric)
   - Average resolution time (gauge)
   - Customer satisfaction (metric)
   - Tickets by status (pie chart)
   - Tickets over time (line chart)

#### Customer Insights Dashboard

1. Create a new dashboard
2. Add visualizations:
   - Top customers by order value (table)
   - Customer satisfaction by segment (bar chart)
   - Interaction trends (line chart)
   - Product performance (bar chart)

## API Testing

### Health Check

```bash
curl http://localhost:5000/health
```

### Search API

```bash
curl -X POST http://localhost:5000/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "laptop",
    "customer_id": "cust_001"
  }'
```

### Get Customer

```bash
curl http://localhost:5000/api/customer/cust_001
```

### Get Orders

```bash
curl http://localhost:5000/api/orders/cust_001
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

## Frontend Access

Once the frontend is running, access it at `http://localhost:3000`

### Features:
- **Search Interface** - Search across all customer data
- **Customer Profile** - View customer details and order history
- **Analytics Dashboard** - Monitor support metrics
- **Recommendations** - AI-powered product and solution recommendations

## Troubleshooting

### Elasticsearch Connection Issues

```bash
# Check if Elasticsearch is running
curl http://localhost:9200

# Check cluster health
curl http://localhost:9200/_cluster/health
```

### Backend API Issues

```bash
# Check if API is running
curl http://localhost:5000/health

# View logs
docker logs support-api
```

### Frontend Issues

```bash
# Clear npm cache
npm cache clean --force

# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install

# Check if frontend is running
curl http://localhost:3000
```

### Fivetran Sync Issues

1. Check Fivetran dashboard for error messages
2. Verify credentials are correct
3. Check data warehouse connection
4. Review API rate limits
5. Check network connectivity

## Production Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment instructions.

## Next Steps

1. Configure your data sources in Fivetran
2. Set up data transformations
3. Create Kibana dashboards
4. Train ML models with your data
5. Deploy to production

## Support

For issues or questions:
- Check the [API Documentation](API_DOCUMENTATION.md)
- Review [Architecture Guide](ARCHITECTURE.md)
- Check logs in Docker containers
- Consult Fivetran documentation
- Review Elasticsearch documentation
