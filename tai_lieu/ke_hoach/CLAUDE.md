# VEDC 2026: EdgeFlow AI (đội 31µF): ngữ cảnh cho Claude

File này nằm **ngoài git**, ở thư mục cha của repo, và Claude Code tự nạp cả khi làm việc bên trong `vedc-traffic-flow/`. Trả lời người dùng bằng **tiếng Việt**.

## Dự án là gì

- Cuộc thi VEDC 2026, chủ đề "AI nhúng cho hệ thống IoT thông minh". Đội **31µF**, ĐH FPT TP.HCM.
- Đề tài **EdgeFlow AI**: điều khiển đèn giao thông thích ứng trên đồ thị mạng lưới đường.
- Đường dữ liệu: camera trên sa bàn → YOLO trên Raspberry Pi 5 → MQTT → Graph-Control (MaxPressure/EdgeFlow) → 2 ESP32 điều khiển LED đèn thật. Nghiên cứu hiệu quả điều khiển chạy trên SUMO.
- Mốc thời gian:
  - Chốt số liệu: 09/10.
  - Báo cáo nội bộ xong: **11/10**.
  - Bán kết: **19–24/10** tại ĐH KHTN, 227 Nguyễn Văn Cừ. Thuyết trình 25 phút.
  - Chung kết dự kiến: 25/11 tại VKU, Đà Nẵng.
- Người dùng: **Đỗ Minh Hiển**. Cả hai báo giá đứng tên Hiển, nên Hiển chắc chắn phụ trách mua sắm phần cứng. Vai trò kỹ thuật **chưa được chốt** (plan chỉ ghi "Assign named owners internally"); nhiều khả năng là embedded vision + electronics/firmware (Module E, F, K). Người ký hồ sơ: Nguyễn Công Thịnh (GitHub `ngcthinh17`). Người viết phần lớn code: `baolam`.
- **Không nhầm với Jetson AGX Orin** trong `~/.claude/CLAUDE.md`: đó là board khác, không thuộc dự án này. Phần cứng VEDC là Raspberry Pi 5 + ESP32.

## Hướng demo từ 17/10: video đầu vào thay cho camera thật

**Quyết định của Hiển (17/10):**
- Bán kết **không lắp camera thật** để chạy demo.
- Vision đọc **file video** quay từ vị trí bao quát **cả J1 và J2**, giống thiết kế Blender.
- Ưu tiên số một: model chạy được, rồi hệ thống điều khiển đèn chạy được (video → YOLO → telemetry J1/J2 → graph-control → ESP32).
- Phương án "mỗi trụ một camera" (11/10) và "1 camera trên trụ 1 nút" (16/10) **không còn dùng cho demo**. G6 coi như đã chọn hướng "bao quát 2 ngã tư".

**Tiến độ 18/10:** đã dựng cảnh Blender 1 bạt, mô phỏng xe, render video 150 s + 60 s kiểm, nhãn và ROI (tất cả ở `thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_demo/`, xem README ở đó). **Tối 18/10:** model của đội trong git là YOLOv8n COCO gốc (recall 0% trên video); đã huấn luyện `models/yolo11n_sa_ban.onnx` (1 lớp, precision 0,988 / recall 0,990 trên video kiểm; gitignored, `sync_to_pi.sh` gửi) và chạy vòng kín với service vision thật đọc video: PASS 16/16. `video_source.py` phát đúng fps và lặp (đã kiểm, chưa commit). Còn thiếu: mọi thứ trên Pi/ESP32 thật. Xem KE_HOACH_DEPLOY.md mục 0.6 và `video_demo/README.md`. **19/10:** chạy đúng đường deploy laptop (Docker `hardware` + vision native đọc video + 2 ESP32 ảo + dashboard qua Playwright): PASS 16/16 với `edgeflow`, cả kịch bản mất camera và đổi thuật toán trực tiếp (mục 0.7). Có thêm `yolo11n_sa_ban_416/320.onnx` dự phòng nếu Pi chậm, và `services/vision/annotate_video.py` tạo video chú thích cho dashboard. Nếu đội nói có model riêng thì nó **không có trong git**, phải xin file.

