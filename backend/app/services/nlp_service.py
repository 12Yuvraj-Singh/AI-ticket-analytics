import re
from typing import Dict, Any

class NLPService:
    TYPO_MAP = {
        "conection": "connection",
        "conectin": "connecting",
        "internit": "internet",
        "pasword": "password",
        "passwod": "password",
        "compter": "computer",
        "moniter": "monitor",
        "datbase": "database",
        "serve": "server",
        "outlok": "outlook",
        "windos": "windows",
        "scren": "screen",
        "mous": "mouse",
        "keybord": "keyboard",
        "vnp": "vpn",
        "authentcation": "authentication"
    }

    OS_PATTERNS = [
        (re.compile(r'\b(windows\s*11|windows\s*10|windows\s*server|win11|win10|win\s*server|macos|osx|ios|android|linux|ubuntu|redhat|centos)\b', re.IGNORECASE), "OS"),
    ]
    
    DEVICE_PATTERNS = [
        (re.compile(r'\b(laptop|desktop|macbook|iphone|ipad|android|thinkpad|monitor|printer|keyboard|mouse|headset|router|switch|server)\b', re.IGNORECASE), "Device"),
    ]
    
    APP_PATTERNS = [
        (re.compile(r'\b(outlook|teams|office\s*365|excel|word|chrome|zoom|slack|cisco|forticlient|vpn|salesforce|jira|github|postgres|mysql|nginx|apache)\b', re.IGNORECASE), "Application"),
    ]

    ERROR_CODE_PATTERN = re.compile(r'\b(error\s*code|error\s*id|code|status|stop\s*code)?\s*[:=-]?\s*\b(0x[0-9a-fA-F]+|500121|\b[5][0-9]{2}\b|\b[4][0-9]{2}\b|\b[1-9][0-9]{3}\b)\b', re.IGNORECASE)

    @classmethod
    def clean_text(cls, text: str) -> str:
        """
        Cleans spelling errors and expands noisy shorthand IT tickets.
        """
        if not text:
            return ""
        
        text_lower = text.lower()
        shorthands = {
            r'\bnt\s+wrk\b': 'not working',
            r'\bnt\s+work\b': 'not working',
            r'\bplz\s+hlp\b': 'please help',
            r'\binternet\s+no\b': 'internet is down',
            r'\blogin\s+no\b': 'login is failing',
            r'\bnt\s+working\b': 'not working'
        }
        
        for pattern, replacement in shorthands.items():
            text_lower = re.sub(pattern, replacement, text_lower)
            
        words = text_lower.split()
        corrected_words = []
        for word in words:
            clean_word = re.sub(r'[^\w]', '', word)
            if clean_word in cls.TYPO_MAP:
                corrected_word = cls.TYPO_MAP[clean_word]
                word = word.replace(clean_word, corrected_word)
            corrected_words.append(word)
            
        return " ".join(corrected_words)

    @classmethod
    def extract_entities(cls, text: str) -> Dict[str, Any]:
        """
        Extracts operating system, device type, application, and error codes.
        """
        entities = {
            "operating_system": "Unknown",
            "device": "Unknown",
            "application": "Unknown",
            "error_code": None
        }

        if not text:
            return entities

        # Match OS
        for pattern, label in cls.OS_PATTERNS:
            match = pattern.search(text)
            if match:
                entities["operating_system"] = match.group(0).title()
                break

        # Match Device
        for pattern, label in cls.DEVICE_PATTERNS:
            match = pattern.search(text)
            if match:
                entities["device"] = match.group(0).title()
                break

        # Match Application
        for pattern, label in cls.APP_PATTERNS:
            match = pattern.search(text)
            if match:
                entities["application"] = match.group(0).title()
                break

        # Match Error Code
        code_match = cls.ERROR_CODE_PATTERN.search(text)
        if code_match:
            entities["error_code"] = code_match.group(2).strip()

        return entities

    @classmethod
    def detect_language(cls, text: str) -> str:
        """
        Detects language.
        """
        if not text:
            return "English"
        text_lower = text.lower()
        if "bonjour" in text_lower or "s'il" in text_lower or "merci" in text_lower:
            return "French"
        elif "hallo" in text_lower or "bitte" in text_lower:
            return "German"
        elif "namaste" in text_lower:
            return "Hindi"
        return "English"
