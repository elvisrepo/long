"""Every API route requires authentication unless it is deliberately public."""

from collections.abc import Iterator

from django.urls import URLPattern, URLResolver, get_resolver
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView


# Changing this set makes an endpoint reachable without credentials: review it.
PUBLIC_API_ROUTES = {
    "api/auth/register/",
    "api/auth/password/request/",
    "api/auth/password/confirm/",
    "api/auth/mobile/login/",
    "api/auth/mobile/refresh/",
    "api/auth/mobile/logout/",
    "api/auth/csrf/",
    "api/auth/web/login/",
    "api/auth/web/refresh/",
    "api/auth/web/logout/",
    "api/v1/subscriptions/plans/",
    "api/v1/subscriptions/stripe/webhook/",
}


def drf_api_routes(
    patterns: list[URLPattern | URLResolver], prefix: str = ""
) -> Iterator[tuple[str, type[APIView]]]:
    for pattern in patterns:
        if isinstance(pattern, URLResolver):
            yield from drf_api_routes(pattern.url_patterns, prefix + str(pattern.pattern))
            continue
        view_class = getattr(pattern.callback, "cls", None)
        route = prefix + str(pattern.pattern)
        if view_class is not None and route.startswith("api/"):
            yield route, view_class


def test_view_without_explicit_permissions_rejects_anonymous_requests() -> None:
    class UnannotatedView(APIView):
        def get(self, request: Request) -> Response:
            return Response({"private": True})

    request = APIRequestFactory().get("/api/v1/unannotated/")

    response = UnannotatedView.as_view()(request)

    assert response.status_code == 401


def test_only_allowlisted_api_routes_allow_anonymous_access() -> None:
    public_routes = set()
    for route, view_class in drf_api_routes(get_resolver().url_patterns):
        permissions = set(view_class.permission_classes)
        if AllowAny in permissions:
            public_routes.add(route)
        else:
            assert IsAuthenticated in permissions, route

    assert public_routes == PUBLIC_API_ROUTES
