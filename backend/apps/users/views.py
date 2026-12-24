from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.base_user import AbstractBaseUser
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.authentication import CSRFCheck
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.serializers import (
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
)
from apps.users.services import (
    PasswordResetEmailDeliveryError,
    reset_user_password,
    rotate_refresh_token,
    send_password_reset_email,
)
from apps.users.throttles import (
    LoginThrottle,
    PasswordResetConfirmThrottle,
    PasswordResetEmailThrottle,
    PasswordResetRequestThrottle,
    RegistrationIPThrottle,
    RegistrationThrottle,
)

import logging

REFRESH_TOKEN_COOKIE_NAME = "refresh_token"

logger = logging.getLogger(__name__)

PASSWORD_RESET_REQUESTED_MESSAGE = (
    "If an account exists for that email, a reset link has been sent."
)

# run django's csrf checks, if they fail raise a permission error
def enforce_csrf(request: Request) -> None:
      check = CSRFCheck(lambda request: None)
      check.process_request(request)
      reason = check.process_view(request, None, (), {})
      if reason:
          raise PermissionDenied(f"CSRF Failed: {reason}")


def build_refresh_cookie_response(
    access_token: str,
    refresh_token: str,
) -> Response:
      # Web JavaScript receives only the short-lived access token. The rotated
      # refresh token is transported exclusively in the HttpOnly cookie below.
      response = Response({"access": access_token}, status=status.HTTP_200_OK)
      response.set_cookie(
          key=REFRESH_TOKEN_COOKIE_NAME,
          value=refresh_token,
          httponly=True,
          secure=settings.REFRESH_TOKEN_COOKIE_SECURE,
          samesite="Lax",
      )
      return response


def authenticate_login_request(
    request: Request,
) -> tuple[AbstractBaseUser | None, Response | None]:
      serializer = LoginSerializer(data=request.data)
      if not serializer.is_valid():
            return None, Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

      user = authenticate(**serializer.validated_data)
      if user is None:
          return None, Response(
              {"detail": "Invalid credentials."},
              status=status.HTTP_400_BAD_REQUEST,
          )

      return user, None
      

@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([RegistrationThrottle, RegistrationIPThrottle])
def register_view(request: Request) -> Response:
      serializer = RegisterSerializer(data=request.data)

      if not serializer.is_valid():
          return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

      user = serializer.save()

      return Response(
          {
              "email": user.email,
          },
          status=status.HTTP_201_CREATED,
      )


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([PasswordResetRequestThrottle, PasswordResetEmailThrottle])
def password_reset_request_view(request: Request) -> Response:
    serializer = PasswordResetRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        send_password_reset_email(
            email=serializer.validated_data["email"],
            reset_url_root=settings.PASSWORD_RESET_URL,
        )
    except PasswordResetEmailDeliveryError as exc:
        # Keep the public response identical for known and unknown addresses.
        # Record only the exception class; provider messages may contain PII.
        logger.error(
            "Password reset email delivery failed (%s)",
            exc.provider_error_type,
        )
    return Response(
        {"detail": PASSWORD_RESET_REQUESTED_MESSAGE},
        status=status.HTTP_202_ACCEPTED,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([PasswordResetConfirmThrottle])
def password_reset_confirm_view(request: Request) -> Response:
    serializer = PasswordResetConfirmSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    reset_succeeded = reset_user_password(
        user_id=serializer.validated_data["user_id"],
        token=serializer.validated_data["token"],
        new_password=serializer.validated_data["new_password"],
    )
    if not reset_succeeded:
        return Response(
            {"token": ["Reset link is invalid or expired."]},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([LoginThrottle])
def mobile_login_view(request: Request) -> Response:
      user, error_response = authenticate_login_request(request)
      if error_response is not None:
          return error_response
      if user is None:
          raise RuntimeError("Login returned neither a user nor an error response.")

      refresh = RefreshToken.for_user(user)

      return Response(
          {
              "access": str(refresh.access_token),
              "refresh": str(refresh),
          },
          status=status.HTTP_200_OK,
      )

@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([LoginThrottle])
def web_login_view(request: Request) -> Response:
      user, error_response = authenticate_login_request(request)
      if error_response is not None:
          logger.warning("Web login failed")
          return error_response
      if user is None:
          raise RuntimeError("Login returned neither a user nor an error response.")

      
      refresh = RefreshToken.for_user(user)
      logger.info("Web login succeeded for user_id=%s", user.id)

      return build_refresh_cookie_response(
          access_token=str(refresh.access_token),
          refresh_token=str(refresh),
      )

    


@api_view(["GET"])
def me_view(request: Request) -> Response:
      return Response(
          {
              "email": request.user.email,
          },
          status=status.HTTP_200_OK,
      )

@api_view(["POST"])
@permission_classes([AllowAny])
def mobile_logout_view(request: Request) -> Response:
      refresh_token = request.data.get("refresh")
      if not refresh_token:
          return Response(
              {"refresh": ["This field is required."]},
              status=status.HTTP_400_BAD_REQUEST,
          )
      
      try:
        token = RefreshToken(refresh_token)
        token.blacklist()

      except TokenError:
        return Response(
              {"refresh": ["Token is invalid."]},
              status=status.HTTP_400_BAD_REQUEST,
          )

      return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
@permission_classes([AllowAny])
def mobile_refresh_view(request: Request) -> Response:
      refresh_token = request.data.get("refresh")
      if not refresh_token:
          return Response(
              {"refresh": ["This field is required."]},
              status=status.HTTP_400_BAD_REQUEST,
          )

      try:
          response_data = rotate_refresh_token(refresh_token=refresh_token)
      except TokenError:
          return Response(
              {"detail": "Token is invalid."},
              status=status.HTTP_401_UNAUTHORIZED,
          )

      return Response(response_data, status=status.HTTP_200_OK)


# this sets csrf cookie
@ensure_csrf_cookie
@api_view(["GET"])
@permission_classes([AllowAny])
def csrf_view(request: Request) -> Response:
      return Response(status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([AllowAny])
def web_refresh_view(request: Request) -> Response:
      refresh_token = request.COOKIES.get(REFRESH_TOKEN_COOKIE_NAME)
      if not refresh_token:
          return Response(
              {"refresh": ["This field is required."]},
              status=status.HTTP_400_BAD_REQUEST,
          )

      enforce_csrf(request)

      try:
          response_data = rotate_refresh_token(refresh_token=refresh_token)
      except TokenError:
          return Response(
              {"detail": "Token is invalid."},
              status=status.HTTP_401_UNAUTHORIZED,
          )

      rotated_refresh = response_data.get("refresh")
      if rotated_refresh:
          return build_refresh_cookie_response(
              access_token=response_data["access"],
              refresh_token=rotated_refresh,
          )

      return Response(response_data, status=status.HTTP_200_OK)



@api_view(["POST"])
@permission_classes([AllowAny])
def web_logout_view(request: Request) -> Response:
      refresh_token = request.COOKIES.get(REFRESH_TOKEN_COOKIE_NAME)
      if not refresh_token:
          return Response(
              {"refresh": ["This field is required."]},
              status=status.HTTP_400_BAD_REQUEST,
          )

      enforce_csrf(request)

      try:
          token = RefreshToken(refresh_token)
          token.blacklist()
      except TokenError:
          return Response(
              {"refresh": ["Token is invalid."]},
              status=status.HTTP_400_BAD_REQUEST,
          )

      response = Response(status=status.HTTP_204_NO_CONTENT)
      response.delete_cookie(
          key=REFRESH_TOKEN_COOKIE_NAME,
          samesite="Lax",
      )
      return response
