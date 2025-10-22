import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend', 'ml'))

from recommendation_model import RecommendationEngine, SentimentAnalyzer, IntentClassifier

class TestRecommendationEngine(unittest.TestCase):
    
    def setUp(self):
        self.engine = RecommendationEngine()
        
        # Sample data
        self.products = [
            {
                'product_id': 'prod_001',
                'product_name': 'Gaming Laptop',
                'category': 'Electronics',
                'price': 1299.99,
                'product_description': 'High-performance gaming laptop with RTX graphics'
            },
            {
                'product_id': 'prod_002',
                'product_name': 'Office Chair',
                'category': 'Furniture',
                'price': 299.99,
                'product_description': 'Ergonomic office chair for comfortable seating'
            }
        ]
        
        self.customers = [
            {
                'customer_id': 'cust_001',
                'purchased_categories': ['Electronics', 'Accessories']
            }
        ]
        
        self.engine.train_from_data(self.products, self.customers)
    
    def test_engine_initialization(self):
        self.assertIsNotNone(self.engine)
        self.assertIsNotNone(self.engine.tfidf_vectorizer)
    
    def test_model_training(self):
        self.assertIsNotNone(self.engine.products_df)
        self.assertIsNotNone(self.engine.customers_df)
        self.assertEqual(len(self.engine.products_df), 2)
    
    def test_product_recommendations(self):
        recs = self.engine.get_product_recommendations('cust_001', 'prod_001', n_recommendations=1)
        self.assertIsInstance(recs, list)
        self.assertGreater(len(recs), 0)
    
    def test_solution_recommendations(self):
        recs = self.engine.get_solution_recommendations('gaming laptop', n_recommendations=1)
        self.assertIsInstance(recs, list)
    
    def test_personalized_recommendations(self):
        recs = self.engine.get_personalized_recommendations('cust_001', n_recommendations=1)
        self.assertIsInstance(recs, list)

class TestSentimentAnalyzer(unittest.TestCase):
    
    def setUp(self):
        self.analyzer = SentimentAnalyzer()
    
    def test_positive_sentiment(self):
        result = self.analyzer.analyze_sentiment('This product is amazing and I love it')
        self.assertEqual(result['sentiment'], 'positive')
        self.assertGreater(result['score'], 0.5)
    
    def test_negative_sentiment(self):
        result = self.analyzer.analyze_sentiment('This is terrible and awful')
        self.assertEqual(result['sentiment'], 'negative')
        self.assertLess(result['score'], 0.5)
    
    def test_neutral_sentiment(self):
        result = self.analyzer.analyze_sentiment('This is a product')
        self.assertEqual(result['sentiment'], 'neutral')

class TestIntentClassifier(unittest.TestCase):
    
    def setUp(self):
        self.classifier = IntentClassifier()
    
    def test_product_inquiry_intent(self):
        result = self.classifier.classify_intent('What are the features of this product?')
        self.assertEqual(result['intent'], 'product_inquiry')
        self.assertGreater(result['confidence'], 0)
    
    def test_order_status_intent(self):
        result = self.classifier.classify_intent('Where is my order?')
        self.assertEqual(result['intent'], 'order_status')
        self.assertGreater(result['confidence'], 0)
    
    def test_return_refund_intent(self):
        result = self.classifier.classify_intent('I want to return this item')
        self.assertEqual(result['intent'], 'return_refund')
        self.assertGreater(result['confidence'], 0)
    
    def test_technical_support_intent(self):
        result = self.classifier.classify_intent('The product is not working')
        self.assertEqual(result['intent'], 'technical_support')
        self.assertGreater(result['confidence'], 0)

if __name__ == '__main__':
    unittest.main()
