# core/security.py
from django.utils.deprecation import MiddlewareMixin
from django.core.cache import cache

class SecurityHeadersMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response

class RateLimitMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.user.is_authenticated:
            user_key = f"user_requests_{request.user.id}"
            ip_key = f"ip_requests_{self.get_client_ip(request)}"
            
            # Implement rate limiting logic
            user_requests = cache.get(user_key, 0)
            ip_requests = cache.get(ip_key, 0)
            
            if user_requests > 1000 or ip_requests > 5000:  # Adjust limits as needed
                return HttpResponse('Too many requests', status=429)