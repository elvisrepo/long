"""Bounded AI jobs. Queue messages contain identifiers only, never credentials."""

import json
from typing import Any

from celery import shared_task
from django.conf import settings
from django.core.cache import caches
from django.db import transaction
from apps.metrics.models import WeeklyAiReview
from django.utils import timezone
from celery.exceptions import SoftTimeLimitExceeded

from apps.metrics.ai_insights import (
    generate_weekly_review,
    WeeklyReviewFailed,
)
from apps.users.models import User, decrypt_value, encrypt_value


REVIEW_JOB_TIMEOUT_SECONDS = 3600


def review_job_key(user_id: str, job_id: str) -> str:
    return f"ai-weekly-job:{user_id}:{job_id}"


def active_review_key(user_id: str) -> str:
    """Hold one account's in-flight job id so it cannot flood the shared worker."""
    return f"ai-weekly-active:{user_id}"


def release_active_review(user_id: str, job_id: str) -> None:
    cache = caches["ai_insights"]
    key = active_review_key(user_id)
    if cache.get(key) == job_id:
        cache.delete(key)


@shared_task(
    ignore_result=True,
    # The slowest review model may take 150 s; leave time to save its result.
    soft_time_limit=170,
    time_limit=180,
    expires=REVIEW_JOB_TIMEOUT_SECONDS,
)
def generate_weekly_review_task(
    user_id: str, timezone_name: str, job_id: str, model: str | None = None
) -> None:
    try:
        _generate_weekly_review(user_id, timezone_name, job_id, model)
    finally:
        release_active_review(user_id, job_id)


def _generate_weekly_review(
    user_id: str, timezone_name: str, job_id: str, model: str | None
) -> None:
    cache = caches["ai_insights"]
    selected_model = model or settings.NVIDIA_INSIGHTS_MODEL
    key = review_job_key(user_id, job_id)
    # An expired/cancelled job must not initiate a provider request.
    pending = cache.get(key)
    if not pending:
        return
    saved = WeeklyAiReview.objects.filter(pk=job_id, user_id=user_id).first()
    if saved is not None:
        cache.set(
            key,
            encrypt_value(json.dumps({"status": "ready", "result": saved.as_result()})),
            timeout=REVIEW_JOB_TIMEOUT_SECONDS,
        )
        return
    user = User.objects.filter(pk=user_id).first()
    if user is None:
        cache.delete(key)
        return
    result: dict[str, Any]
    try:
        api_key = (
            decrypt_value(user.ai_api_key_encrypted)
            if user.ai_api_key_encrypted
            else settings.NVIDIA_API_KEY
        )
        if not api_key:
            raise ValueError("No configured key")
        snapshot = json.loads(decrypt_value(pending))["snapshot"]
        review = generate_weekly_review(snapshot, api_key=api_key, model=selected_model)
        result = {
            "status": "ready",
            "result": {
                "id": job_id,
                "snapshot": snapshot,
                "review": review,
                "generated_at": timezone.now().isoformat(),
                "model": selected_model,
            },
        }
    except WeeklyReviewFailed as error:
        result = {"status": "failed", "detail": str(error.detail)}
    except SoftTimeLimitExceeded, ValueError:
        result = {"status": "failed", "detail": str(WeeklyReviewFailed.default_detail)}
    if result["status"] == "ready":
        with transaction.atomic():
            owner = User.objects.select_for_update().filter(pk=user_id).first()
            if owner is None:
                cache.delete(key)
                return
            payload = result["result"]
            WeeklyAiReview.objects.get_or_create(
                pk=job_id,
                user=owner,
                defaults={
                    "model": selected_model,
                    "timeframe": payload["snapshot"].get("timeframe", "week"),
                    "timezone": timezone_name,
                    "period_start": payload["snapshot"]["period"]["from"],
                    "period_end": payload["snapshot"]["period"]["to"],
                    "generated_at": payload["generated_at"],
                    "result_encrypted": encrypt_value(json.dumps(payload)),
                },
            )
    if User.objects.filter(pk=user_id).exists():
        cache.set(key, encrypt_value(json.dumps(result)), timeout=REVIEW_JOB_TIMEOUT_SECONDS)
    else:
        cache.delete(key)
