import random
from typing import Dict, Any

class EscalationService:
    ENGINEERS = [
        "Alex Rivera (Network Specialist)",
        "Sarah Jenkins (Windows/SysAdmin)",
        "Marcus Chen (Hardware Diagnostics)",
        "Elena Rostova (Access & Identity Management)"
    ]

    @classmethod
    def process_escalation(cls, category: str, confidence: float) -> Dict[str, Any]:
        """
        Determines if escalation is required (confidence < 0.80) and assigns an engineer.
        """
        needs_escalation = confidence < 0.80
        
        assigned_engineer = None
        status = "Resolved"

        if needs_escalation:
            status = "Escalated"
            # Route to engineer based on category, otherwise random
            if category == "Network":
                assigned_engineer = cls.ENGINEERS[0]
            elif category == "Hardware" or "BSOD" in category:
                assigned_engineer = cls.ENGINEERS[2]
            elif "Login" in category or "MFA" in category:
                assigned_engineer = cls.ENGINEERS[3]
            else:
                assigned_engineer = random.choice(cls.ENGINEERS)
                
            print(f"[ESCALATION NOTIFICATION] Ticket escalated to {assigned_engineer} due to confidence ({confidence}) < 80%.")
        else:
            print(f"[RESOLUTION NOTIFICATION] Ticket auto-resolved successfully with confidence ({confidence}) >= 80%.")

        return {
            "needs_escalation": needs_escalation,
            "status": status,
            "assigned_engineer": assigned_engineer
        }
