import { onBeforeUnmount, onMounted, type Ref } from "vue";

export function useBentoGlow(root: Ref<HTMLElement | null>) {
  let frame = 0;
  let enabled = false;

  function canGlow() {
    return (
      window.matchMedia("(hover: hover) and (pointer: fine)").matches &&
      !window.matchMedia("(prefers-reduced-motion: reduce)").matches
    );
  }

  function cards() {
    return [...(root.value?.querySelectorAll<HTMLElement>(".bento-glow") ?? [])];
  }

  function paint(event: PointerEvent) {
    if (!enabled) return;
    window.cancelAnimationFrame(frame);
    frame = window.requestAnimationFrame(() => {
      for (const card of cards()) {
        const rect = card.getBoundingClientRect();
        const x = event.clientX - rect.left;
        const y = event.clientY - rect.top;
        const inside = x >= 0 && y >= 0 && x <= rect.width && y <= rect.height;
        card.style.setProperty("--mx", `${x}px`);
        card.style.setProperty("--my", `${y}px`);
        card.style.setProperty("--hot", inside ? "1" : "0");
      }
    });
  }

  function clear() {
    for (const card of cards()) card.style.setProperty("--hot", "0");
  }

  onMounted(() => {
    enabled = canGlow();
    if (!enabled) return;
    window.addEventListener("pointermove", paint, { passive: true });
    window.addEventListener("pointerleave", clear);
  });

  onBeforeUnmount(() => {
    window.cancelAnimationFrame(frame);
    window.removeEventListener("pointermove", paint);
    window.removeEventListener("pointerleave", clear);
  });
}
