"""Fine-tune YOLO11n on the Roboflow vehicle dataset (bus/car/motorcycle/truck).

Run from repo root:
    .venv/Scripts/python.exe experiments/yolo11-vehicle-finetune/train.py
"""
import argparse
from pathlib import Path

from ultralytics import YOLO

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default=str(HERE / "dataset" / "data.yaml"))
    parser.add_argument("--base-model", default="yolo11n.pt")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--patience", type=int, default=30)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--project", default=str(HERE / "runs"))
    parser.add_argument("--name", default="yolo11n_vehicle")
    args = parser.parse_args()

    model = YOLO(args.base_model)
    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        workers=args.workers,
        patience=args.patience,
        device=args.device,
        project=args.project,
        name=args.name,
        cache=False,
        exist_ok=True,
    )


if __name__ == "__main__":
    main()
