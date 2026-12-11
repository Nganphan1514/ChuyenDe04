import { useEffect, useId, useRef, useState } from "react";
import { api } from "../services/api";
import AdminDialog from "./AdminDialog";

const sample = "000000000001||Nguyễn Văn Mẫu|15051995|Nam|Đà Nẵng|10012022";
const button = "min-h-11 rounded-lg border border-line px-3 py-2 text-sm font-semibold hover:bg-modal disabled:opacity-60";

export default function QrCccdScannerModal({ onClose, onParsed }) {
  const readerId = `cccd-qr-${useId().replace(/[^a-z0-9-]/gi, "")}`;
  const [raw, setRaw] = useState("");
  const [camera, setCamera] = useState("idle");
  const [cameraError, setCameraError] = useState("");
  const [parseError, setParseError] = useState("");
  const [parsing, setParsing] = useState(false);
  const mounted = useRef(false);
  const scannerTask = useRef(null);
  const parseRequest = useRef(null);

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
      parseRequest.current?.abort();
      // A camera opened after the dialog closed must be stopped too.
      scannerTask.current?.then(async (scanner) => {
        if (!scanner) return;
        try {
          await scanner.stop();
        } finally {
          scanner.clear();
        }
      }).catch(() => {});
    };
  }, []);

  async function parse(value) {
    const rawQr = value.trim();
    if (parseRequest.current || !mounted.current) return;
    if (rawQr.length < 10) {
      setParseError("Hãy dán nội dung mã QR CCCD trước khi điền thông tin.");
      return;
    }
    const controller = new AbortController();
    parseRequest.current = controller;
    setParsing(true);
    setParseError("");
    try {
      const { data } = await api.post("/drivers/parse-cccd-qr", { raw_qr: rawQr }, { signal: controller.signal });
      if (mounted.current) onParsed(data);
    } catch (error) {
      if (mounted.current) {
        setParseError(error.response?.status === 422
          ? "Mã QR CCCD không hợp lệ. Hãy kiểm tra chuỗi đã dán hoặc nhập tay."
          : "Không thể đọc thông tin CCCD lúc này. Hãy thử lại.");
      }
    } finally {
      parseRequest.current = null;
      if (mounted.current) setParsing(false);
    }
  }

  function startCamera() {
    if (scannerTask.current) return;
    if (!navigator.mediaDevices?.getUserMedia) {
      setCameraError("Trình duyệt không thể mở camera ở địa chỉ này. Hãy dán chuỗi QR hoặc nhập tay.");
      return;
    }
    setCamera("starting");
    setCameraError("");
    let scanner;
    scannerTask.current = import("html5-qrcode").then(async ({ Html5Qrcode, Html5QrcodeSupportedFormats }) => {
      if (!mounted.current) return null;
      scanner = new Html5Qrcode(readerId, { formatsToSupport: [Html5QrcodeSupportedFormats.QR_CODE] });
      let lastRead = "";
      await scanner.start(
        { facingMode: "environment" },
        { fps: 8, qrbox: (width, height) => {
          const size = Math.floor(Math.min(width, height) * 0.72);
          return { width: size, height: size };
        } },
        (decoded) => {
          if (!mounted.current || parseRequest.current || decoded === lastRead) return;
          lastRead = decoded;
          setRaw(decoded);
          parse(decoded);
        },
      );
      if (mounted.current) setCamera("running");
      return scanner;
    }).catch(() => {
      try {
        scanner?.clear();
      } catch {
        // The dialog may already have been removed.
      }
      if (mounted.current) {
        setCamera("idle");
        setCameraError("Không thể mở camera. Kiểm tra quyền camera, hoặc dùng chuỗi QR và nhập tay.");
      }
      scannerTask.current = null;
      return null;
    });
  }

  return (
    <AdminDialog title="Quét QR CCCD" onClose={onClose}>
      <div className="space-y-3">
        {camera === "idle" && <button type="button" className={button} onClick={startCamera}>Mở camera</button>}
        {camera === "starting" && <p role="status" className="text-sm text-muted">Đang mở camera…</p>}
        <div id={readerId} className="w-full overflow-hidden rounded-xl" />
        {cameraError && <p role="alert" className="text-sm text-amber-300">{cameraError}</p>}
        <form className="space-y-3" onSubmit={(event) => { event.preventDefault(); parse(raw); }}>
          <label className="block text-sm">
            Nội dung mã QR CCCD
            <textarea
              className="mt-2 block w-full rounded-lg border border-line bg-modal px-3 py-2 text-base"
              rows={3} value={raw} maxLength={1000} onChange={(event) => setRaw(event.target.value)}
            />
          </label>
          {parseError && <p role="alert" className="text-sm text-red-300">{parseError}</p>}
          <div className="flex flex-wrap gap-2">
            <button type="submit" className={button} disabled={parsing}>{parsing ? "Đang đọc…" : "Điền thông tin"}</button>
            <button type="button" className={button} disabled={parsing} onClick={() => { setRaw(sample); setParseError(""); }}>Dùng chuỗi mẫu</button>
            <button type="button" className={button} onClick={onClose}>Nhập tay</button>
          </div>
        </form>
      </div>
    </AdminDialog>
  );
}