**Kế hoạch đã đề xuất (phiên 17/10, người dùng dừng vì chi phí; bước 2 và 4 đã làm ngày 18/10):**
1. Thử rẻ trước: chạy `yolo11n.onnx` COCO lên ảnh render có sẵn (`thiet_ke_bao_cao/4.4_hinh_minh_hoa/renders/raw/hero.png`, `top.png`) xem có nhận ra xe Blender không. Bước này quyết định có cần huấn luyện lại.
2. Render video bằng Blender:
   - Một camera trên cao nhìn bao cả J1 và J2; tham khảo góc `hero`/`top` trong `VIEWS` của `dung_canh.py`.
   - Xe chạy qua cả hai ngã tư, mật độ khác nhau theo hướng.
   - 2–3 phút, 1280×720, render bằng EEVEE cho nhanh (cảnh hiện dùng Cycles).
3. Nếu COCO không nhận ra xe: lấy vị trí xe từ Blender để tự sinh nhãn YOLO (chiếu box 3D xuống khung hình), huấn luyện lại YOLO11n với khoảng 300–500 frame trên M1 (MPS), xuất ONNX `opset=12`, ghi sha256 vào `models/SHA256SUMS`. Model 1 lớp thì đặt `DETECTOR_NUM_CLASSES=1`, `DETECTOR_VEHICLE_CLASSES=0`.
4. ROI tự sinh: chiếu `bo_tri.roi_rect(node, appr)` lên khung hình video, giống cách `project()`/`rois_world()` trong `dung_canh.py` đã làm cho H4.4. Ghi ra JSON theo định dạng của `services/vision/rois/`.
5. Đưa vào service vision bằng `VIDEO_SOURCE=<file>`, `VISION_NODE_IDS=J1,J2`, `ROI_CONFIG_PATH=…`.
   - **Phải kiểm `services/vision/video_source.py` với file video**: phát đúng tốc độ thật theo fps của file (không đọc nhanh hết mức) và tự lặp lại khi hết video. Chưa kiểm.
   - Sau đó chạy vòng kín (`closed_loop_rehearsal.sh --source vision` với `VIDEO_SOURCE` là file, rồi ESP32 thật) và chấm bằng `flow_report.py`.

**Giới hạn phải ghi rõ trong báo cáo:**
- Video là "vòng hở": xe trong video không dừng theo đèn thật.
- Video là "render 3D mô phỏng", không phải ảnh từ camera.
- Speed/flow vẫn là ước lượng (O11).

**Tài nguyên có sẵn:**
- Blender 5.2.1 ở `/Applications/Blender.app` (không có trong PATH; gọi `/Applications/Blender.app/Contents/MacOS/Blender -b … --python …`).
- **Sa bàn thật từ 18/10 là 1 tấm bạt 1200 × 600 mm** (mục "Sa bàn in" bên dưới), không còn là tấm A0 của `bo_tri_a0.py`. Cảnh Blender đã dựng theo khổ này (J1, J2 cách nhau 600 mm); cờ `--video` bỏ camera trên trụ cho video demo, hình minh họa vẫn giữ camera trên trụ J2.
- Cảnh: `thiet_ke_bao_cao/4.4_hinh_minh_hoa/blender/sa_ban_edgeflow.blend`, dựng bằng `dung_canh.py`; bố trí và số đo ở `bo_tri.py` (bản A0, chưa sửa): J1 (−280, 0), J2 (280, 0) mm, đường 120 mm, ROI dài 200 mm, danh sách xe `CARS`, hàm `car_pose()`.
- Xe dựng bằng `linh_kien_3d.build_car()`: khối hộp 75 × 31 mm có cabin kính, bánh, đèn. Không phải mesh xe thật, nên COCO có thể không nhận ra.
- `services/vision/demo_video_pipeline.py` (baolam) đã chạy được video → YOLO → video có chú thích + JSON, dùng tham khảo được.

## Sa bàn in (từ 18/10)

