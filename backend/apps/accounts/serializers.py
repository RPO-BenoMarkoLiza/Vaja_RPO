from django.conf import settings
from django.contrib.auth import authenticate, password_validation
from django.contrib.auth.tokens import default_token_generator
from django.db import IntegrityError, transaction
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name',
                  'phone', 'address', 'postal_code', 'city')
        read_only_fields = ('id', 'username')

    def validate_postal_code(self, value):
        if value and not (value.isdigit() and len(value) == 4):
            raise serializers.ValidationError(_('Postal code must have exactly four digits.'))
        return value

    def update(self, instance, validated_data):
        try:
            with transaction.atomic():
                return super().update(instance, validated_data)
        except IntegrityError:
            raise serializers.ValidationError({'email': _('This email address is already in use.')})

    def validate_email(self, value):
        users = User.objects.filter(email__iexact=value)
        if self.instance:
            users = users.exclude(pk=self.instance.pk)
        if users.exists():
            raise serializers.ValidationError(_('This email address is already in use.'))
        return value.lower()


def validate_password(value, user):
    try:
        password_validation.validate_password(value, user)
    except DjangoValidationError as exc:
        raise serializers.ValidationError({'new_password': exc.messages})


class RegisterSerializer(UserSerializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + ('password',)
        read_only_fields = ('id',)
        # The frontend registers with email only; the email then becomes the username.
        extra_kwargs = {'username': {'required': False}}

    def validate(self, attrs):
        if not attrs.get('username'):
            attrs['username'] = attrs['email']
            if User.objects.filter(username__iexact=attrs['username']).exists():
                raise serializers.ValidationError({'email': _('This email address is already in use.')})
        try:
            password_validation.validate_password(attrs['password'], User(**attrs))
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'password': exc.messages})
        return attrs

    def create(self, validated_data):
        try:
            with transaction.atomic():
                return User.objects.create_user(**validated_data)
        except IntegrityError:
            raise serializers.ValidationError(_('Username or email is already in use.'))


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=False, help_text='Username or email address.')
    email = serializers.EmailField(required=False, help_text='Alternative to username.')
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        identifier = attrs.get('username') or attrs.get('email')
        if not identifier:
            raise serializers.ValidationError(_('Enter a username or email address.'))
        request = self.context['request']
        user = authenticate(request=request, username=identifier, password=attrs['password'])
        if user is None and '@' in identifier:
            match = User.objects.filter(email__iexact=identifier).first()
            if match is not None:
                user = authenticate(request=request, username=match.username, password=attrs['password'])
        if user is None:
            raise serializers.ValidationError(_('Invalid username or password.'))
        attrs['user'] = user
        return attrs


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        user = self.context['request'].user
        if not user.check_password(attrs['old_password']):
            raise serializers.ValidationError({'old_password': _('Incorrect password.')})
        validate_password(attrs['new_password'], user)
        return attrs


class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        try:
            user = User.objects.get(pk=force_str(urlsafe_base64_decode(attrs['uid'])), is_active=True)
        except (ValueError, TypeError, OverflowError, UnicodeDecodeError, User.DoesNotExist):
            user = None
        if user is None or not default_token_generator.check_token(user, attrs['token']):
            raise serializers.ValidationError(_('Invalid or expired password reset link.'))
        validate_password(attrs['new_password'], user)
        attrs['user'] = user
        return attrs


class DetailSerializer(serializers.Serializer):
    detail = serializers.CharField(read_only=True)


class CsrfSerializer(serializers.Serializer):
    csrfToken = serializers.CharField(read_only=True)


class LanguageSerializer(serializers.Serializer):
    language = serializers.ChoiceField(choices=settings.LANGUAGES)
