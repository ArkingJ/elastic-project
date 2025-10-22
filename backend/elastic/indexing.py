import os
import json
from elasticsearch import Elasticsearch
from dotenv import load_dotenv
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

es_host = os.getenv('ELASTICSEARCH_HOST', 'localhost')
es_port = int(os.getenv('ELASTICSEARCH_PORT', 9200))
es_user = os.getenv('ELASTICSEARCH_USER', 'elastic')
es_password = os.getenv('ELASTICSEARCH_PASSWORD', 'changeme')

es = Elasticsearch(
    hosts=[{'host': es_host, 'port': es_port, 'scheme': 'http'}],
    basic_auth=(es_user, es_password) if es_user and es_password else None
)

def load_mappings(filename):
    with open(filename, 'r') as f:
        return json.load(f)

def create_index(index_name, mappings):
    try:
        if es.indices.exists(index=index_name):
            logger.info(f"Index '{index_name}' already exists. Skipping creation.")
            return
        
        es.indices.create(index=index_name, body=mappings)
        logger.info(f"Index '{index_name}' created successfully.")
    except Exception as e:
        logger.error(f"Error creating index '{index_name}': {str(e)}")

def initialize_indices():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    mappings_file = os.path.join(script_dir, 'mappings.json')
    
    if not os.path.exists(mappings_file):
        logger.error(f"Mappings file not found: {mappings_file}")
        return
    
    mappings = load_mappings(mappings_file)
    
    indices = ['support_data', 'customers', 'orders', 'products', 'interactions', 'tickets']
    
    for index_name in indices:
        create_index(index_name, mappings)
    
    logger.info("All indices initialized successfully.")

def sample_data_ingestion():
    sample_documents = [
        {
            'customer_id': 'cust_001',
            'customer_name': 'John Doe',
            'email': 'john@example.com',
            'phone': '555-0001',
            'order_id': 'ord_001',
            'order_date': '2024-01-15',
            'order_details': 'Purchased laptop and accessories',
            'order_status': 'delivered',
            'product_name': 'Gaming Laptop',
            'product_category': 'Electronics',
            'interaction_history': 'Customer inquired about warranty and shipping',
            'sentiment': 'positive',
            'satisfaction_score': 4.5
        },
        {
            'customer_id': 'cust_002',
            'customer_name': 'Jane Smith',
            'email': 'jane@example.com',
            'phone': '555-0002',
            'order_id': 'ord_002',
            'order_date': '2024-01-20',
            'order_details': 'Purchased office supplies',
            'order_status': 'processing',
            'product_name': 'Office Chair',
            'product_category': 'Furniture',
            'interaction_history': 'Customer asked about delivery date',
            'sentiment': 'neutral',
            'satisfaction_score': 3.5
        }
    ]
    
    try:
        for doc in sample_documents:
            es.index(index='support_data', document=doc)
        logger.info("Sample data ingested successfully.")
    except Exception as e:
        logger.error(f"Error ingesting sample data: {str(e)}")

if __name__ == '__main__':
    try:
        logger.info("Connecting to Elasticsearch...")
        es.info()
        logger.info("Connected to Elasticsearch successfully.")
        
        initialize_indices()
        sample_data_ingestion()
        
    except Exception as e:
        logger.error(f"Failed to initialize indices: {str(e)}")