- **Quyết định mới nhất của Hiển (18/10 chiều):** đội in **một tấm bạt Hiflex 1200 × 600 mm, cuộn lại được**, thay 2 tấm fomex + 2 khay. Lý do: "quan trọng nhất là mô hình chạy rồi điều khiển đèn giao thông chuẩn xác", không cần mặt cứng.
  - Hai ngã tư J1 (trái) và J2 (phải) trên cùng mặt in. Bạt trải lên bàn phẳng, cứng; thiết bị (breadboard, ESP32, Pi, X1) dán thẳng lên bạt.
  - **Mỗi trụ đứng trên 1 đế MDF 6 ly 200 × 200 mm** (bạt mềm không bắt ốc được). Tỉ số chống lật ước tính 2,8, **chưa kiểm thật**: lắp rồi phải lắc thử. Trụ 20 cm, cần đèn ở 160 mm, mặt đường và vạch giữ như `bo_tri.py`.
  - **Không còn lỗ luồn dây:** cáp W và dây P3 dán băng keo vải sát mặt bạt, vắt qua đường gần giữa bạt. Cáp W ước 0,82 m (cắt 1,0 m).
- **File in:** nằm ở `in_sa_ban/` (`SA_BAN_BAT_1200x600.pdf` khổ 1240 × 640 gồm 20 mm tràn lề để gấp viền, `PHIEU_DAT_IN.pdf`, `NHAN_DECAL_A4.pdf`, `BANG_GIOI_THIEU_A3.pdf`). Sinh lại bằng `python3 in_sa_ban/_nguon/tao_tat_ca.py` (cần Chrome headless và poppler); script tự kiểm khớp thiết bị 14/14 và khổ trang.
  - Số đo và phép kiểm nằm trong `_nguon/hinh_hoc.py`; muốn đổi thì sửa ở đó, không sửa PDF.
- **Bản in và hình 3D khác vai trò:**
  - Bản in chỉ là mặt sa bàn; đội lắp linh kiện thật lên (trụ 20 cm chỉ treo đèn).
  - Hình 3D và bản vẽ báo cáo **giữ camera trên trụ** để minh họa hệ thống triển khai thật.
- **Cảnh Blender đã sang bạt + đế trụ (nhóm 2):** `bo_tri.py`, `dung_canh.py`, `tao_texture.py` theo 1 tấm bạt; bản A0 cũ giữ ở `bo_tri_a0.py`, `dung_canh_a0.py`, `tao_texture_a0.py` (nguồn của H4.x). Decal lấy từ cùng SVG với file in. Chạy: `uv run -q --with pillow python tao_texture.py` rồi `Blender -b -P dung_canh.py -- --views … [--video]`. Kết quả vào `renders_2tam/` và `sa_ban_2tam.blend`, **không ghi đè H4.x**. **Sa bàn thật không lắp camera (Hiển, 18/10); đầu vào là video đưa vào hệ thống.** Riêng cảnh Blender là mô phỏng nên vẫn có camera minh họa trên trụ J2 (`bo_tri.CAMERA_NODES = ("J2",)`), không vẽ cáp CSI. Cảnh video (`--video`, `dung_video.py`) bỏ camera trên trụ vì chính camera render là nguồn video.
- **Còn lệch, chưa sửa (nhóm 3):** render H4.x, bản vẽ A.1/A.2/A.4 và chữ báo cáo vẫn vẽ tấm A0; `_scripts/*.py` import `bo_tri` sẽ lỗi hoặc ra số mới cho tới khi sửa.
- **YOLO COCO (`yolo11n.onnx`) trên ảnh render: 0 xe**, cả góc nhìn thẳng xuống lẫn góc nghiêng (chỉ ra vài "sports ball" giả). Nên video demo cần tự sinh nhãn từ Blender và huấn luyện lại (công cụ ở `thiet_ke_bao_cao/4.4_hinh_minh_hoa/blender/video_mo_phong.py`, `dung_video.py` và `video_demo/video_ml.py`).

## Bố cục thư mục

