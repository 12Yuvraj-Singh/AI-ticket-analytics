from typing import Dict, Any

class Classifier:
    # Classification hierarchy and associated keywords
    HIERARCHY = {
        "Hardware": {
            "Laptop": ["laptop", "notebook", "thinkpad", "macbook", "dell", "hp", "charger", "boot", "slow"],
            "Battery": ["battery", "charge", "drain", "dying", "power", "unplugged", "overheat"],
            "Monitor": ["monitor", "screen", "display", "flicker", "resolution", "hdmi", "dual", "projector"],
            "Printer": ["printer", "print", "paper", "jam", "toner", "ink", "offline", "spooler"]
        },
        "Network": {
            "VPN": ["vpn", "cisco", "forticlient", "anyconnect", "remote", "token", "mfa", "tunnel"],
            "Connection": ["connection", "wifi", "ethernet", "internet", "offline", "ping", "dns", "gateway", "unreachable"],
            "IP Address": ["ip", "dhcp", "subnet", "address", "conflict", "static"]
        },
        "Software": {
            "Outlook": ["outlook", "email", "mailbox", "pst", "archive", "send", "receive", "inbox"],
            "Login Failure": ["login", "signin", "password", "auth", "credential", "reset", "lock", "mfa", "active directory"],
            "Teams": ["teams", "microsoft teams", "chat", "meeting", "audio", "video", "call", "microphone"]
        }
    }

    SEVERITY_KEYWORDS = {
        "Critical": ["bsod", "blue screen", "fatal", "outage", "down", "database down", "cannot work", "ransomware", "hacked", "security breach"],
        "High": ["broken", "unable to connect", "locked out", "urgent", "not working", "fails to start", "blocking"],
        "Medium": ["slow", "flickering", "spelling", "warning", "incorrect", "minor error"],
        "Low": ["how to", "question", "install request", "setup", "update", "new employee"]
    }

    @classmethod
    def classify(cls, title: str, description: str) -> Dict[str, Any]:
        """
        Classifies a ticket into Category, Subcategory, Severity, and Priority.
        Calculates a mock but logical confidence score based on keyword match densities.
        """
        combined = f"{title.lower()} {description.lower()}"
        
        best_category = "General"
        best_subcategory = "Other"
        max_score = 0
        total_keywords_matched = 0

        for category, subcats in cls.HIERARCHY.items():
            for subcat, keywords in subcats.items():
                score = 0
                for kw in keywords:
                    if kw in combined:
                        score += 1
                if score > max_score:
                    max_score = score
                    best_category = category
                    best_subcategory = subcat
                total_keywords_matched += score

        # Compute confidence score
        confidence = 0.5 # Default baseline
        if max_score > 0:
            confidence = min(0.95, 0.5 + (max_score / 10.0))
        elif "support" in combined or "help" in combined:
            confidence = 0.6
        else:
            confidence = 0.45

        # Classify Severity
        severity = "Medium" # Default
        sev_scores = {}
        for sev, keywords in cls.SEVERITY_KEYWORDS.items():
            sev_scores[sev] = sum(1 for kw in keywords if kw in combined)
        
        max_sev_score = max(sev_scores.values()) if sev_scores else 0
        if max_sev_score > 0:
            severity = [k for k, v in sev_scores.items() if v == max_sev_score][0]

        # Prioritize based on severity and keyword urgency
        priority = severity
        if "vip" in combined or "ceo" in combined or "director" in combined:
            priority = "Critical"

        return {
            "category": best_category,
            "subcategory": best_subcategory,
            "confidence": round(confidence, 2),
            "severity": severity,
            "priority": priority
        }
