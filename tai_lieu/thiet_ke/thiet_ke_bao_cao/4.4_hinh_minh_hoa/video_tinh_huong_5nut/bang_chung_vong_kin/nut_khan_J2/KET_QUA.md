# Vòng kín: nút khẩn J2 (15/11)

Lệnh (từ `vedc-traffic-flow/`), ESP32 ảo `esp32_simulator.py`, cùng logic firmware:

```bash
DETECTOR_NUM_CLASSES=1 DETECTOR_VEHICLE_CLASSES=0 \
VIDEO_SOURCE=../thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_tinh_huong_5nut/_dau_vao_vision/video_nut_khan.mp4 \
VISION_NODE_IDS=J1,J2,J3,J4,J5 ROI_CONFIG_PATH=services/vision/rois/rois_video_5nut_1280x720.json \
FAIRNESS_STUCK_AFTER_S=0 PY=~/.cache/edgeflow-venv/bin/python \
bash src/hardware/demo/closed_loop_rehearsal.sh --topology tabletop_5nut_v1 --controller edgeflow --source vision \
  --model models/yolo11n_sa_ban.onnx --duration 44 --fault J2:safe_stop@12+14 --out <thư mục này>
```

Video bắt đầu ~4 s sau mốc log, nên `safe_stop@12+14` khớp giây 8–22 của `video_nut_khan.mp4`.

Kết quả: **RESULT: PASS** (`flow_report.txt`). J2 `device_status` là WARN đúng ý (có SAFE_STOP).

| Giây log | J2 |
|---|---|
| 12,0 | `ERR_SAFE_STOP_ENGAGED` (CRITICAL), health `SAFE_STOP` / `FLASHING_YELLOW`, đang xanh Bắc–Nam |
| 12,6–25,6 | 14 lệnh, tất cả `REJECTED` "Safe-stop is engaged" |
| 26,0 | `ERR_SAFE_STOP_RELEASED` (INFO), health `HEALTHY` / `YELLOW` |
| 30,1 | `ALL_RED` (mẫu health định kỳ) |
| 31,0 | `GREEN` Bắc–Nam (pha cũ), đúng 3 s vàng + 2 s đỏ toàn phần sau khi nhả |
| 31,6–33,5 | lệnh đổi pha bị từ chối vì chưa đủ xanh tối thiểu 5 s, rồi đổi bình thường |

J1, J3, J4, J5: PASS toàn bộ, đổi pha bình thường suốt lượt chạy. Fallback ở giây 51,6 của mọi nút là lúc graph-control dừng (cuối lượt), như các lượt trước.

Lượt đầu (thiếu `DETECTOR_NUM_CLASSES=1`) vision không chạy được nên đã xóa; lượt này là lượt hợp lệ duy nhất.
