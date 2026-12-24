"""Per-IP throttles identify the viewer behind CloudFront and host Nginx.

Staging chain: the viewer's own X-Forwarded-For (untrusted), then CloudFront
appends the viewer IP, then Nginx `$proxy_add_x_forwarded_for` appends the
CloudFront edge IP. The viewer is therefore the second entry from the right.
"""

import pytest
from django.conf import settings
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APIClient


pytestmark = pytest.mark.django_db

RESET_URL = "/api/auth/password/request/"
VIEWER_IP = "203.0.113.7"


def cloudfront_chain(*, spoofed: str, viewer: str, edge: str) -> str:
    return f"{spoofed}, {viewer}, {edge}"


@override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 2})
def test_spoofed_forwarded_for_entries_share_the_viewer_ip_limit() -> None:
    client = APIClient()

    statuses = [
        client.post(
            RESET_URL,
            # Distinct emails isolate the per-IP limit from the per-email limit.
            {"email": f"viewer-{index}@example.com"},
            format="json",
            HTTP_X_FORWARDED_FOR=cloudfront_chain(
                spoofed=f"10.0.0.{index}", viewer=VIEWER_IP, edge=f"130.176.0.{index}"
            ),
        ).status_code
        for index in range(4)
    ]

    assert statuses == [
        status.HTTP_202_ACCEPTED,
        status.HTTP_202_ACCEPTED,
        status.HTTP_202_ACCEPTED,
        status.HTTP_429_TOO_MANY_REQUESTS,
    ]


@override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 2})
def test_different_viewers_behind_one_edge_keep_separate_limits() -> None:
    client = APIClient()
    for index in range(3):
        client.post(
            RESET_URL,
            {"email": f"first-viewer-{index}@example.com"},
            format="json",
            HTTP_X_FORWARDED_FOR=cloudfront_chain(
                spoofed="10.0.0.1", viewer=VIEWER_IP, edge="130.176.0.1"
            ),
        )

    other_viewer = client.post(
        RESET_URL,
        {"email": "second-viewer@example.com"},
        format="json",
        HTTP_X_FORWARDED_FOR=cloudfront_chain(
            spoofed="10.0.0.1", viewer="198.51.100.9", edge="130.176.0.1"
        ),
    )

    assert other_viewer.status_code == status.HTTP_202_ACCEPTED
