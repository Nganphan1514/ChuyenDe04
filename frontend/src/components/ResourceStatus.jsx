import EmptyState from "./EmptyState";

export default function ResourceStatus({ resource, label, emptyMessage }) {
  if (resource.error) {
    return (
      <div className="space-y-2">
        <p role="alert" className="text-sm text-red-300">Không thể tải {label}.</p>
        <button
          type="button"
          onClick={resource.reload}
          className="min-h-11 rounded-lg border border-line px-3 py-2 text-sm font-semibold hover:bg-modal"
        >
          Thử lại
        </button>
      </div>
    );
  }
  if (resource.data === null) return <p role="status" className="text-sm text-muted">Đang tải {label}…</p>;
  if (resource.data.length === 0 && emptyMessage) return <EmptyState>{emptyMessage}</EmptyState>;
  return null;
}
