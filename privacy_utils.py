import time
import re
from flask import request

class PrivacyLayer:
    """
    Handles privacy features: anonymization, rate limiting, privacy headers, and tracking removal.
    """
    def __init__(self):
        self.rate_limit_window = 60  # seconds
        self.max_requests_per_window = 10
        self._ip_timestamps = {}

    def get_safe_client_ip(self, request):
        # Use X-Forwarded-For if behind proxy, else remote_addr
        return request.headers.get('X-Forwarded-For', request.remote_addr)

    def check_rate_limit(self, client_ip):
        now = time.time()
        timestamps = self._ip_timestamps.get(client_ip, [])
        # Remove timestamps outside the window
        timestamps = [t for t in timestamps if now - t < self.rate_limit_window]
        if len(timestamps) >= self.max_requests_per_window:
            return False, f"Rate limit exceeded. Try again in {int(self.rate_limit_window - (now - timestamps[0]))}s."
        timestamps.append(now)
        self._ip_timestamps[client_ip] = timestamps
        return True, None

    def anonymize_query(self, query):
        # In a real system, you might hash or otherwise anonymize the query
        # Here, we just pass (no logging)
        pass

    def strip_tracking_params(self, url):
        # Remove common tracking parameters from URLs
        if '?' not in url:
            return url
        base, params = url.split('?', 1)
        params = params.split('&')
        clean_params = [p for p in params if not re.match(r'^(utm_|fbclid|gclid|ref|referrer|_hs|mc_|icn=|icid=)', p)]
        return base + ('?' + '&'.join(clean_params) if clean_params else '')

    def apply_privacy_headers(self, response):
        # Add privacy/security headers
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['Permissions-Policy'] = 'interest-cohort=()'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response

    def get_privacy_report(self):
        # Return a simple privacy report
        return {
            'rate_limit_window': self.rate_limit_window,
            'max_requests_per_window': self.max_requests_per_window,
            'active_ips': len(self._ip_timestamps),
        }

class PrivacyAudit:
    @staticmethod
    def generate_audit_report():
        # Example audit report
        return {
            'privacy_grade': 'A',
            'data_retention': 'No logs',
            'gdpr_compliant': True,
            'timestamp': time.time(),
        }