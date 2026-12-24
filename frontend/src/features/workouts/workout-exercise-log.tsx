import { useState, type PointerEvent } from "react";
import { Modal } from "../../components/modal";
import * as api from "./workout-api";
import { useDragReorder } from "./use-drag-reorder";
import { setLabel, type RunAction } from "./workout-navigation";

export function WorkoutExerciseLog({
  workout: w,
  busy,
  run,
  onOpen,
  selecting = false,
  navigation = false,
  currentExerciseId,
  onDone,
}: {
  workout: api.Workout;
  busy: boolean;
  run: RunAction;
  onOpen: (id: string) => void;
  selecting?: boolean;
  navigation?: boolean;
  currentExerciseId?: string;
  onDone?: () => void;
}) {
  const [active, setActive] = useState(false);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [confirm, setConfirm] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const { attachList, ...order } = useDragReorder({
    ids: w.exercises.map((item) => item.id),
    idAttribute: "exercise-id",
    disabled: busy || pending || w.is_finished,
    run,
    save: (next, expected) =>
      api.actOnWorkoutExercises(w.id, {
        action: "reorder",
        exercise_ids: next,
        expected_order: expected,
      }),
  });
  const mode = active || selecting || navigation;
  const locked = busy || pending || order.pending;
  const exercises = order.order.map(
    (id) => w.exercises.find((item) => item.id === id)!,
  );
  const selectedItems = exercises.filter((item) => selected.has(item.id));
  const ids = order.order;
  const shownError = error || order.error;
  function finish() {
    order.reset();
    setActive(false);
    setSelected(new Set());
    setError("");
    onDone?.();
  }
  function toggle(id: string) {
    setSelected((current) => {
      const next = new Set(current);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }
  function beginHold(event: PointerEvent<HTMLButtonElement>, id: string) {
    if (mode && !navigation) return;
    // Navigation rows lift for dragging; overview rows enter selection instead.
    order.beginHold(
      event,
      id,
      navigation
        ? undefined
        : () => {
            setActive(true);
            setSelected(new Set([id]));
          },
    );
  }
  return (
    <div
      className={`workout-exercise-log${navigation ? " workout-navigation-log" : ""}`}
      onKeyDown={(event) => {
        if (
          event.key === "Escape" &&
          mode &&
          !navigation &&
          !locked &&
          !confirm
        ) {
          event.preventDefault();
          finish();
        }
      }}
    >
      {mode && !navigation && (
        <div
          role="toolbar"
          aria-label="Selected exercises"
          className="workout-selection-toolbar"
        >
          <strong>
            {selectedItems.length}{" "}
            {selectedItems.length === 1 ? "exercise" : "exercises"} selected
          </strong>
          <button
            disabled={locked || w.is_finished}
            onClick={() =>
              setSelected(
                new Set(selectedItems.length === ids.length ? [] : ids),
              )
            }
          >
            {selectedItems.length === ids.length
              ? "Clear selection"
              : "Select all"}
          </button>
          <button
            className="workout-danger"
            disabled={locked || w.is_finished || !selectedItems.length}
            onClick={() => {
              setError("");
              setConfirm(true);
            }}
          >
            Delete selected
          </button>
          <button disabled={locked} onClick={finish}>
            Done
          </button>
        </div>
      )}
      {mode && !navigation && (
        <p className="workout-note">
          Tap to select · Drag a handle to reorder · Focus a handle and use ↑ /
          ↓
        </p>
      )}
      {shownError && !confirm && <p role="alert">{shownError}</p>}
      {(pending || order.pending) && <p role="status">Saving workout…</p>}
      <div className="workout-home-exercises" ref={attachList}>
        {exercises.map((item) => (
          <div
            key={item.id}
            data-exercise-id={item.id}
            className={`workout-home-exercise${item.group_name ? " workout-group-mark" : ""}${(navigation ? currentExerciseId === item.id : mode && selected.has(item.id)) ? " is-selected" : ""}${order.rowClass(item.id)}`}
            style={{
              borderInlineStartColor: item.group_name
                ? (item.group_colour ?? "#007f68")
                : undefined,
              ...order.rowStyle(item.id),
            }}
          >
            <button
              className="workout-home-exercise-link"
              aria-label={`${navigation ? "Switch to" : mode ? "Select" : "Open"} ${item.exercise_name}`}
              aria-pressed={
                navigation
                  ? currentExerciseId === item.id
                  : mode
                    ? selected.has(item.id)
                    : undefined
              }
              aria-describedby={navigation ? undefined : `home-sets-${item.id}`}
              disabled={locked}
              onPointerDown={(event) => beginHold(event, item.id)}
              onPointerUp={() => {
                order.cancelHold();
                if (navigation && order.dragging()) order.drop();
              }}
              onPointerCancel={order.pointerLost}
              onPointerLeave={() => {
                if (!order.dragging()) order.cancelHold();
              }}
              onPointerMove={order.trackPointer}
              onContextMenu={(event) => {
                if (navigation) {
                  event.preventDefault();
                  return;
                }
                if (!locked && !w.is_finished) {
                  event.preventDefault();
                  setActive(true);
                  setSelected((current) => new Set([...current, item.id]));
                }
              }}
              onKeyDown={(event) => {
                if (
                  event.key === "F10" &&
                  event.shiftKey &&
                  !w.is_finished &&
                  !locked
                ) {
                  event.preventDefault();
                  if (navigation) {
                    event.currentTarget.parentElement
                      ?.querySelector<HTMLButtonElement>(".workout-drag-handle")
                      ?.focus();
                    return;
                  }
                  setActive(true);
                  setSelected(new Set([item.id]));
                }
              }}
              onClick={() => {
                if (order.consumeHeldClick(item.id)) return;
                if (navigation) onOpen(item.id);
                else if (mode) toggle(item.id);
                else onOpen(item.id);
              }}
            >
              {navigation ? (
                <>
                  <strong>{item.exercise_name}</strong>
                  <small>
                    {item.sets.length} {item.sets.length === 1 ? "set" : "sets"}
                  </small>
                </>
              ) : (
                <>
                  <span className="workout-home-exercise-heading">
                    <strong>{item.exercise_name}</strong>
                  </span>
                  {item.group_name && (
                    <span className="workout-badge">{item.group_name}</span>
                  )}
                  <span
                    id={`home-sets-${item.id}`}
                    className="workout-home-sets"
                  >
                    {item.sets.map((set, i) => (
                      <span
                        className={`workout-home-set-row${item.tracking_type === "strength" ? " is-strength" : ""}`}
                        key={set.id}
                      >
                        <span className="visually-hidden">Set {i + 1}</span>
                        {item.tracking_type === "strength" ? (
                          <>
                            <strong>
                              {set.weight == null ? "—" : Number(set.weight)}{" "}
                              <small>{item.weight_unit}</small>
                            </strong>
                            <span>
                              <b>{set.reps ?? "—"}</b> <small>reps</small>
                            </span>
                          </>
                        ) : (
                          <strong>{setLabel(item, set)}</strong>
                        )}
                        <span
                          className={`visually-hidden workout-home-set-status workout-status--${set.is_completed ? "completed" : "planned"}`}
                        >
                          {set.is_completed ? "Completed" : "Planned"}
                        </span>
                        {set.comment && (
                          <span className="visually-hidden workout-home-set-comment">
                            {set.comment}
                          </span>
                        )}
                      </span>
                    ))}
                    {!item.sets.length && (
                      <span className="workout-note">No sets yet</span>
                    )}
                  </span>
                </>
              )}
            </button>
            {mode && (
              <button
                className="workout-drag-handle"
                aria-label={`Reorder ${item.exercise_name}`}
                disabled={locked || w.is_finished}
                title="Drag to reorder, or use arrow keys"
                onPointerDown={(event) => order.startDrag(event, item.id)}
                onPointerMove={order.moveDrag}
                onPointerUp={order.drop}
                onPointerCancel={order.pointerLost}
                onLostPointerCapture={order.pointerLost}
                onKeyDown={(event) => order.moveByKey(event, item.id)}
              >
                <span aria-hidden="true">↕</span>
              </button>
            )}
          </div>
        ))}
      </div>
      {confirm && (
        <Modal
          labelledBy={`delete-exercises-${w.id}`}
          busy={locked}
          onClose={() => setConfirm(false)}
        >
          <h2 id={`delete-exercises-${w.id}`}>Delete selected exercises?</h2>
          <p>
            Remove {selectedItems.length}{" "}
            {selectedItems.length === 1 ? "exercise" : "exercises"} and all
            their sets from this workout? Your library and other workouts are
            kept.
          </p>
          <ul>
            {selectedItems.map((item) => (
              <li key={item.id}>
                {item.exercise_name} · {item.sets.length} sets
              </li>
            ))}
          </ul>
          {error && <p role="alert">{error}</p>}
          <div className="workout-actions">
            <button
              className="workout-danger"
              disabled={locked || !selectedItems.length || w.is_finished}
              onClick={() => {
                setPending(true);
                setError("");
                run(async () => {
                  try {
                    await api.actOnWorkoutExercises(w.id, {
                      action: "delete",
                      exercise_ids: selectedItems.map((item) => item.id),
                    });
                    setConfirm(false);
                    finish();
                  } catch (reason) {
                    setError(
                      reason instanceof Error
                        ? reason.message
                        : "Exercises couldn't be deleted. Please retry.",
                    );
                  } finally {
                    setPending(false);
                  }
                });
              }}
            >
              Confirm exercise deletion
            </button>
            <button disabled={locked} onClick={() => setConfirm(false)}>
              Cancel
            </button>
          </div>
        </Modal>
      )}
    </div>
  );
}
