"""Scenarios: exercise moves, atomic set reorder, preservation, auth and closed sessions."""

import pytest
from rest_framework.test import APIClient

from apps.users.models import User
from apps.workouts.models import (
    Exercise,
    ExerciseCategory,
    Workout,
    WorkoutExercise,
    WorkoutSet,
)

pytestmark = pytest.mark.django_db
BASE = "/api/v1/workouts/"


def fixture() -> tuple[APIClient, Workout, list[WorkoutExercise]]:
    user = User.objects.create_user(
        email="ordering@example.com", password="password-123"
    )
    client = APIClient()
    client.force_authenticate(user)
    category = ExerciseCategory.objects.create(user=user, name="Back")
    exercise = Exercise.objects.create(category=category, name="Row")
    workout = Workout.objects.create(user=user, performed_on="2026-10-02")
    items = [
        WorkoutExercise.objects.create(
            workout=workout,
            exercise=exercise,
            exercise_name=f"Row {n}",
            category_name="Back",
            tracking_type="strength",
            display_order=n * 10,
        )
        for n in range(1, 4)
    ]
    return client, workout, items


def test_move_exercise_up_persists_adjacent_order() -> None:
    client, workout, items = fixture()
    workout.exercises.update(group_name="Circuit", group_colour="#db2777")
    before = list(
        workout.exercises.values(
            "id",
            "exercise_id",
            "exercise_name",
            "tracking_type",
            "weight_unit",
            "distance_unit",
            "group_name",
            "group_colour",
        )
    )
    response = client.post(
        BASE + f"session-exercises/{items[2].pk}/move/",
        {"direction": "up"},
        format="json",
    )
    assert response.status_code == 200
    expected = [str(items[n].pk) for n in (0, 2, 1)]
    assert [i["id"] for i in response.json()["exercises"]] == expected
    saved = client.get(BASE + f"sessions/{workout.pk}/").json()
    assert [i["id"] for i in saved["exercises"]] == expected
    after = list(
        workout.exercises.values(
            "id",
            "exercise_id",
            "exercise_name",
            "tracking_type",
            "weight_unit",
            "distance_unit",
            "group_name",
            "group_colour",
        )
    )
    assert sorted(before, key=lambda row: row["id"]) == sorted(
        after, key=lambda row: row["id"]
    )


@pytest.mark.parametrize("direction", ["up", "down"])
def test_move_boundaries_are_no_ops_and_other_direction_works(direction: str) -> None:
    client, workout, items = fixture()
    rows = items
    target = rows[0] if direction == "up" else rows[-1]
    orders = [r.display_order for r in rows]
    url = BASE + f"session-exercises/{target.pk}/move/"
    assert client.post(url, {"direction": direction}, format="json").status_code == 200
    for row, order in zip(rows, orders):
        row.refresh_from_db()
        assert row.display_order == order
    opposite = "down" if direction == "up" else "up"
    assert client.post(url, {"direction": opposite}, format="json").status_code == 200
    for row in rows:
        row.refresh_from_db()
    expected = (
        [rows[1], rows[0], rows[2]]
        if direction == "up"
        else [rows[0], rows[2], rows[1]]
    )
    assert sorted(rows, key=lambda r: r.display_order) == expected


def test_moves_validate_auth_owner_and_finished_state() -> None:
    client, workout, items = fixture()
    url = BASE + f"session-exercises/{items[1].pk}/move/"
    assert APIClient().post(url, {"direction": "up"}, format="json").status_code == 401
    foreign = User.objects.create_user(
        email="foreign@example.com", password="password-123"
    )
    other = APIClient()
    other.force_authenticate(foreign)
    assert other.post(url, {"direction": "up"}, format="json").status_code == 404
    for body in ({}, {"direction": "left"}, {"direction": "up", "display_order": 1}):
        assert client.post(url, body, format="json").status_code == 400
    workout.is_finished = True
    workout.save()
    assert client.post(url, {"direction": "up"}, format="json").status_code == 400
    workout.is_finished = False
    workout.save()
    assert client.post(url, {"direction": "up"}, format="json").status_code == 200


