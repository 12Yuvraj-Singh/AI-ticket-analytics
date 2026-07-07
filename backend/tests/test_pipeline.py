import unittest
import sys
import os

# Adjust path to import backend modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.log_service import LogService
from app.services.nlp_service import NLPService
from app.services.classification_service import ClassificationService
from app.services.embedding_service import EmbeddingService
from app.services.rag_service import RAGService
from app.services.escalation_service import EscalationService

class TestTicketPipeline(unittest.TestCase):
    def test_log_service(self):
        nginx_log = "2026/07/06 21:05:01 [error] 1234#0: *123 upstream timed out while connecting to upstream"
        parsed = LogService.parse_log(nginx_log)
        self.assertEqual(parsed["log_type"], "Nginx Log")
        self.assertEqual(parsed["severity"], "ERROR")
        self.assertTrue(len(parsed["errors"]) > 0)
        
    def test_nlp_cleaning_and_entities(self):
        noisy_text = "I have a vnp conectin error code 500 on my windos 11 laptop"
        cleaned = NLPService.clean_text(noisy_text)
        self.assertIn("vpn connecting", cleaned)
        self.assertIn("windows 11", cleaned)

        entities = NLPService.extract_entities(cleaned)
        self.assertEqual(entities["operating_system"], "Windows 11")
        self.assertEqual(entities["device"], "Laptop")
        self.assertEqual(entities["application"], "Vpn")
        self.assertEqual(entities["error_code"], "500")

    def test_classification_engine(self):
        title = "VPN connection failed"
        desc = "Cisco AnyConnect gives timeout trying to resolve server name"
        res = ClassificationService.classify(title, desc)
        self.assertEqual(res["category"], "VPN")
        self.assertTrue(res["confidence"] >= 70) # out of 100 now

    def test_embeddings_similarity(self):
        text1 = "VPN connection timeout errors on Cisco client"
        text2 = "AnyConnect VPN server timeout issue encountered"
        text3 = "Reset user password for Outlook mailbox"
        
        sim1 = EmbeddingService.calculate_similarity(text1, text2)
        sim2 = EmbeddingService.calculate_similarity(text1, text3)
        self.assertTrue(sim1 > sim2)

    def test_escalation_rules(self):
        # Confidence >= 80 should not escalate
        esc1 = EscalationService.process("VPN", 85, "Network Team")
        self.assertFalse(esc1["needs_escalation"])
        self.assertEqual(esc1["status"], "Resolved")

        # Confidence < 80 should escalate
        esc2 = EscalationService.process("VPN", 72, "Network Team")
        self.assertTrue(esc2["needs_escalation"])
        self.assertEqual(esc2["status"], "Escalated")
        self.assertEqual(esc2["assigned_engineer"], "Alex Rivera (Network Specialist)")

if __name__ == "__main__":
    unittest.main()