```
VEDC/                                   ← KHÔNG phải git repo
├── CLAUDE.md                           ← file này (ngoài git)
├── MUA_SAM_CON_THIEU.md                ← danh sách đồ cần mua (ngoài git)
├── KE_HOACH_DEPLOY.md                  ← kế hoạch deploy lên Pi/ESP32/laptop (ngoài git)
├── EdgeFlow_AI_Revised_Development_Plan(2).docx   ← PLAN HIỆN HÀNH (22/09)
├── EdgeFlow_AI_Revised_Development_Plan.docx      ← plan cũ 08/09 (bị thay thế)
├── EdgeFlow_AI_Phuong_an_phan_cung_VEDC2026.docx  ← 29/07 (bị thay thế ở nhiều điểm)
├── EdgeFlow_AI_Team_Setup_Guide.docx
├── BG_BA_..._190926_1140.pdf, BG_..._HSHOP_190926_1145.pdf  ← báo giá 19/09 (hết hạn 24/09)
├── 1._don_dang_ky..., 2._de_xuat_y_tuong..._31µF.docx      ← hồ sơ đăng ký và đề xuất
└── vedc-traffic-flow/                  ← GIT repo (github.com/baolam/vedc-traffic-flow, nhánh main)
```

Đọc `.docx` bằng `textutil -convert txt -stdout <file>` và `.pdf` bằng `pdftotext -layout`. **Các PDF báo giá có CCCD, SĐT, email và địa chỉ của Hiển: không bao giờ chép những thông tin này vào file, commit hay tin nhắn nào.**

## Thứ tự tin cậy của tài liệu

1. **Revised Development Plan (2), 22/09**: nguồn đúng về phạm vi, mốc thời gian và tiêu chí nghiệm thu. Phạm vi gồm 1 Pi + 1 camera, **2 nút đèn**, MQTT trong LAN, IR chỉ để chẩn đoán. Plan **bỏ** ESP-NOW, RL trên ESP32 và nút thứ 3.
2. Code trong repo: nguồn đúng về chân GPIO, topic MQTT và schema.
3. README, ARCHITECTURE, DEVELOPMENT và `docs/*.md` trong repo: **lệch nhau ở nhiều chỗ**:
   - Watchdog ghi 5 s ở chỗ này, 15 s ở chỗ khác.
   - Min green ghi 5 s ở chỗ này, 10 s ở chỗ khác.
   - Ghi "USB Type-C" trong khi board dùng micro-USB.
   - Firmware trỏ broker 192.168.4.1 (AP của Pi), còn `.env.rpi` trỏ 192.168.1.100 (laptop).
   - Mode 2 ghi topic `feedback/` trong khi code dùng `ack`.
   - `make run-server` không tồn tại.

   Khi tài liệu và code mâu thuẫn, tin code, rồi báo cho người dùng.
4. Phương án phần cứng (29/07) và bảng dự toán 7.288.000đ: bối cảnh lịch sử. Plan (2) đánh giá các con số benchmark cũ trong `artifacts/` và `docs/FINAL_COMPETITION_TECHNICAL_REPORT.md` là **chưa kiểm chứng**.

## Triển khai (Mode 2: "3-Tier Distributed Demo")

| Thiết bị | Chạy gì | Ghi chú |
|---|---|---|
| Laptop | Docker: `mqtt` (1883), `graph-control`, `api` (8000), `dashboard` (3000) | `docker compose --profile hardware up -d`. Từ 19/10 (chưa commit) actuator ảo đã bỏ khỏi profile `hardware`; trên `main` cũ vẫn phải `docker compose stop actuator` (ACK trùng với ESP32). `.env` laptop: `EDGEFLOW_CONTROLLER=edgeflow` (Hiển chọn 19/10) |
| Raspberry Pi 5 (8GB) + Camera Module 3 Wide | `services/vision` chạy **native** qua systemd (`infra/rpi/setup_pi.sh --service`) | **Raspberry Pi OS Trixie**: OpenCV apt của Bookworm là 4.6, `forward()` lỗi với mọi YOLOv8/11 ONNX (đã thử 05/10), cần ≥ 4.8. Docker không dùng được camera CSI (thiếu Picamera2). `VIDEO_SOURCE=picamera`, khóa `CAMERA_LENS_POSITION` |
| 2× ESP32 NodeMCU-32S (CH340, micro-USB) | `src/hardware/firmware/esp32_signal_controller.ino` | Build bằng PlatformIO: `cd src/hardware && pio run -e J1 -t upload` (hoặc `-e J2`). SSID/broker đặt trong `secrets.ini` (git-ignored) |

