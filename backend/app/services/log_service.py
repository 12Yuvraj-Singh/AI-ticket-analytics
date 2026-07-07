import re
from typing import Dict, Any

class LogService:
    NGINX_PATTERN = re.compile(
        r'(?P<timestamp>\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}) \[(?P<level>\w+)\] (?P<pid>\d+)#(?P<tid>\d+): \*(?P<connection>\d+) (?P<message>.+)'
    )
    STACK_TRACE_PATTERN = re.compile(r'^\s*at\s+(?P<location>[\w\.\$/<>]+)\((?P<source>[\w\.\s\d:]+)\)')

    @classmethod
    def parse_log(cls, log_content: str) -> Dict[str, Any]:
        """
        Parses a log block and extracts errors and stack traces.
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
        
        if any("nginx" in line.lower() or "upstream" in line.lower() for line in lines[:5]):
            result["log_type"] = "Nginx Log"
        elif any("django" in line.lower() or "traceback" in line.lower() or "exception" in line.lower() for line in lines):
            result["log_type"] = "Application Stack Trace"
        elif any("windows" in line.lower() or "eventid" in line.lower() for line in lines):
            result["log_type"] = "Windows Event Log"

        for line in lines:
            nginx_match = cls.NGINX_PATTERN.search(line)
            if nginx_match:
                group = nginx_match.groupdict()
                result["timestamp"] = group["timestamp"]
                result["severity"] = group["level"].upper()
                result["errors"].append(group["message"])
                continue

            stack_match = cls.STACK_TRACE_PATTERN.search(line)
            if stack_match:
                result["stack_trace"].append(line.strip())
                continue

            exception_matches = re.findall(r'(\b[A-Za-z0-9_]*Exception\b|\b[A-Za-z0-9_]*Error\b)', line)
            for exc in exception_matches:
                if exc not in result["exceptions"]:
                    result["exceptions"].append(exc)
            
            if "error" in line.lower() or "fatal" in line.lower() or "critical" in line.lower() or "fail" in line.lower():
                result["errors"].append(line.strip())
                result["severity"] = "CRITICAL" if "fatal" in line.lower() or "critical" in line.lower() else "ERROR"

        result["errors"] = list(set(result["errors"]))[:5]
        result["exceptions"] = result["exceptions"][:3]
        result["stack_trace"] = result["stack_trace"][:10]

        if not result["severity"] and result["errors"]:
            result["severity"] = "ERROR"

        return result
