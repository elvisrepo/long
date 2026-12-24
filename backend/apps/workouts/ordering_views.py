"""Server-side adjacent moves serialize with all other workout mutations."""

from django.db import transaction
from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.models import User
from .models import WorkoutExercise, WorkoutSet
from .serializers import WorkoutSerializer
from .views import require_open


class MoveInput(serializers.Serializer):
    direction = serializers.ChoiceField(choices=["up", "down"])

    def validate(self, attrs: dict) -> dict:
        if set(self.initial_data) - {"direction"}:
            raise ValidationError("Only direction can be supplied.")
        return attrs


def move_adjacent(rows: QuerySet, target_id: str, direction: str) -> None:
    items = list(rows.order_by("display_order", "id"))
    index = next(n for n, row in enumerate(items) if str(row.pk) == str(target_id))
    destination = index + (-1 if direction == "up" else 1)
    if not 0 <= destination < len(items):
        return
    items[index], items[destination] = items[destination], items[index]
    # Normalize ties and gaps while preserving the exact visible sequence.
    for n, row in enumerate(items, start=1):
        row.display_order = n * 10
    rows.model.objects.bulk_update(items, ["display_order"])


class MoveExerciseView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request: Request, item_id: str) -> Response:
        User.objects.select_for_update().get(pk=request.user.pk)
        item = get_object_or_404(
            WorkoutExercise.objects.select_related("workout"),
            pk=item_id,
            workout__user=request.user,
            exercise__category__user=request.user,
        )
        require_open(item.workout)
        serializer = MoveInput(data=request.data)
        serializer.is_valid(raise_exception=True)
        move_adjacent(
            item.workout.exercises.all(),
            item_id,
            serializer.validated_data["direction"],
        )
        return Response(WorkoutSerializer(item.workout).data)


class SetOrderInput(serializers.Serializer):
    set_ids = serializers.ListField(child=serializers.UUIDField(), allow_empty=False)
    expected_order = serializers.ListField(
        child=serializers.UUIDField(), allow_empty=False
    )

    def validate(self, attrs: dict) -> dict:
        if set(self.initial_data) - {"set_ids", "expected_order"}:
            raise ValidationError("Only set_ids and expected_order can be supplied.")
        if len(attrs["set_ids"]) != len(set(attrs["set_ids"])):
            raise ValidationError("Include each set once.")
        return attrs


class SetOrderView(APIView):
    """Save a complete dragged set order, rejecting orders based on stale data."""

    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request: Request, item_id: str) -> Response:
        User.objects.select_for_update().get(pk=request.user.pk)
        item = get_object_or_404(
            WorkoutExercise.objects.select_related("workout"),
            pk=item_id,
            workout__user=request.user,
            exercise__category__user=request.user,
        )
        require_open(item.workout)
        serializer = SetOrderInput(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        sets = list(item.sets.order_by("display_order", "id"))
        if data["expected_order"] != [s.pk for s in sets]:
            return Response(
                {"detail": "Set order changed. Refresh before reordering."},
                status=409,
            )
        by_id = {s.pk: s for s in sets}
        if set(data["set_ids"]) != set(by_id):
            raise ValidationError("Include every set of this exercise exactly once.")
        reordered = [by_id[set_id] for set_id in data["set_ids"]]
        for index, row in enumerate(reordered, start=1):
            row.display_order = index * 10
        WorkoutSet.objects.bulk_update(reordered, ["display_order"])
        return Response(WorkoutSerializer(item.workout).data)
