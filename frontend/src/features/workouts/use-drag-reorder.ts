import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type CSSProperties,
  type KeyboardEvent,
  type PointerEvent,
} from "react";
import type { RunAction } from "./workout-navigation";

export type DragMotion = {
  id: string;
  offset: number;
  shifts: Record<string, number>;
  dragging: boolean;
};
type DragPointer = Pick<
  PointerEvent<HTMLElement>,
  "button" | "clientY" | "pointerId" | "currentTarget" | "preventDefault"
>;
type DragSession = {
  id: string;
  target: string;
  order: string[];
  startY: number;
  boxes: { id: string; top: number; height: number }[];
  gap: number;
  motion: DragMotion;
};

const HOLD_MS = 500;
const HOLD_SLOP_PX = 10;
const SETTLE_MS = 180;

function settleDelay() {
  const reduced = window.matchMedia?.(
    "(prefers-reduced-motion: reduce)",
  ).matches;
  return new Promise<void>((resolve) =>
    window.setTimeout(resolve, reduced ? 0 : SETTLE_MS),
  );
}

/**
 * Animated vertical drag ordering shared by workout lists. Attach `attachList` to
 * the container; rows are measured from its `[data-<idAttribute>]` elements.
 * Nothing is saved until drop, and `save` receives the complete new order with
 * the order it replaced.
 */
