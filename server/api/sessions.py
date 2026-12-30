"""Same-origin browser contract, exercised only in the isolated test URLConf."""
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError, transaction
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import LoginSerializer, RegisterSerializer


def identity(user):
    if not user.is_authenticated:
        return {"user": None}
    return {"user": {"id": user.pk, "username": user.get_username()}}


@method_decorator(csrf_protect, name="dispatch")
class BrowserView(APIView):
    # Anonymous login and registration still require CSRF before authentication.
    permission_classes = [AllowAny]


class SessionView(BrowserView):
    @method_decorator(ensure_csrf_cookie)
    def get(self, request):
        return Response(identity(request.user))


class RegisterView(BrowserView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"error": "registration_rejected"}, status=400)
        try:
            with transaction.atomic():
                user = serializer.save()
        except IntegrityError:
            return Response({"error": "registration_rejected"}, status=400)
        login(request._request, user)
        return Response(identity(user), status=201)


class LoginView(BrowserView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"error": "invalid_credentials"}, status=400)
        user = authenticate(request._request, **serializer.validated_data)
        if user is None:
            return Response({"error": "invalid_credentials"}, status=401)
        login(request._request, user)
        return Response(identity(user))


class LogoutView(BrowserView):
    def post(self, request):
        logout(request._request)
        return Response({"user": None})
