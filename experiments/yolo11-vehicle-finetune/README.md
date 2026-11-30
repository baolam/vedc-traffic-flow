# YOLO11 vehicle fine-tune (bus/car/motorcycle/truck)

Fine-tune `yolo11n` trên dataset Roboflow `first version.v1-2026-27-11.yolov8.zip`
(877 ảnh train, 6 ảnh valid, 4 lớp: bus/car/motorcycle/truck) và export ONNX tĩnh
để `services/vision` (OpenCV-dnn, chạy trên Raspberry Pi) load được.

Hoàn toàn tách biệt với `services/vision` runtime — không sửa code/dependency của
service đó. Dependency (torch/ultralytics/onnx) đã được cài sẵn vào `.venv` gốc
của repo (CPU-only, máy không có GPU đủ VRAM để train hữu ích — MX130 2GB).

## Cài đặt

Đã cài trong `.venv`: `torch` (cpu), `ultralytics`, `onnx`, `onnxslim`, `onnxruntime`.
Nếu venv khác chưa có, cài thêm:

```bash
uv pip install --python .venv/Scripts/python.exe ultralytics onnx onnxslim onnxruntime
```

## Dataset

`dataset/` là nội dung giải nén từ zip gốc, `data.yaml` đã được sửa lại path
tương đối (zip gốc của Roboflow dùng `../train/images`, sai nếu đặt `data.yaml`
ngay tại gốc dataset).

```yaml
train: train/images
val: valid/images
nc: 4
names: ['bus', 'car', 'motorcycle', 'truck']
```

Lưu ý: tập `valid` chỉ có 6 ảnh (do Roboflow export), không có tập `test`. Số liệu
mAP trên tập valid chỉ mang tính tham khảo thô, không đủ để đánh giá chắc chắn.

## Train

```bash
.venv/Scripts/python.exe experiments/yolo11-vehicle-finetune/train.py
```

Mặc định: `yolo11n.pt` (nano, phù hợp Raspberry Pi), `imgsz=640` (khớp
`DETECTOR_INPUT_SIZE` mặc định của `services/vision`), `epochs=100`,
`patience=30` (early stop), `device=cpu`. Kết quả nằm ở
`runs/yolo11n_vehicle/weights/best.pt`.

## Export ONNX cho Raspberry Pi

```bash
.venv/Scripts/python.exe experiments/yolo11-vehicle-finetune/export_onnx.py
```

Export tĩnh (`dynamic=False`, `batch=1`, `imgsz=640`, `nms=False`) — đúng format
`detector.py` yêu cầu: raw YOLOv8/11 head `(1, 4+nc, N)`, không end-to-end/NMS.
Kết quả: `export/yolo11n_vehicle.onnx`.

## Dùng model mới trong services/vision

Model này có **4 lớp** (bus=0, car=1, motorcycle=2, truck=3), khác với model COCO
80-lớp đang dùng mặc định (`services/vision/models/yolov8n.onnx`). Để dùng model
mới, set các biến môi trường sau cho vision service (file `.env` của service đó,
không sửa trực tiếp trong repo):

```
DETECTION_MODEL_PATH=<đường dẫn tới export/yolo11n_vehicle.onnx>
DETECTOR_INPUT_SIZE=640
DETECTOR_OUTPUT_FORMAT=yolov8
DETECTOR_NUM_CLASSES=4
DETECTOR_VEHICLE_CLASSES=0,1,2,3
```

Raspberry Pi OS Bookworm (`python3-opencv` 4.6) không chạy được raw ONNX YOLOv8/11
head — cần Raspberry Pi OS Trixie (OpenCV >= 4.8), xem cảnh báo sẵn có trong
`services/vision/vision/detector.py`.
