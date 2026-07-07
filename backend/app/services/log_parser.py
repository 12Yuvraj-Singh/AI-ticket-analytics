import re
from typing import Dict, Any, Optional

class LogParser:
    # Nginx/Apache error log pattern
    NGINX_PATTERN = re.compile(
        r'(?P<timestamp>\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}) \[(?P<level>\w+)\] (?P<pid>\d+)#(?P<tid>\d+): \*(?P<connection>\d+) (?P<message>.+)'
    )
    
    # Standard application trace stack line
    STACK_TRACE_PATTERN = re.compile(r'^\s*at\s+(?P<location>[\w\.\$/<>]+)\((?P<source>[\w\.\s\d:]+)\)')

    @staticmethod
    def parse_log(log_content: str) -> Dict[str, Any]:
        """
        Parses a log block and extracts structured fields, errors, exception names, and stack traces.
        """
        result = {
            "log_type": "Generic Log",
            "errors": [],
            "exceptions": [],
            "stack_trace": [],
            "severity": "Info",
            "timestamp": None
        }

        lines = log_content.strip().split('\n')
        
        # Simple heuristics to detect log type
        if any("nginx" in line.lower() or "upstream" in line.lower() for line in lines[:5]):
            result["log_type"] = "Nginx Log"
        elif any("django" in line.lower() or "traceback" in line.lower() or "exception" in line.lower() for line in lines):
            result["log_type"] = "Application Stack Trace"
        elif any("windows" in line.lower() or "eventid" in line.lower() for line in lines):
            result["log_type"] = "Windows Event Log"

        for line in lines:
            # Check for Nginx format
            nginx_match = LogParser.NGINX_PATTERN.search(line)
            if nginx_match:
                group = nginx_match.groupdict()
                result["timestamp"] = group["timestamp"]
                result["severity"] = group["level"].upper()
                result["errors"].append(group["message"])
                continue

            # General stack trace matching
            stack_match = LogParser.STACK_TRACE_PATTERN.search(line)
            if stack_match:
                result["stack_trace"].append(line.strip())
                continue

            # Look for Exception names (e.g. NullPointerException, ConnectionRefusedError)
            exception_matches = re.findall(r'(\b[A-Za-z0-9_]*Exception\b|\b[A-Za-z0-9_]*Error\b)', line)
            for exc in exception_matches:
                if exc not in result["exceptions"]:
                    result["exceptions"].append(exc)
            
            # Extract common error patterns
            if "error" in line.lower() or "fatal" in line.lower() or "critical" in line.lower() or "fail" in line.lower():
                result["errors"].append(line.strip())
                result["severity"] = "CRITICAL" if "fatal" in line.lower() or "critical" in line.lower() else "ERROR"

        # Limit sizes
        result["errors"] = list(set(result["errors"]))[:5]
        result["exceptions"] = result["exceptions"][:3]
        result["stack_trace"] = result["stack_trace"][:10]

        if not result["severity"] and result["errors"]:
            result["severity"] = "ERROR"

        return result
