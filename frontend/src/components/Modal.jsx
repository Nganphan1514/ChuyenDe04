import { useEffect, useId, useRef } from "react";

export default function Modal({ title, onClose, closeDisabled = false, children }) {
  const ref = useRef(null);
  const titleId = useId();

  useEffect(() => {
    const dialog = ref.current;
    dialog.showModal();
    return () => dialog.close();
  }, []);

  return (
    <dialog
      ref={ref}
      aria-labelledby={titleId}
      className="m-auto max-h-[90dvh] w-[calc(100%_-_2rem)] max-w-lg overflow-y-auto rounded-2xl border border-line bg-card p-4 text-ink backdrop:bg-black/70 sm:p-6"
      onCancel={(event) => { event.preventDefault(); if (!closeDisabled) onClose(); }}
    >
      <div className="mb-4 flex items-center justify-between gap-2">
        <h2 id={titleId} className="min-w-0 break-words text-lg font-semibold">{title}</h2>
        <button type="button" className="min-h-11 shrink-0 rounded-lg border border-line px-3 text-sm hover:bg-modal" disabled={closeDisabled} onClick={onClose}>Đóng</button>
      </div>
      {children}
    </dialog>
  );
}
