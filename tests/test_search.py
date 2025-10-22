import unittest
import json
from elasticsearch import Elasticsearch
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend', 'api'))

class TestSearchFunctionality(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.es = Elasticsearch(['localhost:9200'])
        
        # Create test index
        test_mapping = {
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0
            },
            "mappings": {
                "properties": {
                    "customer_id": {"type": "keyword"},
                    "customer_name": {"type": "text"},
                    "email": {"type": "keyword"},
                    "order_details": {"type": "text"},
                    "satisfaction_score": {"type": "float"}
                }
            }
        }
        
        if cls.es.indices.exists(index="test_support_data"):
            cls.es.indices.delete(index="test_support_data")
        
        cls.es.indices.create(index="test_support_data", body=test_mapping)
        
        # Index test data
        test_docs = [
            {
                "customer_id": "test_001",
                "customer_name": "Test Customer",
                "email": "test@example.com",
                "order_details": "Purchased laptop",
                "satisfaction_score": 4.5
            },
            {
                "customer_id": "test_002",
                "customer_name": "Another Customer",
                "email": "another@example.com",
                "order_details": "Purchased phone",
                "satisfaction_score": 3.5
            }
        ]
        
        for doc in test_docs:
            cls.es.index(index="test_support_data", document=doc)
        
        cls.es.indices.refresh(index="test_support_data")
    
    @classmethod
    def tearDownClass(cls):
        if cls.es.indices.exists(index="test_support_data"):
            cls.es.indices.delete(index="test_support_data")
    
    def test_search_by_query(self):
        result = self.es.search(
            index="test_support_data",
            body={
                "query": {
                    "multi_match": {
                        "query": "laptop",
                        "fields": ["order_details"]
                    }
                }
            }
        )
        
        self.assertEqual(result['hits']['total']['value'], 1)
        self.assertEqual(result['hits']['hits'][0]['_source']['customer_name'], 'Test Customer')
    
    def test_search_by_customer_id(self):
        result = self.es.search(
            index="test_support_data",
            body={
                "query": {
                    "term": {"customer_id": "test_001"}
                }
            }
        )
        
        self.assertEqual(result['hits']['total']['value'], 1)
        self.assertEqual(result['hits']['hits'][0]['_source']['customer_id'], 'test_001')
    
    def test_search_no_results(self):
        result = self.es.search(
            index="test_support_data",
            body={
                "query": {
                    "multi_match": {
                        "query": "nonexistent",
                        "fields": ["order_details"]
                    }
                }
            }
        )
        
        self.assertEqual(result['hits']['total']['value'], 0)
    
    def test_aggregation(self):
        result = self.es.search(
            index="test_support_data",
            body={
                "aggs": {
                    "avg_satisfaction": {
                        "avg": {"field": "satisfaction_score"}
                    }
                }
            }
        )
        
        self.assertIn('aggregations', result)
        self.assertGreater(result['aggregations']['avg_satisfaction']['value'], 0)

if __name__ == '__main__':
    unittest.main()