- **Chân GPIO** (mỗi nút):
  - Bắc+Nam R/Y/G: 23/22/21. Đông+Tây R/Y/G: 19/18/5. Module N và S mắc song song, E và W cũng vậy.
  - Safe-stop: GPIO 4, INPUT_PULLUP. LED trạng thái: GPIO 2. **Từ 22/10 (chưa commit):** J1 hàn nhầm nút vào **GPIO 16** (`-D SAFE_STOP_GPIO=16` trong `[env:J1]`), và cả 2 nút nối **tiếp điểm NC** nên firmware đọc "HIGH = đang ấn" (`-D SAFE_STOP_PRESSED_LEVEL=HIGH` trong `[env]`). Đổi nút sang NO thì bỏ cờ đó. Sau khi nạp, USB hay rớt ngay lúc board bật WiFi: nghi nguồn chung 2 board / hub.
- **Topic MQTT** (định nghĩa trong `contracts/`):
  - `edgeflow/v1/telemetry/{node}`
  - `edgeflow/v1/control/{node}/command`
  - `edgeflow/v1/control/{node}/ack` (ACCEPTED → APPLIED / REJECTED / EXPIRED / FAILED)
  - `edgeflow/v1/health/{node|vision}`
- **Thời gian an toàn** do thiết bị quyết định: vàng 3 s, all-red 2 s, min green ≥ 5 s, max green ≤ 60 s. Mất lệnh quá 5 s thì vào fallback xanh 15 s mỗi pha.

## Lệnh hay dùng

```bash
cd vedc-traffic-flow
# Test (CI dùng Python 3.9–3.11). Venv đặt ngoài repo, ví dụ uv:
uv venv -p 3.11 /tmp/edgeflow-venv && VIRTUAL_ENV=/tmp/edgeflow-venv uv pip install \
  pytest pydantic pydantic-settings pyyaml jsonschema networkx paho-mqtt fastapi uvicorn websockets \
  requests scikit-learn scipy numpy opencv-python-headless httpx \
  torch traci sumolib --extra-index-url https://download.pytorch.org/whl/cpu   # đúng danh sách CI (từ 12/10 thêm torch/traci/sumolib, thiếu thì test SUMO lỗi collect)
/tmp/edgeflow-venv/bin/python -m pytest tests/unit tests/integration -q   # 19/10 + phần chưa commit: 412 test, 0 fail, 5 skip (SUMO/gymnasium)
# Cấu hình pytest của repo không in dòng tóm tắt: đếm bằng --junitxml=<file> rồi đọc thuộc tính tests/failures/skipped
bash src/hardware/demo/closed_loop_rehearsal.sh   # PY=<python> ; cả vòng telemetry → graph-control thật → 2 ESP32 ảo, chấm bằng flow_report.py
make contracts        # test schema (bắt buộc trước khi đề xuất thay đổi; xem AGENTS.md)

# Firmware ESP32 (PlatformIO qua uvx, không cần cài global)
cd src/hardware && uvx --from platformio pio run -e J1        # build
uvx --from platformio pio run -e J2 -t upload                 # nạp board J2
uvx --from platformio pio device monitor -e J1                # log + dòng TRACE (bằng chứng timing)

# Raspberry Pi: repo private nên Pi KHÔNG git clone được; đẩy code (kể cả phần chưa commit) + models/*.onnx từ Mac
bash infra/rpi/sync_to_pi.sh                                  # mặc định pi@edgeflow-pi.local, kiểm sha256 model trên Pi
```

- Hook RTK có thể lọc mất output của pytest/grep. Nếu không thấy dòng tóm tắt, chạy lại với `rtk proxy <lệnh>`.
- Hook RTK định dạng lại output của `grep` (đường dẫn rút gọn, gom nhóm), làm hỏng pipe sang chương trình khác. Khi cần dữ liệu thô: `rtk proxy grep …` hoặc đọc file bằng Python.
- Hook RTK còn **giấu merge commit** khỏi `git log` (07/10 nó giấu `343433b`, nhìn như PR chưa merge). Xem lịch sử bằng `rtk proxy git log --format='%h %p %s'`.
- Python hệ thống trên Mac là 3.14, cao hơn bản CI hỗ trợ, nên luôn dùng venv 3.11.
- Docker Desktop có cài nhưng CLI **không nằm trong PATH** (`docker: command not found`). Gọi bằng `/Applications/Docker.app/Contents/Resources/bin/docker` hoặc thêm thư mục đó vào PATH. Daemon chỉ chạy sau khi `open -a Docker`.
- "Pi giả" để kiểm khi chưa cắm Pi: container `debian:trixie-slim` arm64 + `python3-opencv` từ apt + venv y như `setup_pi.sh` (KE_HOACH_DEPLOY.md, phần kiểm chứng F28–F29).

