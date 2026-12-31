import { onBeforeUnmount, onMounted, type Ref } from "vue";

export function useBentoGlow(root: Ref<HTMLElement | null>) {
  let frame = 0;
  let enabled = false;
  let waveTimer = 0;

  function canGlow() {
    return (
      window.matchMedia("(hover: hover) and (pointer: fine)").matches &&
      !window.matchMedia("(prefers-reduced-motion: reduce)").matches
    );
  }

  function cards() {
    return [...(root.value?.querySelectorAll<HTMLElement>(".magic-card") ?? [])];
  }

  function paint(event: PointerEvent) {
    if (!enabled) return;
    window.cancelAnimationFrame(frame);
    frame = window.requestAnimationFrame(() => {
      for (const card of cards()) {
        const rect = card.getBoundingClientRect();
        const x = event.clientX - rect.left;
        const y = event.clientY - rect.top;
        const cx = rect.left + rect.width / 2;
        const cy = rect.top + rect.height / 2;
        const dist = Math.hypot(event.clientX - cx, event.clientY - cy);
        const near = Math.max(0, 1 - dist / 280);
        const inside = x >= 0 && y >= 0 && x <= rect.width && y <= rect.height;
        card.style.setProperty("--mx", `${x}px`);
        card.style.setProperty("--my", `${y}px`);
        card.style.setProperty("--near", near.toFixed(3));
        card.style.setProperty("--hot", inside ? "1" : "0");
      }
    });
  }

  function clear() {
    for (const card of cards()) {
      card.style.setProperty("--hot", "0");
      card.style.setProperty("--near", "0");
    }
  }

  function wave(event: PointerEvent) {
    const card = (event.target as HTMLElement | null)?.closest<HTMLElement>(".magic-card");
    if (!card || !root.value?.contains(card)) return;
    const rect = card.getBoundingClientRect();
    card.style.setProperty("--wx", `${event.clientX - rect.left}px`);
    card.style.setProperty("--wy", `${event.clientY - rect.top}px`);
    card.classList.remove("is-wave");
    void card.offsetWidth;
    card.classList.add("is-wave");
    window.clearTimeout(waveTimer);
    waveTimer = window.setTimeout(() => card.classList.remove("is-wave"), 620);
  }

  onMounted(() => {
    enabled = canGlow();
    window.addEventListener("pointerdown", wave);
    if (!enabled) return;
    window.addEventListener("pointermove", paint, { passive: true });
    window.addEventListener("pointerleave", clear);
  });

  onBeforeUnmount(() => {
    window.cancelAnimationFrame(frame);
    window.clearTimeout(waveTimer);
    window.removeEventListener("pointerdown", wave);
    window.removeEventListener("pointermove", paint);
    window.removeEventListener("pointerleave", clear);
  });
}
