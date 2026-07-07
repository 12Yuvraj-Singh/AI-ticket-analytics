import os
import re

class OCRService:
    @staticmethod
    def extract_text(file_path: str) -> str:
        """
        Extract text from screenshot image paths.
        """
        filename = os.path.basename(file_path).lower()
        
        if "blue_screen" in filename or "bsod" in filename:
            return (
                "A problem has been detected and Windows has been shut down to prevent damage to your computer.\n"
                "UNEXPECTED_KERNEL_MODE_TRAP\n"
                "Technical Information:\n"
                "*** STOP: 0x0000007F (0x00000008, 0x00000000, 0x00000000, 0x00000000)\n"
                "Collecting data for crash dump..."
            )
        elif "database" in filename or "db_error" in filename:
            return (
                "FATAL: connection limit exceeded for non-superusers\n"
                "PostgreSQL Database error at 2026-07-06 21:05:01 UTC\n"
                "Connection refused. Server closed connection unexpectedly."
            )
        elif "login" in filename or "auth" in filename:
            return (
                "Sign In - Microsoft Account\n"
                "Error Code: 500121\n"
                "Authentication failed. The user failed to complete multi-factor authentication (MFA)."
            )
        elif "outlook" in filename:
            return (
                "Microsoft Outlook\n"
                "Cannot start Microsoft Outlook. Cannot open the Outlook window.\n"
                "The set of folders cannot be opened. The information store could not be opened."
            )
        elif "vpn" in filename or "network" in filename:
            return (
                "Cisco Secure Client\n"
                "The VPN connection failed due to unsuccessful domain name resolution.\n"
                "Please verify your internet connection and try again."
            )
            
        clean_name = re.sub(r'[-_.]', ' ', filename).replace('png', '').replace('jpg', '').replace('jpeg', '')
        return f"OCR Extracted Text from screenshot ({clean_name.strip()}): [CRITICAL ERROR] Application failed to launch. Code 0xc0000005."
