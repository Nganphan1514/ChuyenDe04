"""Quantitative Benchmark & Latency Evaluation for SleepAlert Edge CV Pipeline.

Evaluates EyeCalibration + DrowsinessAnalyzer across 6 standardized 30-FPS driving scenarios
(synthetic biometric telemetry sequences) and measures Accuracy, Precision, Recall, F1, FPR,
and per-frame processing latency / throughput (FPS).

Run:
    python scripts/benchmark_edge_cv.py
"""
from dataclasses import dataclass
from pathlib import Path
import sys
import time
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edge_core.config.settings import SystemSettings
from edge_core.detection.analyzer import DrowsinessAnalyzer
from edge_core.detection.calibration import EyeCalibration


@dataclass
class ScenarioSpec:
    name: str
    expected_alert: bool  # True if system MUST trigger DROWSY / DISTRACTED / FATIGUED / FACE_LOST
    expected_state: str   # AWAKE | DROWSY | DISTRACTED | FATIGUED | FACE_LOST
    frames: List[Dict[str, float]]


def _build_scenarios(ear_base: float = 0.30) -> List[ScenarioSpec]:
    scenarios: List[ScenarioSpec] = []

    # 1. Normal awake driving (150 frames = 5s @ 30fps)
    scenarios.append(
        ScenarioSpec(
            name="S1_Normal_Awake",
            expected_alert=False,
            expected_state="AWAKE",
            frames=[{"face": 1, "ear": ear_base, "mar": 0.25, "pitch": 0.0, "yaw": 2.0, "v": 120.0}] * 150,
        )
    )

    # 2. Natural blinking (2 normal blinks of 0.13s = 4 frames in 5s -> PERCLOS 5.3% < 15%, no false alarm)
    blink_frames = []
    for i in range(150):
        is_blink = (30 <= i < 34) or (100 <= i < 104)
        blink_frames.append(
            {"face": 1, "ear": 0.14 if is_blink else ear_base, "mar": 0.25, "pitch": 0.0, "yaw": 0.0, "v": 115.0}
        )
    scenarios.append(
        ScenarioSpec(
            name="S2_Natural_Blinks_NoFalseAlarm",
            expected_alert=False,
            expected_state="AWAKE",
            frames=blink_frames,
        )
    )

    # 2b. Heavy slow blinks (3 slow blinks of 0.27s = 8 frames in 4.3s -> PERCLOS 18.75% >= 15% -> FATIGUED)
    heavy_blink_frames = []
    for i in range(150):
        is_blink = (20 <= i < 28) or (70 <= i < 78) or (120 <= i < 128)
        heavy_blink_frames.append(
            {"face": 1, "ear": 0.14 if is_blink else ear_base, "mar": 0.25, "pitch": 0.0, "yaw": 0.0, "v": 115.0}
        )
    scenarios.append(
        ScenarioSpec(
            name="S3_Heavy_Blinks_PERCLOS_Warn",
            expected_alert=True,
            expected_state="FATIGUED",
            frames=heavy_blink_frames,
        )
    )

    # 3. Microsleep (eyes closed continuously for 2.0s = 60 frames)
    drowsy_frames = [{"face": 1, "ear": ear_base, "mar": 0.25, "pitch": 0.0, "yaw": 0.0, "v": 110.0}] * 30
    drowsy_frames += [{"face": 1, "ear": 0.12, "mar": 0.25, "pitch": -5.0, "yaw": 0.0, "v": 110.0}] * 60
    scenarios.append(
        ScenarioSpec(
            name="S3_Microsleep_2s",
            expected_alert=True,
            expected_state="DROWSY",
            frames=drowsy_frames,
        )
    )

    # 4. Head-down distraction (pitch = -28 deg for 2.5s = 75 frames)
    distract_frames = [{"face": 1, "ear": ear_base, "mar": 0.25, "pitch": 0.0, "yaw": 0.0, "v": 110.0}] * 20
    distract_frames += [{"face": 1, "ear": ear_base, "mar": 0.25, "pitch": -28.0, "yaw": 0.0, "v": 110.0}] * 75
    scenarios.append(
        ScenarioSpec(
            name="S4_HeadDown_Distraction",
            expected_alert=True,
            expected_state="DISTRACTED",
            frames=distract_frames,
        )
    )

    # 5. Yawning fatigue (MAR = 0.72 for 25 consecutive frames)
    yawn_frames = [{"face": 1, "ear": ear_base, "mar": 0.25, "pitch": 0.0, "yaw": 0.0, "v": 110.0}] * 20
    yawn_frames += [{"face": 1, "ear": ear_base, "mar": 0.72, "pitch": 0.0, "yaw": 0.0, "v": 110.0}] * 25
    scenarios.append(
        ScenarioSpec(
            name="S5_Yawning_Fatigue",
            expected_alert=True,
            expected_state="FATIGUED",
            frames=yawn_frames,
        )
    )

    # 6. Camera occluded / face lost > 3.0s (105 frames) + low light (V_mean = 18)
    lost_frames = [{"face": 0, "ear": 0.0, "mar": 0.0, "pitch": 0.0, "yaw": 0.0, "v": 18.0}] * 105
    scenarios.append(
        ScenarioSpec(
            name="S6_FaceLost_LowLight_FailSafe",
            expected_alert=True,
            expected_state="FACE_LOST",
            frames=lost_frames,
        )
    )

    return scenarios


