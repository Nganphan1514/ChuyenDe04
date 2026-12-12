import { useEffect, useState } from "react";
import { api } from "../services/api";

export default function AlertSnapshot({ filename }) {
  const [image, setImage] = useState(null);
  const [error, setError] = useState(false);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    let imageUrl;
    api.get(`/snapshots/${encodeURIComponent(filename)}`, { responseType: "blob", signal: controller.signal })
      .then(({ data }) => {
        if (controller.signal.aborted) return;
        imageUrl = URL.createObjectURL(data);
        setImage(imageUrl);
      })
      .catch(() => {
        if (!controller.signal.aborted) setError(true);
      });
    return () => {
      controller.abort();
      if (imageUrl) URL.revokeObjectURL(imageUrl);
    };
  }, [filename, attempt]);

  if (error) return (
    <>
      <p className="mt-2 text-sm text-red-300" role="alert">Không thể tải ảnh cảnh báo.</p>
      <button className="min-h-11 rounded-lg border border-line px-3 text-sm font-semibold hover:bg-modal" type="button" onClick={() => { setError(false); setImage(null); setAttempt((value) => value + 1); }}>Thử lại</button>
    </>
  );
  if (!image) return <p className="mt-2 text-sm text-muted" role="status">Đang tải ảnh…</p>;
  return <img className="mt-2 max-h-64 w-full rounded-xl bg-modal object-contain" src={image} alt="Ảnh tại thời điểm cảnh báo" onError={() => setError(true)} />;
}
