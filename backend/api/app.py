import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from elasticsearch import Elasticsearch
import logging

load_dotenv()

app = Flask(__name__)
CORS(app)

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

@app.route('/health', methods=['GET'])
def health_check():
    try:
        es.info()
        return jsonify({
            'status': 'healthy',
            'elasticsearch': 'connected'
        }), 200
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500

@app.route('/api/search', methods=['POST'])
def search():
    try:
        data = request.get_json()
        query = data.get('query', '')
        customer_id = data.get('customer_id')
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        search_body = {
            'query': {
                'multi_match': {
                    'query': query,
                    'fields': ['customer_name', 'order_details', 'product_info', 'interaction_history'],
                    'fuzziness': 'AUTO'
                }
            },
            'size': 20
        }
        
        if customer_id:
            search_body['query'] = {
                'bool': {
                    'must': search_body['query'],
                    'filter': {
                        'term': {'customer_id': customer_id}
                    }
                }
            }
        
        results = es.search(index='support_data', body=search_body)
        
        hits = [hit['_source'] for hit in results['hits']['hits']]
        
        return jsonify({
            'query': query,
            'total_hits': results['hits']['total']['value'],
            'results': hits
        }), 200
        
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/customer/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    try:
        result = es.search(
            index='customers',
            body={
                'query': {
                    'term': {'customer_id': customer_id}
                }
            }
        )
        
        if result['hits']['total']['value'] == 0:
            return jsonify({'error': 'Customer not found'}), 404
        
        customer = result['hits']['hits'][0]['_source']
        return jsonify(customer), 200
        
    except Exception as e:
        logger.error(f"Get customer error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<customer_id>', methods=['GET'])
def get_customer_orders(customer_id):
    try:
        result = es.search(
            index='orders',
            body={
                'query': {
                    'term': {'customer_id': customer_id}
                },
                'sort': [{'order_date': {'order': 'desc'}}],
                'size': 50
            }
        )
        
        orders = [hit['_source'] for hit in result['hits']['hits']]
        
        return jsonify({
            'customer_id': customer_id,
            'total_orders': result['hits']['total']['value'],
            'orders': orders
        }), 200
        
    except Exception as e:
        logger.error(f"Get orders error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    try:
        data = request.get_json()
        customer_id = data.get('customer_id')
        query_type = data.get('type', 'products')
        
        if not customer_id:
            return jsonify({'error': 'Customer ID is required'}), 400
        
        recommendations = {
            'customer_id': customer_id,
            'type': query_type,
            'recommendations': [
                {
                    'id': 'rec_1',
                    'title': 'Recommended Product',
                    'description': 'Based on purchase history',
                    'score': 0.95
                }
            ]
        }
        
        return jsonify(recommendations), 200
        
    except Exception as e:
        logger.error(f"Recommendations error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    try:
        metrics = {
            'total_tickets': 0,
            'avg_resolution_time': 0,
            'customer_satisfaction': 0,
            'active_agents': 0
        }
        
        return jsonify(metrics), 200
        
    except Exception as e:
        logger.error(f"Metrics error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(
        host=os.getenv('API_HOST', '0.0.0.0'),
        port=int(os.getenv('API_PORT', 5000)),
        debug=os.getenv('API_ENV') == 'development'
    )
