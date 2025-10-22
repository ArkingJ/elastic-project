import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RecommendationEngine:
    def __init__(self):
        self.product_similarity_matrix = None
        self.customer_product_matrix = None
        self.products_df = None
        self.customers_df = None
        self.tfidf_vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
        
    def train_from_data(self, products_data, customer_interactions_data):
        try:
            self.products_df = pd.DataFrame(products_data)
            self.customers_df = pd.DataFrame(customer_interactions_data)
            
            if 'product_description' in self.products_df.columns:
                product_descriptions = self.products_df['product_description'].fillna('')
                tfidf_matrix = self.tfidf_vectorizer.fit_transform(product_descriptions)
                self.product_similarity_matrix = cosine_similarity(tfidf_matrix)
            
            logger.info("Recommendation model trained successfully.")
        except Exception as e:
            logger.error(f"Error training recommendation model: {str(e)}")
    
    def get_product_recommendations(self, customer_id, product_id, n_recommendations=5):
        try:
            if self.product_similarity_matrix is None:
                logger.warning("Model not trained. Returning empty recommendations.")
                return []
            
            if product_id not in self.products_df.index.values:
                logger.warning(f"Product {product_id} not found.")
                return []
            
            product_idx = self.products_df[self.products_df['product_id'] == product_id].index[0]
            similarities = self.product_similarity_matrix[product_idx]
            
            similar_indices = np.argsort(similarities)[::-1][1:n_recommendations+1]
            
            recommendations = []
            for idx in similar_indices:
                product = self.products_df.iloc[idx]
                recommendations.append({
                    'product_id': product.get('product_id'),
                    'product_name': product.get('product_name'),
                    'category': product.get('category'),
                    'price': product.get('price'),
                    'similarity_score': float(similarities[idx])
                })
            
            return recommendations
        except Exception as e:
            logger.error(f"Error getting product recommendations: {str(e)}")
            return []
    
    def get_solution_recommendations(self, customer_query, n_recommendations=5):
        try:
            if self.products_df is None or 'product_description' not in self.products_df.columns:
                logger.warning("Products data not available.")
                return []
            
            query_vector = self.tfidf_vectorizer.transform([customer_query])
            product_vectors = self.tfidf_vectorizer.transform(
                self.products_df['product_description'].fillna('')
            )
            
            similarities = cosine_similarity(query_vector, product_vectors)[0]
            
            top_indices = np.argsort(similarities)[::-1][:n_recommendations]
            
            recommendations = []
            for idx in top_indices:
                if similarities[idx] > 0:
                    product = self.products_df.iloc[idx]
                    recommendations.append({
                        'product_id': product.get('product_id'),
                        'product_name': product.get('product_name'),
                        'category': product.get('category'),
                        'relevance_score': float(similarities[idx]),
                        'reason': 'Matches your query'
                    })
            
            return recommendations
        except Exception as e:
            logger.error(f"Error getting solution recommendations: {str(e)}")
            return []
    
    def get_personalized_recommendations(self, customer_id, n_recommendations=5):
        try:
            if self.customers_df is None or self.products_df is None:
                logger.warning("Customer or product data not available.")
                return []
            
            customer_data = self.customers_df[self.customers_df['customer_id'] == customer_id]
            
            if customer_data.empty:
                logger.warning(f"Customer {customer_id} not found.")
                return []
            
            purchased_categories = customer_data.get('purchased_categories', [])
            
            recommendations = []
            for idx, product in self.products_df.iterrows():
                if product.get('category') in purchased_categories:
                    recommendations.append({
                        'product_id': product.get('product_id'),
                        'product_name': product.get('product_name'),
                        'category': product.get('category'),
                        'price': product.get('price'),
                        'personalization_score': 0.8
                    })
            
            return recommendations[:n_recommendations]
        except Exception as e:
            logger.error(f"Error getting personalized recommendations: {str(e)}")
            return []

class SentimentAnalyzer:
    def __init__(self):
        self.model = None
    
    def analyze_sentiment(self, text):
        try:
            positive_words = ['good', 'great', 'excellent', 'amazing', 'love', 'perfect']
            negative_words = ['bad', 'terrible', 'awful', 'hate', 'poor', 'worst']
            
            text_lower = text.lower()
            
            positive_count = sum(1 for word in positive_words if word in text_lower)
            negative_count = sum(1 for word in negative_words if word in text_lower)
            
            if positive_count > negative_count:
                return {'sentiment': 'positive', 'score': 0.8}
            elif negative_count > positive_count:
                return {'sentiment': 'negative', 'score': 0.2}
            else:
                return {'sentiment': 'neutral', 'score': 0.5}
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {str(e)}")
            return {'sentiment': 'unknown', 'score': 0.5}

class IntentClassifier:
    def __init__(self):
        self.intents = {
            'product_inquiry': ['what is', 'tell me about', 'product', 'features'],
            'order_status': ['where is', 'track', 'status', 'delivery', 'order'],
            'return_refund': ['return', 'refund', 'exchange', 'money back'],
            'technical_support': ['not working', 'broken', 'error', 'issue', 'problem'],
            'billing': ['charge', 'payment', 'invoice', 'bill', 'price']
        }
    
    def classify_intent(self, query):
        try:
            query_lower = query.lower()
            scores = {}
            
            for intent, keywords in self.intents.items():
                score = sum(1 for keyword in keywords if keyword in query_lower)
                scores[intent] = score
            
            if max(scores.values()) == 0:
                return {'intent': 'general_inquiry', 'confidence': 0.5}
            
            top_intent = max(scores, key=scores.get)
            confidence = scores[top_intent] / len(self.intents[top_intent])
            
            return {'intent': top_intent, 'confidence': min(confidence, 1.0)}
        except Exception as e:
            logger.error(f"Error classifying intent: {str(e)}")
            return {'intent': 'unknown', 'confidence': 0.0}
