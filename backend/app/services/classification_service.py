from typing import Dict, Any

class ClassificationService:
    HIERARCHY = {
        "VPN": ["vpn", "cisco", "forticlient", "anyconnect", "remote", "token", "tunnel"],
        "Connection": ["connection", "wifi", "ethernet", "internet", "offline", "ping", "dns", "gateway"],
        "IP Address": ["ip", "dhcp", "subnet", "address", "conflict"],
        "Outlook": ["outlook", "email", "mailbox", "pst", "archive", "send", "receive", "inbox"],
        "Login Failure": ["login", "signin", "password", "auth", "credential", "reset", "lock", "mfa", "active directory"],
        "Teams": ["teams", "microsoft teams", "chat", "meeting", "audio", "video", "call"],
        "Laptop": ["laptop", "notebook", "thinkpad", "macbook", "dell", "hp", "charger", "boot"],
        "Battery": ["battery", "charge", "drain", "dying", "power", "unplugged"],
        "Monitor": ["monitor", "screen", "display", "flicker", "resolution", "hdmi"],
        "Printer": ["printer", "print", "paper", "jam", "toner", "ink"]
    }

    DEPARTMENT_MAP = {
        "VPN": "Network Team",
        "Connection": "Network Team",
        "IP Address": "Network Team",
        "Outlook": "Collaboration Team",
        "Login Failure": "IAM Team",
        "Teams": "Collaboration Team",
        "Laptop": "Desktop Support Team",
        "Battery": "Desktop Support Team",
        "Monitor": "Desktop Support Team",
        "Printer": "Desktop Support Team"
    }

    SEVERITY_KEYWORDS = {
        "Critical": ["bsod", "blue screen", "fatal", "outage", "down", "database down", "cannot work", "security breach"],
        "High": ["broken", "unable to connect", "locked out", "urgent", "not working", "fails to start"],
        "Medium": ["slow", "flickering", "warning", "minor error"],
        "Low": ["how to", "question", "install request", "setup", "update"]
    }

    @classmethod
    def classify(cls, title: str, description: str) -> Dict[str, Any]:
        combined = f"{title.lower()} {description.lower()}"
        
        best_category = "General"
        max_score = 0

        for category, keywords in cls.HIERARCHY.items():
            score = 0
            for kw in keywords:
                if kw in combined:
                    score += 1
            if score > max_score:
                max_score = score
                best_category = category

        # Confidence percentage (integer 0-100)
        confidence = 50
        if max_score > 0:
            confidence = min(98, 50 + int(max_score * 8))
        else:
            confidence = 45

        # Classify Severity
        severity = "Medium"
        sev_scores = {}
        for sev, keywords in cls.SEVERITY_KEYWORDS.items():
            sev_scores[sev] = sum(1 for kw in keywords if kw in combined)
        
        max_sev_score = max(sev_scores.values()) if sev_scores else 0
        if max_sev_score > 0:
            severity = [k for k, v in sev_scores.items() if v == max_sev_score][0]

        priority = severity
        if "vip" in combined or "ceo" in combined or "urgent" in combined:
            priority = "Critical"

        department = cls.DEPARTMENT_MAP.get(best_category, "Service Desk")

        return {
            "category": best_category,
            "confidence": confidence,
            "severity": severity,
            "priority": priority,
            "department": department
        }
