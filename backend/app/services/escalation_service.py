from typing import Dict, Any

class EscalationService:
    ENGINEERS = {
        "Network Team": "Alex Rivera (Network Specialist)",
        "Collaboration Team": "Sarah Jenkins (Collaboration Lead)",
        "IAM Team": "Elena Rostova (Identity Access Manager)",
        "Desktop Support Team": "Marcus Chen (Desktop Diagnostics Support)"
    }

    @classmethod
    def process(cls, category: str, confidence: float, department: str) -> Dict[str, Any]:
        """
        Determines escalation path (confidence < 80%) and sets ticket statuses.
        """
        needs_escalation = confidence < 80
        assigned_engineer = None
        status = "Resolved"

        if needs_escalation:
            status = "Escalated"
            assigned_engineer = cls.ENGINEERS.get(department, "Generic Support Specialist")
            print(f"[ESCALATION] Escalating to {assigned_engineer} in {department} (Confidence: {confidence}%).")
        else:
            print(f"[AUTO-RESOLVE] Ticket auto-resolved with high confidence ({confidence}%).")

        return {
            "needs_escalation": needs_escalation,
            "status": status,
            "assigned_engineer": assigned_engineer
        }
