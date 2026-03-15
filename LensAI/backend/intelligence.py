import os
import random
import requests
from bs4 import BeautifulSoup
from transformers import pipeline
import torch

class SentimentAnalyzer:
    def __init__(self):
        # Using a lightweight sentiment model for speed
        # 'distilbert-base-uncased-finetuned-sst-2-english' is good for fast inference
        print("Initializing Sentiment Analysis Engine...")
        self.analyzer = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

    def analyze(self, text_list):
        if not text_list:
            return 0.5
        
        results = self.analyzer(text_list)
        scores = []
        for res in results:
            # Convert to 0-1 scale (Positive = closer to 1, Negative = closer to 0)
            score = res['score']
            if res['label'] == 'NEGATIVE':
                score = 1 - score
            scores.append(score)
        
        return sum(scores) / len(scores)

class SpecHarvester:
    """Simulates/Performs collection of market technical data"""
    def harvest_competitors(self, product_name, category):
        # In a real system, this would use SerpApi or similar
        # For this architected demo, we simulate the 'Market Signals'
        competitors = {
            "mobile": ["iPhone 15", "Samsung S24", "Pixel 8"],
            "bag": ["Samsonite", "American Tourister", "Herschel"],
            "electronics": ["Sony WH-1000XM5", "Bose QC45", "Apple AirPods Max"]
        }
        
        selected = competitors.get(category.lower(), ["Generic Brand A", "Generic Brand B"])
        return selected

class TrendSeeker:
    """Interface for Google Trends or search demand simulation"""
    def get_demand_score(self, keywords):
        # Simulation of demand score 0-100
        # In production, this calls a Google Trends scraper or API
        return random.randint(40, 95)

class LaunchLensIntelligence:
    def __init__(self):
        self.sentiment_engine = SentimentAnalyzer()
        self.harvester = SpecHarvester()
        self.trends = TrendSeeker()

    def get_market_intelligence(self, product_name, category):
        """Assembles all market signals"""
        print(f"Gathering intelligence for {product_name}...")
        
        # 1. Competitor Analysis
        competitors = self.harvester.harvest_competitors(product_name, category)
        competition_level = len(competitors) / 10.0 # Normalized 0-1
        
        # 2. Sentiment from Mock Social Comments
        # In real life, we'd scrape Twitter/Reddit
        mock_comments = [
            f"I can't wait for {product_name}!",
            "Finally a new product in this category.",
            "I hope it's not too expensive.",
            "Looks like a copy of existing brands.",
            "The design is revolutionary"
        ]
        sentiment_score = self.sentiment_engine.analyze(mock_comments)
        
        # 3. Search Demand
        demand_score = self.trends.get_demand_score([product_name, category])
        
        return {
            "sentiment": sentiment_score,
            "demand": demand_score,
            "competition": competition_level,
            "competitors": competitors
        }

if __name__ == "__main__":
    # Test run
    intel = LaunchLensIntelligence()
    results = intel.get_market_intelligence("HyperVision VR", "electronics")
    print("\n--- Market Intelligence Snapshot ---")
    print(results)
