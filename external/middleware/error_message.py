import logging
from http.client import responses
from django.shortcuts import render
from django.http import JsonResponse

from core import settings

error_message_mapping = {
    "400": "Oops! Something’s off. Please check your input and try again.",
    "401": "You're not logged in, buddy. Please sign in to continue.",
    "403": "You're not allowed to do that. Even being logged in won't help.",
    "404": "Well, this is awkward. We couldn’t find what you’re looking for.",
    "500": "Oops! Something broke on our side. We’re on it."
}


logger = logging.getLogger(__name__)


class GlobalExceptionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        response = self.get_response(request)

        full_url = request.build_absolute_uri()
        if not "web_api/" in full_url:
            error_message = error_message_mapping.get(str(response.status_code), None)
            if error_message:
                context = {"error_message": error_message}
                return render(request, "partials/error_message.html",context)
        return response