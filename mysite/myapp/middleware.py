from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from django.http import HttpResponseForbidden

class LogRequestMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Log the incoming request path
        print(f"[MIDDLEWARE] Request Path : {request.path}")
        response = self.get_response(request)
        print(f"[MIDDLEWARE] Response Status Code : {response.status_code}")
        return response
    

class TimerMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.start_time = timezone.now()
    
    def process_response(self, request, response):
        if hasattr(request, 'start_time'):
            duration = timezone.now() - request.start_time
            print(f"[TIMER MIDDLEWARE] Request to {request.path} took {duration.total_seconds()} seconds.")
        return response
    

class BlockIPMiddleware:

    BLOCKED_IPS = []  # IP address is like 127.0.0.1

    def __init__(self, get_response):
        self.get_response = get_response
        
    def __call__(self, request):
        ip = request.META.get('REMOTE_ADDR')
        if ip in self.BLOCKED_IPS:
            return HttpResponseForbidden("Your IP is blocked.")
        return self.get_response(request)