## Quy tắc khi sửa repo (AGENTS.md + plan)

- **Không** định nghĩa lại schema trong service. Mọi schema, topic và ID topology phải nằm trong `contracts/`.
- Các service không import code của nhau; chỉ nói chuyện qua MQTT/HTTP.
- Không sửa `contracts/` hay service ngoài phạm vi nếu team chưa đồng ý. Phần của Hiển (dự kiến): `services/vision`, `src/hardware`, `infra/rpi`.
- Không thay dữ liệu thiếu bằng số liệu "trông hợp lý". Camera hỏng thì phải báo thiếu dữ liệu, không bịa ra hàng đợi.
- **Chỉ commit hoặc push khi người dùng yêu cầu.** Repo là của chung cả đội (`origin` = baolam). Commit theo dạng `<type>: <mô tả>`.
- Phần chuẩn bị deploy F1–F17 (firmware, Picamera2, CLI, script cho Pi, nhiều nút trên một camera, công cụ ROI, kiểm tra trace) **đã vào `main`**: commit `b841bbb` của Hiển, baolam merge qua PR #1 thành `343433b` (07/10). F18–F30 (benchmark với picamera, health đo thật + LWT, `preflight.sh`, `capture_dataset.py`, model 480/416/320 + `models/SHA256SUMS`, Picamera2 full FOV, xử lý liên tục + trung vị mỗi kỳ, confidence = tỉ lệ frame hợp lệ, `sync_to_pi.sh`, preflight đọc `.env.rpi` như systemd, telemetry lấy pha thật từ health của ESP32 qua `phase_tracker.py` + firmware gửi health khi vào GREEN) đã **commit và push** trong `9ff2b4d` (Hiển, 18/10; bản mô tả cũ nói chưa commit đã lỗi thời). Gồm cả bộ công cụ test MQTT `src/hardware/demo/` (15/10), và F31 `flow_report.py` + `closed_loop_rehearsal.sh`, F32 topology trong `.env.rpi.example`, F33 `sync_to_pi.sh` gửi thẳng `models/SHA256SUMS` vì `.gitignore` mới của baolam bỏ qua cả `models/*` (17/10). Ngày 17/10 `main` đã pull tới `e422ce7` (baolam, 16/10), không trùng file với phần chưa commit. `stash@{0}` (15/10) là bản dự phòng cũ, chưa xóa. Xem KE_HOACH_DEPLOY.md.
- Raspberry Pi 5 đã về tay Hiển (07/10). Buổi đầu với Pi làm theo KE_HOACH_DEPLOY.md mục 8.
- **Thông tin Pi (thẻ SD ghi 21/10, đội cho phép lưu mật khẩu ở file ngoài git này):**
  - Raspberry Pi OS 64-bit Trixie 2026-10-06, ghi bằng `rpi-imager --cli` + cloud-init. Pi thực tế là **8 GB RAM** (ghi chú cũ ghi 4GB là sai). Boot + SSH OK 21/10, nguồn 5.1 V, throttled=0x0.
  - Hostname **`raspberrypi`** (Hiển muốn tên chung, **không** dùng `edgeflow-pi`), nên gọi `sync_to_pi.sh pi@raspberrypi.local`; các lệnh `pi@edgeflow-pi.local` trong KE_HOACH_DEPLOY.md đổi thành `pi@raspberrypi.local`.
  - User `pi` / mật khẩu `123456`. SSH nhận key `~/.ssh/id_ed25519.pub` của Mac và cả mật khẩu; đổi mật khẩu trước khi vào mạng hội trường.
  - Wi-Fi `B28.10` / `123456789` (mạng nhà, cùng mạng Mac), quốc gia VN. Đổi sang hotspot thì thêm mạng bằng `nmcli` hoặc sửa `network-config` trên phân vùng `bootfs`.
  - **22/10 đã lưu thêm 2 mạng vào NetworkManager trên Pi** (tự kết nối; mạng nào có sóng thì vào, ưu tiên số lớn hơn):
    - `Công Thịnh` / `cth17122006`: **hotspot điện thoại của Thịnh, dùng lúc thi**. Profile tên `Cong Thinh hotspot`, ưu tiên 20. SSID có dấu: nếu Pi không vào được thì so `nmcli -f SSID dev wifi list` với SSID đã lưu (iPhone có thể phát dạng Unicode khác) và bật "Maximize Compatibility" (2.4 GHz cho ESP32).
    - `Kingshouse A1-2-11-12` / `kingshouse2018`: profile cùng tên, ưu tiên 10.
    - `B28.10` giữ ưu tiên 0. sudo trên Pi **cần mật khẩu** (`echo 123456 | sudo -S …`).
    - ESP32 chỉ nhớ 1 SSID: đổi mạng vẫn phải `set_network.sh "<SSID>" "<pass>"` + nạp lại 2 board + sửa `MQTT_HOST` trong `.env.rpi`.
  - Thẻ microSD 64 GB **chập chờn**: Mac chỉ đọc được qua khe microSD của hub (mặt chữ úp xuống), lần ghi đầu hỏng, lần 2 thành công. Pi không boot thì nghi thẻ trước.
  - **Không** chép mật khẩu này vào repo git.
