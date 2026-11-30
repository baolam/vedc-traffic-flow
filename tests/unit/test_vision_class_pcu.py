"""Mixed traffic: queue_vehicles in passenger-car units (motorbike = 0.3 car) when VISION_CLASS_PCU is set.

Unset, every detected vehicle still counts 1 (old behaviour). The weights follow the detector's class ids,
so the detector must report one class id per returned box.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT_DIR = Path(__file__).resolve().parents[2]
VISION_DIR = ROOT_DIR / "services" / "vision"
if str(VISION_DIR) not in sys.path:
    sys.path.insert(0, str(VISION_DIR))

cv2 = pytest.importorskip("cv2")

from vision.detector import VehicleDetector  # noqa: E402
from vision.engine import parse_class_pcu  # noqa: E402
from vision.metrics_extractor import MetricsExtractor  # noqa: E402


def _two_class_output():
    """YOLOv8 tensor (1, 6, N): cx, cy, w, h, score car, score motorbike for 3 well-separated boxes."""
    rows = [
        (100, 100, 40, 20, 0.9, 0.05),   # car
        (300, 100, 20, 10, 0.1, 0.8),    # motorbike
        (500, 100, 20, 10, 0.05, 0.7),   # motorbike
    ]
    return np.asarray(rows, dtype=np.float32).T[None]


def test_detector_reports_one_class_id_per_box():
    det = VehicleDetector(num_classes=2, vehicle_classes=(0, 1))
    frame_shape = (640, 640, 3)
    boxes = det.postprocess([_two_class_output()], frame_shape, (1.0, 0, 0))
    assert len(boxes) == 3
    assert len(det.last_class_ids) == 3
    by_x = dict(zip((b[0] for b in boxes), det.last_class_ids))
    assert by_x[80] == 0 and by_x[290] == 1 and by_x[490] == 1


def test_metrics_queue_is_pcu_sum_when_weights_given():
    m = MetricsExtractor()
    boxes = [(0, 0, 10, 10), (20, 0, 5, 5), (30, 0, 5, 5)]
    row = m.compute_approach_metrics("J1_N_IN", boxes, roi_area=1000.0, vehicle_weights=[1.0, 0.3, 0.3],
                                     timestamp_s=1.0)
    assert row["queue_vehicles"] == pytest.approx(1.6)


def test_metrics_queue_counts_boxes_without_weights():
    m = MetricsExtractor()
    row = m.compute_approach_metrics("J1_N_IN", [(0, 0, 10, 10), (20, 0, 5, 5)], roi_area=1000.0, timestamp_s=1.0)
    assert row["queue_vehicles"] == 2.0


@pytest.mark.parametrize("text,expected", [("", None), ("1.0,0.3", (1.0, 0.3)), (" 1 , 0.25 ", (1.0, 0.25))])
def test_parse_class_pcu(text, expected):
    assert parse_class_pcu(text) == expected


@pytest.mark.parametrize("text", ["1.0,-0.3", "a,b", "1.0,,0.3"])
def test_parse_class_pcu_rejects_bad_values(text):
    with pytest.raises(ValueError):
        parse_class_pcu(text)
