from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.middleware.csrf import get_token
from django.utils import translation
from django.utils.decorators import method_decorator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.utils.translation import gettext as _
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.cache import never_cache
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User
from .serializers import (CsrfSerializer, DetailSerializer, LanguageSerializer,
    LoginSerializer, PasswordChangeSerializer, PasswordResetConfirmSerializer,
    PasswordResetSerializer, RegisterSerializer, UserSerializer)


@method_decorator(csrf_protect, name='dispatch')
@method_decorator(never_cache, name='dispatch')
@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class PublicAuthView(generics.GenericAPIView):
    permission_classes = [AllowAny]


class CsrfView(PublicAuthView):
    serializer_class = CsrfSerializer

    def get(self, request):
        return Response({'csrfToken': get_token(request)})


class RegisterView(PublicAuthView):
    serializer_class = RegisterSerializer

    @extend_schema(responses={201: UserSerializer})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        login(request, user)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(PublicAuthView):
    serializer_class = LoginSerializer

    @extend_schema(responses=UserSerializer)
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        login(request, user)
        return Response(UserSerializer(user).data)


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class LogoutView(APIView):
    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_object(self):
        return self.request.user


@extend_schema(
    parameters=[OpenApiParameter('X-CSRFToken', str, OpenApiParameter.HEADER,
                                required=True, description='Current CSRF token from /api/auth/csrf/ or csrftoken cookie.')],
    methods=['POST', 'PATCH', 'DELETE'],
)
class PasswordChangeView(generics.GenericAPIView):
    serializer_class = PasswordChangeSerializer

    @extend_schema(responses=DetailSerializer)
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save(update_fields=['password'])
        update_session_auth_hash(request, request.user)
        return Response({'detail': _('Password changed.')})


class PasswordResetView(PublicAuthView):
    serializer_class = PasswordResetSerializer

    @extend_schema(responses=DetailSerializer)
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        for user in User.objects.filter(email__iexact=serializer.validated_data['email'], is_active=True):
            if not user.has_usable_password():
                continue
            query = urlencode({'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                               'token': default_token_generator.make_token(user)})
            link = settings.FRONTEND_URL.rstrip('/') + settings.PASSWORD_RESET_PATH + '?' + query
            send_mail(_('Reset your password'),
                      _('Use this link to reset your password:') + '\n' + link,
                      settings.DEFAULT_FROM_EMAIL, [user.email])
        return Response({'detail': _('If an account exists, a reset email has been sent.')})


class PasswordResetConfirmView(PublicAuthView):
    serializer_class = PasswordResetConfirmSerializer

    @extend_schema(responses=DetailSerializer)
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password'])
        return Response({'detail': _('Password changed.')})


class LanguageView(PublicAuthView):
    serializer_class = LanguageSerializer

    @extend_schema(description=(
        'Read the active language: saved django_language cookie, then Accept-Language, '
        'then English. Available before login. Codes: en, es, sl (Slovenian/SLO).'
    ))
    def get(self, request):
        return Response({'language': translation.get_language()})

    @extend_schema(description=(
        'Save en, es or sl in a browser cookie for one year. Requires X-CSRFToken '
        'even before login. Subsequent API calls use this language; refetch catalog '
        'and cart data after switching. Frontend interface text is translated separately.'
    ))
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        language = serializer.validated_data['language']
        translation.activate(language)
        request.LANGUAGE_CODE = language
        response = Response({'language': language})
        response.set_cookie(settings.LANGUAGE_COOKIE_NAME, language,
                            max_age=settings.LANGUAGE_COOKIE_AGE,
                            path=settings.LANGUAGE_COOKIE_PATH,
                            domain=settings.LANGUAGE_COOKIE_DOMAIN,
                            secure=settings.LANGUAGE_COOKIE_SECURE,
                            httponly=settings.LANGUAGE_COOKIE_HTTPONLY,
                            samesite=settings.LANGUAGE_COOKIE_SAMESITE)
        return response