- **21/10 tối: vòng kín trên phần cứng thật PASS 16/16** (Pi đọc video + YOLO `yolo11n_sa_ban` 640 @ 4,4 fps → graph-control `edgeflow` trên Mac → 2 ESP32 thật nạp mạng `B28.10`, broker Mac `192.168.1.3`). Service `edgeflow-vision` trên Pi bật sẵn qua systemd. Bằng chứng ở `bang_chung_2026-10-21/` (ngoài git). Đổi mạng hoặc IP Mac đổi: `set_network.sh` + nạp lại 2 board + sửa `MQTT_HOST` trong `.env.rpi` trên Pi rồi `sudo systemctl restart edgeflow-vision`.

- **22–23/10: kiểm toàn hệ thống trên phần cứng thật PASS**, 2 ESP32 cắm USB vào Pi (`/dev/ttyUSB0/1`, chỉ cấp nguồn + log):
  - Logic firmware: PASS 10/10 mỗi board.
  - Vòng kín AI 180 s: PASS 16/16.
  - Mất camera: fallback sau 6 s.
  - Nút khẩn: J1 và J2 đều đúng.
  - Bằng chứng ở `bang_chung_2026-10-22/`. **Cách truy cập / dùng phần cứng (SSH, nạp, log, test) ở `HUONG_DAN_TRUY_CAP_PHAN_CUNG.md`** (ngoài git); firmware kiểm chân + `serlog.py` ở `cong_cu_phan_cung/`.
  - Lỗi dây 22/10: J1 cắm P21 vào RX làm lệch cả chuỗi.

## Việc còn mở quan trọng (chi tiết trong KE_HOACH_DEPLOY.md)