export function useDragReorder({
  ids,
  idAttribute,
  disabled,
  run,
  save,
}: {
  ids: string[];
  idAttribute: string;
  disabled: boolean;
  run: RunAction;
  save: (next: string[], expected: string[]) => Promise<unknown>;
}) {
  const [motion, setMotion] = useState<DragMotion | null>(null);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState<{ base: string; order: string[] } | null>(
    null,
  );
  const list = useRef<HTMLElement | null>(null);
  const drag = useRef<DragSession | null>(null);
  const hold = useRef<ReturnType<typeof setTimeout> | null>(null);
  const origin = useRef({ x: 0, y: 0 });
  const suppressClick = useRef<string | null>(null);
  const base = ids.join(",");
  // Keep the confirmed order visible until the refetched server order arrives.
  const order = saved?.base === base ? saved.order : ids;
  const blocked = disabled || pending;

  useEffect(
    () => () => {
      if (hold.current) clearTimeout(hold.current);
    },
    [],
  );
  // Browsers cancel a touch pointer once a press could become a pan, so a row
  // lifted by a touch hold follows the finger through touch events instead.
  // An uncancelable touchmove means the browser already owns the gesture (the
  // touch began mid-fling), so the lift is dropped rather than fight the scroll.
  const touchHandlers = useRef({ follow: moveDrag, release: drop, cancelDrag });
  useEffect(() => {
    touchHandlers.current = { follow: moveDrag, release: drop, cancelDrag };
  });
  // A callback ref attaches listeners whenever the list element (re)appears,
  // including after a refetch first renders it.
  const attachList = useCallback((element: HTMLElement | null) => {
    list.current = element;
    if (!element) return;
    const follow = (event: TouchEvent) => {
      if (!drag.current) return;
      if (!event.cancelable) {
        touchHandlers.current.cancelDrag();
        return;
      }
      event.preventDefault();
      const touch = event.touches[0];
      if (touch) touchHandlers.current.follow({ clientY: touch.clientY });
    };
    const release = () => {
      if (drag.current) touchHandlers.current.release();
    };
    const cancel = () => {
      if (drag.current) touchHandlers.current.cancelDrag();
    };
    element.addEventListener("touchmove", follow, { passive: false });
    element.addEventListener("touchend", release);
    element.addEventListener("touchcancel", cancel);
    return () => {
      element.removeEventListener("touchmove", follow);
      element.removeEventListener("touchend", release);
      element.removeEventListener("touchcancel", cancel);
      list.current = null;
    };
  }, []);

  function cancelHold() {
    if (hold.current) clearTimeout(hold.current);
    hold.current = null;
  }
  function cancelDrag() {
    drag.current = null;
    setMotion(null);
  }
  /** Pointer cancelled or capture lost: touch drags continue via touch events. */
  function pointerLost(event: Pick<PointerEvent<HTMLElement>, "pointerType">) {
    cancelHold();
    if (event.pointerType !== "touch" && drag.current) cancelDrag();
  }
  function reset() {
    cancelHold();
    cancelDrag();
    setError("");
  }
  function reorder(
    id: string,
    destination: string,
    expected = order,
    settling?: DragMotion,
  ) {
    if (blocked || id === destination) {
      if (settling) {
        const resting = { ...settling, dragging: false };
        setMotion(resting);
        void settleDelay().then(() =>
          setMotion((current) => (current === resting ? null : current)),
        );
      }
      return;
    }
    const next = expected.filter((value) => value !== id);
    next.splice(expected.indexOf(destination), 0, id);
    setPending(true);
    setError("");
    const landed = settling ? settleDelay() : Promise.resolve();
    run(async () => {
      try {
        await save(next, expected);
        await landed;
        setSaved({ base, order: next });
        setMotion(null);
      } catch (reason) {
        setError(
          reason instanceof Error
            ? reason.message
            : "Order couldn't be saved. Refresh and retry.",
        );
        if (settling) {
          setMotion({ ...settling, shifts: {}, offset: 0, dragging: false });
          await settleDelay();
        }
        setMotion(null);
      } finally {
        setPending(false);
      }
    });
  }
  function startDrag(event: DragPointer, id: string) {
    if (blocked || event.button > 0) return;
    event.preventDefault();
    const boxes = Array.from(
      list.current!.querySelectorAll<HTMLElement>(`[data-${idAttribute}]`),
    ).map((element) => {
      const rect = element.getBoundingClientRect();
      return {
        id: element.getAttribute(`data-${idAttribute}`)!,
        top: rect.top,
        height: rect.height,
      };
    });
    const initial = { id, offset: 0, shifts: {}, dragging: true };
    drag.current = {
      id,
      target: id,
      order,
      startY: event.clientY,
      boxes,
      gap: boxes.length > 1 ? boxes[1].top - boxes[0].top - boxes[0].height : 0,
      motion: initial,
    };
    setMotion(initial);
    event.currentTarget.setPointerCapture?.(event.pointerId);
  }
  function moveDrag(event: Pick<PointerEvent<HTMLElement>, "clientY">) {
    const current = drag.current;
    if (!current) return;
    const offset = event.clientY - current.startY;
    const source = current.boxes.find((box) => box.id === current.id)!;
    const center = source.top + source.height / 2 + offset;
    const others = current.boxes.filter((box) => box.id !== current.id);
    const index = others.filter(
      (box) => center > box.top + box.height / 2,
    ).length;
    const projected = others.map((box) => box.id);
    projected.splice(index, 0, current.id);
    current.target = current.order[projected.indexOf(current.id)];
    const shifts: Record<string, number> = {};
    let top = current.boxes[0].top;
    for (const id of projected) {
      const box = current.boxes.find((box) => box.id === id)!;
      shifts[id] = top - box.top;
      top += box.height + current.gap;
    }
    current.motion = { id: current.id, offset, shifts, dragging: true };
    setMotion(current.motion);
  }
  function drop() {
    const current = drag.current;
    drag.current = null;
    if (!current) return;
    const settling = { ...current.motion, dragging: false };
    setMotion(settling);
    reorder(current.id, current.target, current.order, settling);
  }
  /** Press and hold for 500 ms: lifts the row for dragging unless `onHold` is given. */
  function beginHold(
    event: PointerEvent<HTMLElement>,
    id: string,
    onHold?: () => void,
  ) {
    if (blocked || event.button > 0) return;
    cancelHold();
    origin.current = { x: event.clientX, y: event.clientY };
    const pointer: DragPointer = {
      button: event.button,
      clientY: event.clientY,
      pointerId: event.pointerId,
      currentTarget: event.currentTarget,
      preventDefault: () => {},
    };
    hold.current = setTimeout(() => {
      if (onHold) onHold();
      else startDrag(pointer, id);
      suppressClick.current = id;
    }, HOLD_MS);
  }
  /** Follows an active drag, or cancels a pending hold once the pointer wanders. */
  function trackPointer(
    event: Pick<PointerEvent<HTMLElement>, "clientX" | "clientY">,
  ) {
    if (drag.current) {
      moveDrag(event);
      return;
    }
    if (
      Math.hypot(
        event.clientX - origin.current.x,
        event.clientY - origin.current.y,
      ) > HOLD_SLOP_PX
    )
      cancelHold();
  }
  /** True once for the click that ends a hold, so it does not also activate the row. */
  function consumeHeldClick(id: string) {
    cancelHold();
    const held = suppressClick.current;
    suppressClick.current = null;
    return held === id;
  }
  function moveByKey(event: KeyboardEvent<HTMLElement>, id: string) {
    const step =
      event.key === "ArrowUp" ? -1 : event.key === "ArrowDown" ? 1 : 0;
    if (!step) return;
    event.preventDefault();
    const destination = order[order.indexOf(id) + step];
    if (destination) reorder(id, destination);
  }
  function rowStyle(id: string): CSSProperties {
    const lifted = motion?.dragging && motion.id === id;
    return {
      transform: motion
        ? `translate3d(0, ${lifted ? motion.offset : (motion.shifts[id] ?? 0)}px, 0)${lifted ? " scale(1.015)" : ""}`
        : undefined,
      transition: motion ? undefined : "none",
      zIndex: motion?.id === id ? 2 : undefined,
    };
  }
  function rowClass(id: string) {
    if (motion?.dragging && motion.id === id) return " is-dragging";
    return motion && !motion.dragging ? " is-settling" : "";
  }
  return {
    attachList,
    order,
    pending,
    error,
    dragging: () => drag.current !== null,
    reset,
    cancelHold,
    cancelDrag,
    pointerLost,
    startDrag,
    moveDrag,
    drop,
    beginHold,
    trackPointer,
    consumeHeldClick,
    moveByKey,
    rowStyle,
    rowClass,
  };
}
