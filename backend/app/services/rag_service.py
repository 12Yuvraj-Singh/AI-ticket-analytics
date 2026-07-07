from typing import Dict, Any, List
from ..database.connection import kb_col
from .embedding_service import EmbeddingService

class RAGService:
    DEFAULT_KB = [
        {
            "kb_id": "KB-101",
            "category": "Connection",
            "problem": "VPN Connection Failure & DNS Resolution Error",
            "solution": "1. Run Command Prompt as Administrator.\n2. Execute ipconfig /release and ipconfig /renew.\n3. Flush DNS with ipconfig /flushdns.\n4. Restart DHCP Client and connect.",
            "keywords": ["vpn", "connection", "dns", "gateway", "unreachable"]
        },
        {
            "kb_id": "KB-102",
            "category": "Outlook",
            "problem": "Microsoft Outlook Fails to Open or Boot",
            "solution": "1. Launch in Safe Mode: Win+R -> outlook.exe /safe.\n2. Disable third-party Outlook add-ins.\n3. Recreate the Outlook Profile from Control Panel -> Mail.",
            "keywords": ["outlook", "email", "mailbox", "cannot start", "safe mode"]
        },
        {
            "kb_id": "KB-103",
            "category": "Laptop",
            "problem": "Windows Blue Screen (BSOD) Unexpected Kernel Mode Trap",
            "solution": "1. Run built-in hardware diagnostics (F12 at boot).\n2. Run Memory Diagnostic tool to test RAM modules.\n3. Perform sfc /scannow in Admin CMD.",
            "keywords": ["bsod", "blue screen", "crash", "trap", "0x0000007f"]
        },
        {
            "kb_id": "KB-104",
            "category": "Login Failure",
            "problem": "Office 365 MFA & Active Directory Login Failure",
            "solution": "1. Reset MFA registration state in Azure Entra ID portal.\n2. Delete local Microsoft credentials from Windows Credential Manager.\n3. Clear cached token folders in AppData.",
            "keywords": ["mfa", "login", "password", "authenticate", "500121"]
        },
        {
            "kb_id": "KB-105",
            "category": "Printer",
            "problem": "Printer Spooler Error & Stuck Print Jobs",
            "solution": "1. Stop Print Spooler service via services.msc.\n2. Delete files in C:\\Windows\\System32\\spool\\PRINTERS.\n3. Restart Print Spooler service.",
            "keywords": ["printer", "print", "spooler", "offline", "jam"]
        }
    ]

    @classmethod
    def seed_kb_if_empty(cls):
        try:
            if kb_col.count_documents({}) == 0:
                for article in cls.DEFAULT_KB:
                    kb_col.insert_one(article)
                print("[RAG] Knowledge Base articles seeded into database.")
        except Exception as e:
            print(f"[RAG] Failed to seed KB: {str(e)}")

    @classmethod
    def resolve(cls, title: str, description: str, category: str) -> Dict[str, Any]:
        cls.seed_kb_if_empty()
        
        query = f"{title} {description}"
        all_articles = kb_col.find()
        
        best_article = None
        max_score = 0.0

        for article in all_articles:
            # Calculate match based on keywords overlap and embedding similarity
            kw_match = 0
            for kw in article.get("keywords", []):
                if kw in query.lower():
                    kw_match += 1
            
            sim_score = EmbeddingService.calculate_similarity(
                query, 
                f"{article.get('problem', '')} {article.get('solution', '')}"
            )
            
            total_score = sim_score + (kw_match * 0.15)
            if total_score > max_score:
                max_score = total_score
                best_article = article

        if best_article and max_score > 0.1:
            confidence = min(98, int(50 + (max_score * 35)))
            
            # Formatting RAG Suggested Solution response
            kb_id = best_article.get("kb_id", "KB-101")
            problem_text = best_article.get("problem", "")
            sol_text = best_article.get("solution", "")
            
            llm_text = (
                f"**RAG Matched Article**: {problem_text} ({kb_id})\n\n"
                f"**Suggested Resolution Steps**:\n{sol_text}\n\n"
                f"Please follow the steps above. If the issue remains, reply to escalate."
            )
            return {
                "solution": llm_text,
                "kb": kb_id,
                "confidence": confidence
            }
        
        # Fallback solution
        return {
            "solution": "No high-confidence solution could be matched in the Knowledge Base. Ticket escalated to support specialist.",
            "kb": "KB-N/A",
            "confidence": 40
        }