1. ~~Một camera chỉ phát cho 1 nút~~: đã xử lý (F14, trên `main`) (`VISION_NODE_IDS` + `ROI_CONFIG_PATH`). **Từ 17/10 demo dùng video, không lắp camera**: ROI sinh từ `bo_tri.py` cho khung hình video, không phải vẽ trên camera thật. Còn lại việc vẽ ROI thật bằng `services/vision/roi_calibrate.py` sau khi gắn camera. File `rois/example_two_nodes_1280x720.json` chỉ để thử.
2. Bằng chứng timing: `src/hardware/verify_trace.py <log TRACE>` (exit 1 nếu có vi phạm).
3. Model: `models/yolo11n.onnx` đã được export trên Mac ngày 05/10 (gitignored, sha256 `2afc768a…`) và so khớp với onnxruntime/Ultralytics (KE_HOACH_DEPLOY.md mục 7). **COCO ra 0 box với xe nhỏ nhìn từ trên cao**, nên phải fine-tune trên ảnh sa bàn. Ngày 07/10 đã export thêm `yolo11n_480/416/320.onnx` (mục 7b). Còn thiếu: đo FPS trên Pi bằng `benchmark.py --source picamera` cho cả 4 cỡ.
4. Đồ phần cứng còn thiếu, bắt buộc phải có: cáp camera 22→15 pin cho Pi 5, module đèn ×10, router 2.4 GHz. Xem MUA_SAM_CON_THIEU.md.
5. Vision: speed/flow vẫn theo công thức tự đặt (O11), phải ghi là ước lượng trong báo cáo. Đã sửa nhưng chưa commit (Hiển quyết 07/10): FPS giả, thiếu LWT (F19); confidence 0.92 → tỉ lệ frame hợp lệ (F27); 1 frame/giây → xử lý liên tục, trung vị mỗi kỳ (F26); camera bị crop khi ra 1280×720 → ép chế độ full FOV (F25, chưa kiểm trên camera thật).
6. ~~O7: telemetry luôn báo `phases[0]`~~: đã sửa (F30, chưa commit). Mô phỏng cho thấy lỗi cũ đảo ưu tiên của controller `edgeflow` (NS đông xe 101 s xanh, EW vắng xe 420 s / 10 phút); `max_pressure` không bị. Còn kiểm trên ESP32 thật: health của vision phải có `phase_source: esp32_health`.
7. `docs/HUONG_DAN_TRIEN_KHAI_VA_BAO_CAO_DU_AN_EDGEFLOW_AI.docx` (04/10, **đã vào `main` qua commit `b841bbb`**) lệch code ở nhiều chỗ (O13): model không tồn tại, sai topic, sai lệnh. Không coi là nguồn đúng.
8. Luồng điều khiển (KE_HOACH_DEPLOY.md mục 0): đã viết đủ, và 17/10 đã chạy cả vòng trên Mac (graph-control/API thật, 2 ESP32 ảo, cả Pi giả lẫn service vision thật): PASS. Còn mở:
   - G1: graph-control vẫn ra lệnh khi camera mất (confidence 0 / không có approach), nên ESP32 không vào fallback.
   - G2: API coi vàng/đỏ là SAFE_STOP, nên dashboard nháy lỗi mỗi lần đổi pha.
   - G3: API tính heartbeat ESP32 theo giờ của ESP32.
   - G4: phải đặt `EDGEFLOW_TOPOLOGY=tabletop_j1_j2_v1` cả ở laptop lẫn Pi.
   - G5: `ControlGateway` chưa được nối, nối nguyên trạng thì khóa nút khi chỉ có 1 camera.
   - G6: 1 camera chỉ thấy 1 ngã tư. **17/10 đã chọn**: video quay từ vị trí bao quát cả 2 ngã tư (xem mục "Hướng demo từ 17/10").
   - G7: `.gitignore` bỏ qua `models/SHA256SUMS`. Script đã vá (F33); phần `.gitignore` chờ đội.

   G1–G3 và G5 nằm trong service của người khác. Ngày 17/10 người dùng từ chối khi Claude định vá bản sao của graph-control trong scratchpad. **Ngày 19/10 Hiển đồng ý "sửa hết, chưa commit"**: G1, G2, G3, policy đổi thuật toán trực tiếp, dashboard bỏ số ghi cứng, actuator ra khỏi profile `hardware` đã sửa trong working tree, có test (KE_HOACH_DEPLOY.md mục 0.7). Sự đồng ý này cho đợt đó; lần sau đụng service của người khác vẫn hỏi lại. G5 vẫn chưa nối (cố ý). Chiều 19/10 Hiển đồng ý thêm một đợt ("sửa đầy đủ" nút đổi pha tay): graph-control giữ pha 15 s + API/dashboard hiện đúng câu trả lời ESP32 + vài lỗi hiển thị, chưa commit (mục 0.7).
9. **Mạng:** đang dùng tạm WiFi mà máy đang vào; ở hội trường dùng **hotspot điện thoại** (Hiển, 19/10), không mua router. Mỗi lần đổi mạng: `bash src/hardware/set_network.sh "<SSID>" "<pass>"` (ghi `secrets.ini`, lấy IP laptop, build J1/J2) → nạp 2 board → sửa `MQTT_HOST` trong `.env.rpi`. ESP32 chỉ 2.4 GHz (iPhone: bật "Maximize Compatibility"); SSID không được có dấu nháy.