def run_benchmark() -> Tuple[Dict[str, float], List[Tuple[str, str, str, bool]]]:
    cfg = SystemSettings()
    calibrator = EyeCalibration(duration_seconds=3.0, threshold_ratio=0.75, default_threshold=0.22)
    t = 0.0
    for _ in range(95):
        calibrator.update(0.30, now=t)
        t += 1.0 / 30.0
    assert calibrator.is_calibrated, "Calibration failed to converge"
    ear_thresh = calibrator.ear_threshold

    scenarios = _build_scenarios(ear_base=0.30)
    tp = fp = tn = fn = 0
    total_frames = 0
    rows: List[Tuple[str, str, str, bool]] = []

    t_start = time.perf_counter()
    for sc in scenarios:
        analyzer = DrowsinessAnalyzer(cfg)
        sim_t = 0.0
        detected_state = "AWAKE"
        triggered_alert = False
        for f in sc.frames:
            res = analyzer.update(
                face_detected=bool(f["face"]),
                ear=f["ear"],
                mar=f["mar"],
                pitch=f["pitch"],
                yaw=f["yaw"],
                ear_threshold=ear_thresh,
                v_mean=f["v"],
                now=sim_t,
            )
            sim_t += 1.0 / 30.0
            total_frames += 1
            if res.face_lost:
                detected_state = "FACE_LOST"
                triggered_alert = True
            elif res.state in ("DROWSY", "DISTRACTED", "FATIGUED"):
                detected_state = res.state
                triggered_alert = True

        passed = (triggered_alert == sc.expected_alert) and (detected_state == sc.expected_state)
        rows.append((sc.name, sc.expected_state, detected_state, passed))

        if sc.expected_alert and triggered_alert:
            tp += 1
        elif not sc.expected_alert and triggered_alert:
            fp += 1
        elif not sc.expected_alert and not triggered_alert:
            tn += 1
        else:
            fn += 1

    elapsed_ms = (time.perf_counter() - t_start) * 1000.0
    avg_latency_ms = elapsed_ms / max(total_frames, 1)
    throughput_fps = (total_frames / (elapsed_ms / 1000.0)) if elapsed_ms > 0 else 0.0

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    accuracy = (tp + tn) / max(tp + tn + fp + fn, 1)

    summary = {
        "calibrated_ear_threshold": ear_thresh,
        "total_scenarios": len(scenarios),
        "total_frames": total_frames,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "fpr": fpr,
        "avg_latency_ms": avg_latency_ms,
        "throughput_fps": throughput_fps,
    }
    return summary, rows


if __name__ == "__main__":
    summary, rows = run_benchmark()
    print("=== SleepAlert Edge CV Quantitative Benchmark ===")
    print(f"Calibrated EAR threshold : {summary['calibrated_ear_threshold']:.4f}")
    print(f"Total frames evaluated   : {summary['total_frames']}")
    print(f"Avg analyzer latency     : {summary['avg_latency_ms']:.4f} ms/frame")
    print(f"Analyzer throughput      : {summary['throughput_fps']:,.0f} FPS")
    print(
        f"Accuracy={summary['accuracy']*100:.1f}% | Precision={summary['precision']*100:.1f}% | "
        f"Recall={summary['recall']*100:.1f}% | F1={summary['f1']*100:.1f}% | FPR={summary['fpr']*100:.1f}%"
    )
    print("\nScenario Results:")
    for name, exp, got, ok in rows:
        print(f"  - {name:34s} expected={exp:10s} got={got:10s} [{'PASS' if ok else 'FAIL'}]")
    if not all(r[3] for r in rows):
        sys.exit(1)
