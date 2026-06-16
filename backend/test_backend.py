import asyncio
import os
import sys
import unittest

# Ensure the root of the backend directory is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.safety import safety_filter
from app.services.recommender import recommender_engine
from app.services.vector_store import vector_store
from app.services.ai import ai_service
from app.services.document_parser import document_parser

class TestMedGPTServices(unittest.TestCase):
    def test_emergency_interception(self):
        # Severe chest pain (Emergency)
        is_emergency, guidance = safety_filter.check_emergency("Help, I have severe chest pain and pressure!")
        self.assertTrue(is_emergency)
        self.assertIn("CRITICAL EMERGENCY WARNING", guidance)
        
        # Casual query (Not emergency)
        is_emergency, guidance = safety_filter.check_emergency("Hi, what is Python?")
        self.assertFalse(is_emergency)

    def test_domain_routing(self):
        # General query
        domain = ai_service.route_domain("Hello, how are you today?")
        self.assertEqual(domain, "general")
        
        # Programming query
        domain = ai_service.route_domain("Write a quicksort function in python")
        self.assertEqual(domain, "programming")
        
        # Medical query
        domain = ai_service.route_domain("What are the treatments for malaria?")
        self.assertEqual(domain, "medical")
        
        # Educational query
        domain = ai_service.route_domain("Explain the structure of an atom")
        self.assertEqual(domain, "education")

    def test_local_rag_search(self):
        # Malaria is one of our seed diseases
        results = vector_store.search_kb("What is malaria and its symptoms?", top_k=1)
        self.assertGreater(len(results), 0)
        self.assertEqual(results[0]["name"], "Malaria")
        self.assertIn("medications", results[0])
        
    def test_recommender(self):
        # Malaria matched -> should recommend Infectious Disease Specialist
        kb_items = [{"name": "Malaria", "specialist": "Infectious Disease Specialist", "score": 0.5, "history": "Ronald Ross discovered the malaria parasite transmission."}]
        rec = recommender_engine.recommend_specialist("I have malaria symptoms", kb_items)
        self.assertEqual(rec["suggested_specialists"][0], "Infectious Disease Specialist")
        self.assertGreater(len(rec["historical_context"]), 0)

    def test_intelligent_fallback_length(self):
        # Single line check
        resp_single = ai_service._generate_intelligent_fallback("How are you? 1 line", "general", [], None)
        self.assertEqual(resp_single.strip(), "Hello! How can I assist you today?")
        
        # Double line check
        resp_double = ai_service._generate_intelligent_fallback("How are you? two sentences", "general", [], None)
        self.assertIn("\n", resp_double)

if __name__ == "__main__":
    unittest.main()
