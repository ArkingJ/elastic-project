# Fivetran Connector Configurations

This directory contains configuration templates for Fivetran connectors that integrate various e-commerce and CRM data sources into your data warehouse.

## Supported Data Sources

### E-Commerce Platforms

#### Shopify
- **File:** `shopify_config.json`
- **Data Tables:** Products, Orders, Customers, Transactions
- **Sync Frequency:** Recommended: Every 6 hours
- **Setup:**
  1. Create a Shopify API key and password
  2. Configure the connector with your Shopify store URL
  3. Select tables to sync
  4. Map to your data warehouse

#### WooCommerce
- **File:** `woocommerce_config.json`
- **Data Tables:** Products, Orders, Customers, Reviews
- **Sync Frequency:** Recommended: Every 12 hours
- **Setup:**
  1. Generate WooCommerce REST API credentials
  2. Configure the connector with your store URL
  3. Select tables to sync
  4. Map to your data warehouse

#### Magento
- **File:** `magento_config.json`
- **Data Tables:** Products, Orders, Customers, Attributes
- **Sync Frequency:** Recommended: Every 12 hours
- **Setup:**
  1. Create Magento API credentials
  2. Configure the connector with your Magento instance
  3. Select tables to sync
  4. Map to your data warehouse

### CRM Systems

#### Salesforce
- **File:** `salesforce_config.json`
- **Data Tables:** Accounts, Contacts, Opportunities, Cases
- **Sync Frequency:** Recommended: Every 4 hours
- **Setup:**
  1. Create a Salesforce connected app
  2. Generate OAuth credentials
  3. Configure the connector with your Salesforce instance
  4. Select tables to sync
  5. Map to your data warehouse

#### HubSpot
- **File:** `hubspot_config.json`
- **Data Tables:** Contacts, Companies, Deals, Tickets
- **Sync Frequency:** Recommended: Every 2 hours
- **Setup:**
  1. Generate HubSpot API key
  2. Configure the connector with your API key
  3. Select tables to sync
  4. Map to your data warehouse

## Configuration Steps

### 1. Create Fivetran Account
- Go to [Fivetran](https://fivetran.com)
- Sign up for an account
- Create a new project

### 2. Set Up Data Warehouse Connection
- Choose your data warehouse (BigQuery, Snowflake, etc.)
- Configure connection credentials
- Test the connection

### 3. Create Connectors
- For each data source, create a new connector
- Use the configuration templates provided
- Configure authentication credentials
- Select tables and columns to sync
- Set sync schedule

### 4. Data Transformation
- Use Fivetran's transformation features or dbt
- Create unified schema for support data
- Map source fields to target schema

### 5. Monitor Syncs
- Check sync status in Fivetran dashboard
- Monitor data quality
- Set up alerts for failed syncs

## Data Warehouse Schema

### Unified Support Data Schema

```sql
-- Customers Table
CREATE TABLE customers (
  customer_id STRING PRIMARY KEY,
  customer_name STRING,
  email STRING,
  phone STRING,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);

-- Orders Table
CREATE TABLE orders (
  order_id STRING PRIMARY KEY,
  customer_id STRING,
  order_date TIMESTAMP,
  order_status STRING,
  total_amount FLOAT,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);

-- Products Table
CREATE TABLE products (
  product_id STRING PRIMARY KEY,
  product_name STRING,
  category STRING,
  price FLOAT,
  description STRING,
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);

-- Interactions Table
CREATE TABLE interactions (
  interaction_id STRING PRIMARY KEY,
  customer_id STRING,
  interaction_type STRING,
  interaction_date TIMESTAMP,
  content TEXT,
  sentiment STRING,
  created_at TIMESTAMP
);

-- Support Tickets Table
CREATE TABLE tickets (
  ticket_id STRING PRIMARY KEY,
  customer_id STRING,
  agent_id STRING,
  status STRING,
  priority STRING,
  created_at TIMESTAMP,
  resolved_at TIMESTAMP,
  resolution_time_minutes INT,
  satisfaction_score FLOAT
);
```

## API Keys and Credentials

### Shopify
- API Key: Available in Shopify Admin > Apps and sales channels > App and sales channel settings
- API Password: Generated when creating a private app
- Store URL: `https://your-store.myshopify.com`

### WooCommerce
- Consumer Key: Generated in WooCommerce settings
- Consumer Secret: Generated in WooCommerce settings
- Store URL: Your WordPress site URL

### Salesforce
- Client ID: From connected app
- Client Secret: From connected app
- Instance URL: Your Salesforce instance URL

### HubSpot
- API Key: From HubSpot account settings
- Account ID: Your HubSpot account ID

## Troubleshooting

### Common Issues

**Sync Failed**
- Check credentials are correct
- Verify API key has required permissions
- Check data warehouse connection
- Review Fivetran logs for specific errors

**Missing Data**
- Verify source tables are selected
- Check sync schedule
- Review data transformation logic
- Check for API rate limits

**Performance Issues**
- Reduce sync frequency if possible
- Select only required columns
- Optimize data warehouse queries
- Check network connectivity

## Support

For Fivetran support:
- Documentation: https://fivetran.com/docs
- Support: https://support.fivetran.com
- Community: https://community.fivetran.com
