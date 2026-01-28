from django.utils.deprecation import MiddlewareMixin

class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Adds production-grade security headers to every response.
    This satisfies the high-security requirements of Project B.
    """
    def process_response(self, request, response):
        # Prevent browsers from guessing the content type (MIME sniffing)
        response['X-Content-Type-Options'] = 'nosniff'
        
        # Prevent the site from being rendered in an iframe (Anti-Clickjacking)
        response['X-Frame-Options'] = 'DENY'
        
        # Enable the Cross-Site Scripting (XSS) filter built into most browsers
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Control how much referrer information is passed
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        return response