def sets_fixture() -> tuple[APIClient, Workout, WorkoutExercise, list[WorkoutSet]]:
    client, workout, items = fixture()
    sets = [
        WorkoutSet.objects.create(
            workout_exercise=items[0],
            display_order=(n + 1) * 10,
            weight=60 + n * 5,
            reps=8 - n,
            comment=f"Note {n}",
            is_completed=n % 2 == 0,
        )
        for n in range(4)
    ]
    return client, workout, items[0], sets


def reorder_url(item: WorkoutExercise) -> str:
    return BASE + f"session-exercises/{item.pk}/sets/reorder/"


def saved_set_ids(workout: Workout) -> list[str]:
    return [
        str(pk)
        for pk in WorkoutSet.objects.filter(workout_exercise__workout=workout)
        .order_by("display_order", "id")
        .values_list("pk", flat=True)
    ]


def test_reorder_sets_moves_one_set_and_preserves_performance_fields() -> None:
    client, workout, item, sets = sets_fixture()
    before = {s.pk: (s.weight, s.reps, s.comment, s.is_completed) for s in sets}
    expected = [str(s.pk) for s in sets]
    moved = [expected[n] for n in (0, 3, 1, 2)]

    response = client.post(
        reorder_url(item),
        {"set_ids": moved, "expected_order": expected},
        format="json",
    )

    assert response.status_code == 200
    assert [s["id"] for s in response.json()["exercises"][0]["sets"]] == moved
    assert saved_set_ids(workout) == moved
    for s in sets:
        s.refresh_from_db()
        assert (s.weight, s.reps, s.comment, s.is_completed) == before[s.pk]


def test_reorder_sets_rejects_a_stale_order_without_changes() -> None:
    client, workout, item, sets = sets_fixture()
    current = [str(s.pk) for s in sets]
    stale = [current[n] for n in (1, 0, 2, 3)]

    response = client.post(
        reorder_url(item),
        {"set_ids": list(reversed(current)), "expected_order": stale},
        format="json",
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Set order changed. Refresh before reordering."
    assert saved_set_ids(workout) == current


def test_reorder_sets_requires_every_set_exactly_once() -> None:
    client, workout, item, sets = sets_fixture()
    current = [str(s.pk) for s in sets]
    other_item_set = WorkoutSet.objects.create(
        workout_exercise=WorkoutExercise.objects.exclude(pk=item.pk).first(),
        weight=50,
        reps=5,
    )
    invalid_orders = [
        current[:3],
        [current[0], current[0], current[1], current[2]],
        [*current[:3], str(other_item_set.pk)],
    ]

    for set_ids in invalid_orders:
        response = client.post(
            reorder_url(item),
            {"set_ids": set_ids, "expected_order": current},
            format="json",
        )
        assert response.status_code == 400, set_ids

    assert saved_set_ids(workout)[:4] == current


def test_reorder_sets_validates_auth_owner_input_and_finished_state() -> None:
    client, workout, item, sets = sets_fixture()
    current = [str(s.pk) for s in sets]
    body = {"set_ids": list(reversed(current)), "expected_order": current}
    url = reorder_url(item)
    assert APIClient().post(url, body, format="json").status_code == 401
    other = APIClient()
    other.force_authenticate(
        User.objects.create_user(email="foreign@example.com", password="password-123")
    )
    assert other.post(url, body, format="json").status_code == 404
    for invalid in ({}, {"set_ids": current}, {**body, "display_order": 1}):
        assert client.post(url, invalid, format="json").status_code == 400
    workout.is_finished = True
    workout.save()
    assert client.post(url, body, format="json").status_code == 400
    assert saved_set_ids(workout) == current
