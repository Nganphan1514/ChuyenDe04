"""Clean un-annotated JPEG snapshot capture for Edge violation events."""
from pathlib import Path
from typing import Optional

import cv2
import numpy as np


def save_violation_snapshot(frame_bgr: np.ndarray, event_id: str, output_dir: str) -> Optional[str]:
    """Encode raw BGR frame as JPEG to output_dir/snap_<event_id>.jpg. Returns file path or None."""
    if frame_bgr is None or frame_bgr.size == 0:
        return None
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    file_path = target_dir / f"snap_{event_id}.jpg"
    ok = cv2.imwrite(str(file_path), frame_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
    return str(file_path) if ok else None
