"""Export a trained YOLO11 checkpoint to the static ONNX format the vision
service's OpenCV-dnn detector expects (see services/vision/vision/detector.py:
raw YOLOv8/11 head, no NMS baked in, fixed imgsz matching DETECTOR_INPUT_SIZE).

Run from repo root:
    .venv/Scripts/python.exe experiments/yolo11-vehicle-finetune/export_onnx.py \
        --weights experiments/yolo11-vehicle-finetune/runs/yolo11n_vehicle/weights/best.pt
"""
import argparse
from pathlib import Path

from ultralytics import YOLO

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--weights",
        default=str(HERE / "runs" / "yolo11n_vehicle" / "weights" / "best.pt"),
    )
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--out", default=str(HERE / "export" / "yolo11n_vehicle.onnx"))
    args = parser.parse_args()

    model = YOLO(args.weights)
    exported = model.export(
        format="onnx",
        imgsz=args.imgsz,
        batch=1,
        dynamic=False,
        simplify=True,
        nms=False,
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Path(exported).replace(out_path)
    print(f"Exported ONNX -> {out_path}")


if __name__ == "__main__":
    main()
