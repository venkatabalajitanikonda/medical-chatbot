import unittest
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.ai import ai_service

class TestIntentRouting(unittest.TestCase):
    def test_intent_classification(self):
        # 1. Greeting
        self.assertEqual(ai_service.classify_intent_local("Hi", []), "greeting")
        self.assertEqual(ai_service.classify_intent_local("Good Morning", []), "greeting")

        # 2. General Knowledge
        self.assertEqual(ai_service.classify_intent_local("What is Python?", []), "general_knowledge")
        self.assertEqual(ai_service.classify_intent_local("quicksort function", []), "general_knowledge")

        # 3. Medicine Info
        self.assertEqual(ai_service.classify_intent_local("Pain killer tablet", []), "medicine_info")
        self.assertEqual(ai_service.classify_intent_local("uses of paracetamol", []), "medicine_info")
        self.assertEqual(ai_service.classify_intent_local("What is Ibuprofen?", []), "medicine_info")

        # 4. Symptom Query
        self.assertEqual(ai_service.classify_intent_local("I have fever and body pain", []), "symptom_query")
        self.assertEqual(ai_service.classify_intent_local("cough and sore throat", []), "symptom_query")

        # 5. Disease Info
        self.assertEqual(ai_service.classify_intent_local("What is diabetes?", []), "disease_info")
        self.assertEqual(ai_service.classify_intent_local("explain migraine", []), "disease_info")

        # 6. Emergency
        self.assertEqual(ai_service.classify_intent_local("Chest pain and breathing difficulty", []), "emergency")
        self.assertEqual(ai_service.classify_intent_local("severe bleeding", []), "emergency")

        # 7. Follow-up
        history = [
            {"role": "user", "content": "What is paracetamol?"},
            {"role": "assistant", "content": "Paracetamol is an analgesic."}
        ]
        self.assertEqual(ai_service.classify_intent_local("Can children take this?", history), "follow_up")
        self.assertEqual(ai_service.classify_intent_local("What are the side effects?", history), "follow_up")

    def test_pipeline_responses_local(self):
        # Test 1: Medicine Info Pipeline (should not diagnose, should suggest generic drugs and ask questions)
        text_med, domain_med, _ = ai_service.generate_response("Pain killer tablet", [], "test_sess")
        self.assertEqual(domain_med, "medical")
        self.assertIn("Analgesics", text_med)
        self.assertIn("Paracetamol", text_med)
        self.assertIn("Ibuprofen", text_med)
        self.assertIn("What type of pain do you have?", text_med)
        # Verify it DOES NOT diagnose COVID-19 or Migraine
        self.assertNotIn("COVID-19", text_med)
        self.assertNotIn("Migraine (Confidence: High)", text_med)

        # Test 2: Symptom Query Pipeline (should suggest conditions with "possible causes only" disclaimer)
        text_sym, domain_sym, rec_sym = ai_service.generate_response("I have malaria symptoms like fever and chills", [], "test_sess")
        self.assertEqual(domain_sym, "medical")
        self.assertIn("Potential Diagnosis", text_sym)
        self.assertIn("Possible causes only. This is not a confirmed diagnosis.", text_sym)
        self.assertIn("Malaria", text_sym)
        self.assertTrue(any("Infectious Disease Specialist" in spec for spec in rec_sym["suggested_specialists"]))

        # Test 3: Disease Info Pipeline (should give disease description structure)
        text_dis, domain_dis, _ = ai_service.generate_response("What is diabetes?", [], "test_sess")
        self.assertEqual(domain_dis, "medical")
        self.assertIn("Profile: Diabetes Mellitus", text_dis)
        self.assertIn("Definition & Overview", text_dis)
        self.assertIn("Treatment Guidelines", text_dis)
        self.assertNotIn("Potential Diagnosis", text_dis)

        # Test 4: Emergency Pipeline (should show critical warnings first)
        text_emerg, domain_emerg, _ = ai_service.generate_response("I have crushing chest pain and breathing issues", [], "test_sess")
        self.assertEqual(domain_emerg, "medical")
        self.assertIn("Seek urgent medical attention immediately", text_emerg)
        self.assertIn("Contact emergency services", text_emerg)

if __name__ == "__main__":
    unittest.main()
