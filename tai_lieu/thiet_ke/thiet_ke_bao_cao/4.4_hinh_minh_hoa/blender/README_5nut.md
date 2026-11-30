# Cảnh Blender sa bàn 5 nút (bạt 1800 × 1200)

Bản nháp ngày 14/11. Đã xong bước 2–4 của `VEDC/PROMPT_BLENDER_5NUT.md`. Bước 5, 7, 8 xong cùng ngày. Còn lại: cảnh tình huống và video trình diễn có chú thích (mục "Còn lại").

## Hiển đã chốt (14/11)

- Video **1280×720**, **1 camera ảo** nhìn cả 5 nút. Camera nghiêng **20°** từ phía khán giả (mép Nam).
  - Xe dài khoảng 42 px ở hàng sau (J1–J3) và 48 px ở hàng trước (J4, J5).
  - Nếu nghiêng 30° thì chỉ còn 38 và 46 px.
- **Cảnh tình huống để sau (chưa làm, phải nhớ):** minh họa nâng cấp chống bỏ đói (`VEDC/NANG_CAP_CONG_BANG.md`).
  - (a) Xe hỏng đứng yên chắn làn N của J1 suốt 60 s.
  - (b) Vật che camera trên một nhánh.

  Khi làm, README phải ghi video là vòng hở và dặn đặt `FAIRNESS_STUCK_AFTER_S=0` khi chạy demo bằng video.

## Chạy lại

```bash
cd thiet_ke_bao_cao/4.4_hinh_minh_hoa/blender
python3 kiem_bo_tri_5nut.py                       # 148/148 mục: so với in_sa_ban/_nguon + topology tabletop_5nut_v1
uv run -q --with pillow python tao_texture_5nut.py   # textures/decal_bat_5nut.png từ SVG bản in, tự kiểm màu 12 điểm
/Applications/Blender.app/Contents/MacOS/Blender -b -P dung_canh_5nut.py -- \
    --views hero,top,closeup_J5,video --engine eevee --samples 64      # khoảng 20 s; --engine cycles cho ảnh đẹp hơn
```

Đầu ra:

- `sa_ban_5nut.blend`.
- `../renders_5nut/raw/*.png`.
- `../renders_5nut/anchors.json`: tọa độ ảnh của điểm neo; với góc `video` có thêm ROI 20 approach ở 1280×720, mm/px và cỡ xe theo px.

Không đụng tới `sa_ban_2tam*.blend`, `renders_2tam/` và H4.x.

## Nguồn số đo

- `bo_tri_5nut.py` **chép** hằng số từ `in_sa_ban/_nguon/ve_tam_5nut.py` và `hinh_hoc.py`, có ghi nguồn từng số.
- `kiem_bo_tri_5nut.py` import code bản in và so từng số: tâm 5 nút, đường, khu dân cư, bãi đỗ, ô thiết bị, nhãn, ô nguồn.
- Phép kiểm còn so với topology:
  - tọa độ topology = tọa độ bạt + (900, 600);
  - approach ID và pha khớp;
  - các movement giữa nút nối đúng nút kề.
- Cả ROI, module đèn, nút dừng khẩn và xe cũng được kiểm vị trí.
- Đã thử cố ý sửa sai tọa độ J3 và bề rộng đường: phép kiểm báo LỖI đúng chỗ.

## Giả định của cảnh 3D (bản in không ghi)

- Module đèn **nằm phẳng**, LED ngửa lên, ở góc cỏ bên tay phải của luồng xe tới, sát vỉa hè. Đầu đỏ quay về phía ngã tư.
  - Ở góc có nhãn "Jn", module đè mép khung nhãn 1,5 mm.
  - Đội có thể dán khác: sửa `light_pose` trong `bo_tri_5nut.py`.
- Cáp W chạy vòng quanh ngã tư ở vùng vạch qua đường (cách tâm 84 mm), để không cắt qua ROI.
- Nút dừng khẩn đặt cạnh đế ESP32, phía trong ô.
- Xe 75 × 31 mm là mô hình 1:64, chưa đo xe thật của đội.
- Mô hình ESP32 là NodeMCU kéo giãn về kích thước DevKitC 54,4 × 27,9 mm, nên chi tiết trên board không đúng hẳn.

## Video demo 5 nút (bước 5, xong 14/11)

Các file nằm trong `../video_demo_5nut/`:

| File | Nội dung |
|---|---|
| `video_demo_5nut_150s.mp4` | **Video demo chính**: 1500 khung, 1280 × 720, 10 fps, 150 s. Kịch bản seed 1: 142 xe, 53 xe vào/ra bãi đỗ |
| `video_kiem_5nut_60s.mp4` | Video kiểm 60 s, seed 2. Chỉ dùng chấm model, không dùng để huấn luyện |
| `rois_video_5nut.json` | 20 ROI (J1–J5 × N/S/E/W) ở khung 1280 × 720. Đã chép vào repo thành `services/vision/rois/rois_video_5nut_1280x720.json` (chưa commit) |
| `nhan_*.json`, `kich_ban_*.json` | Hộp nhãn 2D từng xe theo khung, quỹ đạo, số xe thật trong từng ROI (`roi_truth`) |
| `video_demo_5nut.blend` | Cảnh video |
| `bang_chung_vong_kin_14-11/` | Kết quả `flow_report` của lần chạy vòng kín |

Chạy lại:

```bash
python3 video_mo_phong_5nut.py --seconds 150 --fps 10 --seed 1 --out ../video_demo_5nut/kich_ban_train.json
python3 video_mo_phong_5nut.py --seconds 60 --fps 10 --seed 2 --out ../video_demo_5nut/kich_ban_val.json
Blender -b -P dung_video_5nut.py -- --scenario <kịch bản> --frames-dir <thư mục tạm> --labels <nhãn> [--rois <roi>]   # 0,73 s/khung
cd ../video_demo && uv run -q --with opencv-python-headless --with numpy python video_ml.py encode <thư mục tạm> <ra.mp4> 10
```

- Mô phỏng có 10 làn đi thẳng. Xe vào bãi đỗ biến mất khi đi sâu 20 mm vào bãi; không mô phỏng rẽ vào ô đỗ.
- Có luật "không chặn ngã tư". Thiếu luật này thì hàng xe tràn ngược, xe kẹt giữa ngã tư và đè nhau (39 cặp).
- Kết quả: 0 cặp đè nhau ở seed 1, 2, 3. Cả 20 ROI đều có xe.

Đã tự kiểm (14/11):
- Đủ khung; không có khung đen hay nhảy hình; chỗ nối ở khung 152 (render dừng rồi chạy tiếp) liền mạch.
- Xem tấm ghép 15 khung có vẽ nhãn: hộp ôm sát xe, xe đúng làn, đèn đổi pha.

## Model (bước 7)

Chấm `models/yolo11n_sa_ban.onnx` (huấn luyện 18/10 trên cảnh 2 nút) trên `video_kiem_5nut_60s.mp4` bằng `VehicleDetector` của repo, ngưỡng confidence 0,4:
- **Precision 0,993, recall 0,971.** Có 9090 xe thật trong ROI, model đếm được 8895.
- Sai số trung bình từng ROI từ 0,00 đến 0,17 xe/khung; tệ nhất là J1_N (0,17) và J2_S (0,13, lệch tối đa 2 xe).

Recall đạt ngưỡng 0,95 nên **giữ model cũ, không huấn luyện lại**.

Giới hạn: tập kiểm là kịch bản khác nhưng cùng cảnh Blender, cùng kiểu xe. Kết quả không chứng minh model nhận được xe thật.

## Vòng kín trên Mac (bước 8, 14/11)

```bash
cd vedc-traffic-flow
PY=/tmp/edgeflow-venv/bin/python VIDEO_SOURCE=<đường dẫn>/video_demo_5nut_150s.mp4 VISION_NODE_IDS=J1,J2,J3,J4,J5 \
  ROI_CONFIG_PATH=services/vision/rois/rois_video_5nut_1280x720.json DETECTOR_NUM_CLASSES=1 DETECTOR_VEHICLE_CLASSES=0 \
  VISION_FPS=10 FAIRNESS_STUCK_AFTER_S=0 bash src/hardware/demo/closed_loop_rehearsal.sh --topology tabletop_5nut_v1 \
  --source vision --controller edgeflow --duration 120 --model models/yolo11n_sa_ban.onnx
```

Gồm service vision thật, graph-control `edgeflow` thật và 5 ESP32 ảo. Kết quả `flow_report` **PASS 50/50**:
- Mỗi nút có 119 tin telemetry (1 Hz, không đứt quãng).
- Mỗi nút đổi pha 7–10 lần; thời gian ACCEPTED→APPLIED là 5,01–5,05 s.
- Pha trong telemetry khớp ESP32 ở 100 % số tin. `phase_source` là `esp32_health` cho cả 5 nút.

Lưu ý khi đọc kết quả:
- Mỗi nút có 1–5 lệnh REJECTED và 1 lỗi `ERR_MIN_GREEN_VIOLATION`: ESP32 từ chối lệnh đổi pha khi xanh chưa đủ 5 s. Đây là hành vi đúng của thiết bị, report vẫn tính PASS.
- Lỗi `ERR_COORDINATOR_TIMEOUT` và lần vào fallback ở giây 127 xảy ra lúc tắt graph-control khi kết thúc chạy.
- ESP32 ảo không phải bằng chứng về board thật. **Chưa đo FPS trên Pi khi chạy 5 nút.**

## Cảnh tình huống (15/11)

Thư mục `../video_tinh_huong_5nut/`. Clip 90 s, 1280 × 720, 10 fps, `--t-on 0`. Video sạch (đầu vào của vision, không có HUD) nằm trong thư mục con `_dau_vao_vision/`; trông mờ, bạc màu là bình thường, **không xóa**:
- `_dau_vao_vision/video_xe_hong.mp4`: xe hỏng chắn J1_N từ giây 20 đến 80, làn Đông/Tây của J1 làm thưa (xem "Cảnh xe hỏng"; seed 5).
- `_dau_vao_vision/video_che_camera.mp4`: tấm bìa che ROI J2_E từ giây 30 đến 60 (`--su-co che:J2:E:30+30`, seed 4).

Ngày 15/11 bộ xe hỏng bản đầu (seed 3, J1 Đông–Tây luôn đông xe nên không thử được luật STUCK) đã chuyển vào `~/.Trash/vedc_15-11_khong_hop_le/xe_hong_v1/`; bản "v2" đổi thành tên chính.

Video trình diễn (1920 × 1080, HUD, YOLO thật): `video_trinh_dien_*.mp4`. Từ 15/11 đây là bản rõ màu; bản cũ đã chuyển vào Thùng rác (`~/.Trash/vedc_15-11_khong_hop_le/*_cu.mp4`).

**Bản rõ màu (15/11, Hiển chọn):**
- Ảnh hiển thị được tăng tương phản và độ bão hòa (render AgX ra màu bạc).
- Vẽ hộp đèn R/Y/G phóng to tại vị trí chiếu của 20 module LED (`renders_5nut/anchors.json`, camera `video`), theo pha từng khung.
- YOLO vẫn chạy trên khung gốc, nên số xe không đổi.
- Chân video ghi rõ: sa bàn thật là module LED nằm phẳng. Thêm `--goc` để ra kiểu cũ.

Lệnh tạo video trình diễn (chạy trong `video_demo/`):

```bash
R=<repo>; V=../video_tinh_huong_5nut
python hud_video_5nut.py --video $V/_dau_vao_vision/video_xe_hong.mp4 --scenario $V/kich_ban_xe_hong.json \
  --labels $V/nhan_xe_hong.json --rois ../video_demo_5nut/rois_video_5nut.json --repo $R \
  --model $R/models/yolo11n_sa_ban.onnx --out $V/video_trinh_dien_xe_hong.mp4 \
  --title "EdgeFlow AI · Tình huống: xe hỏng chắn làn N của J1 (60 s)"
# che_camera: thay xe_hong -> che_camera, title "... vật che camera trên ROI J2_E (30 s)"
```

### Vòng kín 2 cảnh tình huống

Venv đặt ở `~/.cache/edgeflow-venv`, không để trong `/tmp` vì `/tmp` bị dọn giữa chừng. Lệnh chạy, với `<k>` là `xe_hong` hoặc `che_camera`, `<s>` là `0` hoặc `15`:

```bash
cd vedc-traffic-flow; V=$PWD/../thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_tinh_huong_5nut
PY=~/.cache/edgeflow-venv/bin/python VIDEO_SOURCE=$V/_dau_vao_vision/video_<k>.mp4 VISION_NODE_IDS=J1,J2,J3,J4,J5 \
  ROI_CONFIG_PATH=services/vision/rois/rois_video_5nut_1280x720.json DETECTOR_NUM_CLASSES=1 DETECTOR_VEHICLE_CLASSES=0 \
  VISION_FPS=10 FAIRNESS_STUCK_AFTER_S=<s> bash src/hardware/demo/closed_loop_rehearsal.sh --topology tabletop_5nut_v1 \
  --source vision --controller edgeflow --duration 85 --model models/yolo11n_sa_ban.onnx --out $V/bang_chung_vong_kin/<thư mục>
```

| Lượt | Thư mục `bang_chung_vong_kin/` | flow_report | Xanh J1 NS/EW (s) | Xanh J2 NS/EW (s) |
|---|---|---|---|---|
| xe_hong bản đầu, stuck 0 | (đã vào Thùng rác) | PASS 50/50 | 38,3 / 17,9 | 22,7 / 28,5 |
| xe_hong bản đầu, stuck 15 | (đã vào Thùng rác) | PASS 50/50 | 38,2 / 18,0 | 23,1 / 28,1 |
| che_camera, stuck 0 | `che_camera_stuck0_lan3` | PASS 50/50 | 35,2 / 21,0 | 22,3 / 28,9 |
| che_camera, stuck 15 | `che_camera_stuck15_lan3` | PASS 50/50 | 35,2 / 21,0 | 23,3 / 27,9 |

5 thư mục không hợp lệ (graph-control đứng giữa chừng hoặc venv trong `/tmp` bị dọn) đã chuyển vào `~/.Trash/vedc_15-11_khong_hop_le/` (Hiển đồng ý 15/11).

**FairnessGuard không can thiệp lần nào trong cả 4 lượt.** Log graph-control không có dòng STUCK, "unobserved" hay ép pha do đỏ quá lâu, nên bật stuck=15 cho kết quả gần như trùng stuck=0. Nguyên nhân, đọc từ telemetry trong `mqtt.log`:
- **Xe hỏng:** J1_N báo q = 2 suốt giây 20–80 với tốc độ ≤ 0,007 m/s, đúng dấu hiệu tắc. Nhưng `edgeflow` chỉ cho NS xanh khoảng 10–12 s mỗi lần (36–46, 58–68 s), chưa lần nào đủ 15 s liên tục nên ngưỡng STUCK không bao giờ tới. Cảnh này chưa chứng minh được luật STUCK.
- **Che camera:** khi ROI J2_E bị che, vision báo **0 xe với confidence 1,0**. Confidence hiện là tỉ lệ khung đọc được, mà khung bị che vẫn đọc được, nên luật "unobserved → assumed demand" không bật. J2 vẫn có pha EW xanh đều nhờ J2_W có xe, không nhờ guard.
- **Hệ quả:** lúc đó vision chưa phát hiện được camera bị che một phần.

**Đã sửa ngày 15/11 (Hiển đồng ý, chưa commit): vision phát hiện ROI bị che.**
- Code: `services/vision/roi_visibility.py`. Mỗi khung đo tỉ lệ pixel cạnh Canny trong từng ROI. Dưới `VISION_BLIND_EDGE_RATIO` (mặc định 0,01; 0 = tắt) thì ROI coi là mù trong khung đó.
- ROI mù: confidence của khung = 0. Confidence của kỳ = tỉ lệ khung đọc được × tỉ lệ khung ROI thấy được.
- Số đo trên video này: ROI bị che 0,000; 19 ROI còn lại thấp nhất 0,046.
- Test: `tests/unit/test_vision_roi_visibility.py` (6 test).
- Vòng kín chạy lại (`che_camera_stuck0_che_roi`, `che_camera_stuck15_che_roi`): đều PASS 50/50.
  - Vision ghi `J2_E_IN: ROI shows no texture` ở giây ~30 và `visible again` ở giây ~60, conf = 0,0 trong khoảng đó.
  - Graph-control ghi `[J2] J2_E_IN unobserved (low confidence): assumed 1 vehicle so it is still served every cycle` rồi `observed again`.
  - Thời gian xanh J2 gần như không đổi (EW 28,0 s so với 27,9 s), vì trong clip này `edgeflow` vẫn cho EW xanh đều mỗi chu kỳ. Clip chỉ chứng minh chuỗi phát hiện → guard đánh dấu, chưa cho thấy khác biệt về thời gian xanh.
- Giới hạn: ROI thật trên mặt đường trơn không vạch có thể gần như không có cạnh. Lắp camera thật thì phải đo lại tỉ lệ cạnh của từng ROI.

Khi demo bằng video vẫn đặt `FAIRNESS_STUCK_AFTER_S=0`: xe trong video không dừng theo đèn (vòng hở), nên luật STUCK có thể đánh dấu nhầm.

### Cảnh xe hỏng: thử luật STUCK (15/11, trước đây gọi là "v2")

Ở clip xe hỏng bản đầu, J1 Đông–Tây luôn có xe nên `edgeflow` chỉ giữ Bắc–Nam xanh 10–12 s, chưa tới ngưỡng 15 s. Bản hiện hành làm thưa 2 làn ngang qua J1 bằng cờ `--thua-lan` của `video_mo_phong_5nut.py`:

```bash
python3 video_mo_phong_5nut.py --seconds 90 --fps 10 --seed 5 --t-on 0 --su-co xe_hong:J1:N:20+60 \
  --thua-lan SAU_DONG,SAU_TAY:-200+280:0.05 --out ../video_tinh_huong_5nut/kich_ban_xe_hong.json
```

Kết quả kịch bản: xe hỏng nằm trong ROI J1_N từ giây ~25, làn Đông/Tây vắng tới giây 45, sau đó có 1 xe chờ. Render 900 khung, 0 cặp xe đè nhau.

File trong `video_tinh_huong_5nut/`: `_dau_vao_vision/video_xe_hong.mp4`, `kich_ban_xe_hong.json`, `nhan_xe_hong.json`, `video_trinh_dien_xe_hong.mp4`.

Vòng kín (`bang_chung_vong_kin/xe_hong_stuck0`, `xe_hong_stuck15`): đều PASS 50/50. So sánh J1, pha Bắc–Nam bắt đầu xanh ở giây 37:

| | stuck=0 | stuck=15 |
|---|---|---|
| Guard đánh dấu J1_N STUCK | không | giây 52 |
| Chuyển sang Đông–Tây cho xe đang chờ | giây 65 | giây 58 |
| Tổng thời gian xanh J1 NS/EW (s) | 54,2 / 12,0 | 47,2 / 19,0 |

Dòng log graph-control (stuck=15):
`[J1] J1_N_IN queue 2 has neither dropped nor moved in 15 s of green: marked STUCK (blocked lane or false detection), its demand is capped`

**Đánh dấu nhầm do vòng hở:** ở giây 73, guard còn đánh dấu **J1_E** là STUCK. Trong video, xe ở làn E vẫn dừng theo đèn ảo của Blender nên đứng yên dù đèn thật xanh. Đây là lý do khi demo bằng video phải đặt `FAIRNESS_STUCK_AFTER_S=0`; chỉ bật luật này trên sa bàn có xe chạy theo đèn thật.

### Cảnh xe sau vượt xe hỏng (15/11, cờ `--vuot`)

Mô phỏng vốn chỉ có 1 làn mỗi chiều, xe sau xe hỏng đứng chờ mãi. Cờ mới `--vuot` của `video_mo_phong_5nut.py`:
- Xe đứng sau xe hỏng quá 3 s thì lấn sang làn ngược chiều, đi qua, rồi nhập lại làn khi đuôi xe đã cách đầu xe hỏng 28 mm. Xe chỉ vượt khi:
  - pha của hướng đó đang xanh;
  - làn ngược chiều trống, kể cả quãng xe ngược chiều sẽ chạy tới trong 6 s.
- Trong lúc có xe đang vượt, xe ngược chiều chưa qua vạch dừng của nút đó phải nhường.
- Track của xe vượt có thêm `lat` (mm lệch trái) và `hdg` (hướng từng khung); `dung_video_5nut.py` xoay xe và tính nhãn theo `hdg`.
- `roi_truth` và số cặp xe đè nhau được tính lại sau khi cộng lệch ngang.
- Không bật `--vuot` thì kịch bản ra **giống hệt** bản cũ (đã so cả file JSON).
- `--thua-lan` nay nhận hệ số 0–5; hệ số > 1 là làm dày làn.

```bash
python3 video_mo_phong_5nut.py --seconds 45 --fps 10 --seed 7 --t-on 0 --su-co xe_hong:J1:N:4+41 \
  --thua-lan SAU_DONG,SAU_TAY:-200+250:0.05 --thua-lan DOC1_NAM:-30+80:3 --vuot \
  --out ../video_tinh_huong_5nut/kich_ban_xe_hong_vuot.json
```

Kết quả: xe hỏng đứng yên ở giây 19,1; 2 lượt vượt ở giây 22,1 và 35,5; 0 cặp xe đè nhau. Render 450 khung thành `_dau_vao_vision/video_xe_hong_vuot.mp4`, nhãn ở `nhan_xe_hong_vuot.json`.

Model `yolo11n_sa_ban.onnx` trên clip này: **precision 0,990, recall 0,958**, vẫn trên ngưỡng 0,95, nên không huấn luyện lại.

Vòng kín 42 s (`bang_chung_vong_kin/xe_hong_vuot_stuck0`, `xe_hong_vuot_stuck15`): cả hai **PASS**.
- Với stuck=15, graph-control **không** đánh dấu STUCK lần nào. Hàng đợi J1_N trong telemetry đổi giữa 2 và 1 xe ở các giây ~20, 27, 35, 40 (mỗi lần có xe vượt hoặc xe mới tới), nên guard thấy làn vẫn thoát được.
- J1 Bắc–Nam xanh suốt 41 s vì Đông–Tây đã làm thưa.

### Cảnh một nút mất kết nối (15/11, `--su-co mat_mang:J3:-:8+30`)

Không phải sửa `src/hardware`: simulator đã có `--fault J3:wifi_drop@T+D`. Sự cố mới `mat_mang` trong mô phỏng cho đèn J3 chạy **đúng logic watchdog của firmware** (`esp32_signal_controller.ino`, dòng ~1029):
- Mất lệnh thì giữ pha hiện tại.
- Quá 5 s (`NETWORK_TIMEOUT_MS`) thì vào chu kỳ dự phòng. Pha xanh nào đã kéo dài ≥ 15 s (`FALLBACK_GREEN_MS`) thì chuyển qua vàng 3 s, đỏ toàn phần 2 s.

Xe trong video dừng theo chính đèn dự phòng đó, nên không có xe vượt đèn đỏ. Mất điện (`kill`) thì đèn tắt hẳn và khởi động lại bằng nháy vàng 4 s; Hiển chọn cảnh rớt mạng (15/11).

```bash
python3 video_mo_phong_5nut.py --seconds 45 --fps 10 --seed 1 --t-on 0 --su-co mat_mang:J3:-:8+30 \
  --out ../video_tinh_huong_5nut/kich_ban_nut_hong.json
```

Diễn biến J3 trong video:

| Giây | Sự kiện |
|---|---|
| 8 | Mất WiFi |
| 13 | Vào dự phòng |
| 20 | Tự chuyển sang Đông–Tây sau 15 s xanh |
| 38 | Nối lại, theo lệnh EdgeFlow |

0 cặp xe đè nhau. Video ở `_dau_vao_vision/video_nut_hong.mp4`.

Vòng kín (`bang_chung_vong_kin/nut_hong_J3_clip45`, `--fault J3:wifi_drop@12+30`, khớp giây 8 của video): **PASS**.
- J3 phát LWT `OFFLINE` ở giây 12,4.
- 30 lệnh gửi trong lúc mất mạng không được ACK; flow_report không chấm các lệnh này.
- Khi nối lại, health báo `FALLBACK_AUTONOMOUS`: board đã tự đổi pha trong lúc mất mạng.
- Sau đó board nhận lệnh lại và về `HEALTHY`, đồng bộ qua vàng/đỏ toàn phần.
- J1, J2, J4, J5 đổi pha bình thường suốt lượt chạy.

Lượt 110 s trên video chính (`nut_hong_J3_wifi_drop`) cho cùng kết quả.

Giới hạn: đây là ESP32 ảo. Graph-control vẫn gửi lệnh cho J3 trong lúc J3 offline (lệnh mất, vô hại).

### Cảnh nút khẩn SAFE_STOP (15/11, `--su-co nut_khan:J2:-:8+14`)

Thay cảnh quay thật trong clip chung kết (Hiển: demo hoàn toàn bằng 3D). Đèn J2 chạy **đúng logic firmware** (`esp32_signal_controller.ino`, `serviceSafeStop` / `enterFlash` / `serviceFlash` / `exitFlash`, dòng ~496–545 và ~862):
- Ấn: cả 2 trục nháy vàng, 500 ms sáng / 500 ms tắt (trạng thái tắt ghi là `-`), mọi lệnh bị `REJECTED`.
- Nhả: vàng đứng cả 2 trục 3 s, đỏ toàn phần 2 s, rồi xanh lại pha đã phục vụ cuối cùng (`currentPhase`).
- Firmware nháy theo đồng hồ tuyệt đối (`(now/500) % 2`); mô phỏng tính từ lúc ấn để khung đầu là "sáng".

**Giả định của mô phỏng (không có trong firmware):** lúc nháy vàng xe coi như đèn đỏ, giảm tốc và dừng trước vạch, để 2 trục không cùng vào ngã tư. Riêng trục đang xanh lúc ấn được xử lý như vàng thường trong 3 s đầu (xe quá gần vạch đi tiếp cho hết ngã tư). Sau đó cả 2 trục coi như đỏ tới hết đỏ toàn phần.

```bash
python3 video_mo_phong_5nut.py --seconds 40 --fps 10 --seed 1 --t-on 0 --su-co nut_khan:J2:-:8+14 \
  --out ../video_tinh_huong_5nut/kich_ban_nut_khan.json
```

Diễn biến J2 trong video: giây 8 ấn (đang xanh Bắc–Nam), 8–22 nháy vàng, 22 nhả, 22–25 vàng, 25–27 đỏ toàn phần, 27 xanh lại Bắc–Nam, 32 EdgeFlow đổi sang Đông–Tây. 0 cặp xe đè nhau; hàng chờ J2 tăng ở cả 4 hướng lúc nháy.
- Kịch bản có khóa `safe_stop` (`nhay_vang` / `thoat`) trong `hud[...].nodes.J2`.
- `hud_video_5nut.py` hiện "Nháy vàng" và vẽ trạng thái `-` màu xám; `dung_canh_5nut.set_signal` vốn đã tắt hết LED khi gặp `-`.
- Hồi quy: không có cờ mới thì kịch bản chính 150 s, `nut_hong` và `xe_hong_vuot` ra JSON giống từng byte bản trước khi sửa.

Video: `_dau_vao_vision/video_nut_khan.mp4` (400 khung, 0,6 s/khung). Nhãn: `nhan_nut_khan.json`.

Vòng kín (`bang_chung_vong_kin/nut_khan_J2`, `--fault J2:safe_stop@12+14`, khớp giây 8 của video): **PASS**, chi tiết trong `KET_QUA.md` ở đó.
- `ERR_SAFE_STOP_ENGAGED` ở giây 12,0, health `SAFE_STOP` / `FLASHING_YELLOW`; 14 lệnh trong lúc ấn đều `REJECTED`.
- `ERR_SAFE_STOP_RELEASED` ở 26,0, vàng, đỏ toàn phần, xanh lại Bắc–Nam ở 31,0.
- J1, J3, J4, J5 bình thường.
- Cần `DETECTOR_NUM_CLASSES=1 DETECTOR_VEHICLE_CLASSES=0` cho model `yolo11n_sa_ban.onnx`, thiếu thì vision không khởi động.

Giới hạn: ESP32 ảo, cùng logic firmware.

## Clip demo tổng hợp (15/11)

`../video_demo_tong_hop/video_demo_edgeflow_5nut.mp4`: 1920 × 1080, 30 fps, H.264 + AAC, cho ban giám khảo không chuyên. Lời thoại và phụ đề theo mốc thời gian: `kich_ban_loi_thoai.md` (file do script sinh ra).

Các cảnh:
1. Mở đầu.
2. Hệ thống hoạt động thế nào.
3. Vùng đếm xe (ROI).
4. Chu kỳ cố định, rồi bật EdgeFlow.
5. Xe hỏng chắn làn, kèm xe sau vượt.
6. Camera bị che.
7. J3 mất kết nối.
8. Ấn nút khẩn ở J2 (3D).
9. Thẻ luật an toàn.
10. Kết, kèm giới hạn.

Nguồn dựng, sửa lại được:
- `kich_ban_clip.py`: nguồn duy nhất cho lời, đoạn cắt và chú thích.
- `do_hoa_clip.py`: phụ đề, khung nhấn, phóng, các thẻ.
- `am_thanh_clip.py`: giọng và nhạc.
- `dung_clip.py`: dựng.
- Font Be Vietnam Pro chép từ `video_demo_BTC/fonts`.

```bash
cd thiet_ke_bao_cao/4.4_hinh_minh_hoa/video_demo_tong_hop
FF=$(uv run -q --with imageio-ffmpeg python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
~/.cache/edgeflow-venv/bin/python dung_clip.py --ff $FF --repo ../../../vedc-traffic-flow --cache <thư mục tạm> [--preview]
```

- **Hình sa bàn:** khung HUD của `hud_video_5nut.py` (bản rõ màu, YOLO thật trên từng khung, hộp đèn vẽ theo pha của mô phỏng), dựng ở 10 fps rồi giữ khung ra 30 fps. Phóng, khung nhấn và phụ đề vẽ ở 30 fps.
- **Khác video trình diễn:** clip bỏ nhật ký sự kiện và dòng chú thích nhỏ ở chân; giới hạn gom vào thẻ cuối.
- **Cảnh xe hỏng:** video là bộ điều khiển rút gọn của mô phỏng, chỉ đếm xe. Bộ này giữ xanh cho làn kẹt 60 s (giây 15–75, đổi vì chạm xanh tối đa). Thẻ bên phải ghi kết quả **graph-control thật** có luật KẸT (vòng kín `xe_hong_stuck15`: đánh dấu ở giây 52, nhường xanh ở giây 58; tắt luật thì giây 65).
- **Bản chung kết (Hiển, 15/11):** chỉ hình 3D, không đưa video quay thật hay video cũ nào vào; không ghi tên trường, chỉ "Đội 31µF · VEDC 2026". Cảnh nút khẩn là cảnh 3D ở trên. "Mất camera hoặc mất lệnh quá 5 s › dự phòng" chỉ nằm trên thẻ luật an toàn.
- **Giọng:** edge-tts `vi-VN-NamMinhNeural`, tốc độ +10 % (Hiển chọn 15/11; cùng công cụ dự án Bosch dùng với giọng `en-US-ChristopherNeural`). Giọng Linh cũ bị chê không rõ và chậm. edge-tts là dịch vụ online: chỉ gửi lời thoại. Dịch vụ đôi khi trả rỗng (`NoAudioReceived`), `am_thanh_clip.py` thử lại 8 lần; riêng câu mở đầu bằng "Có mạng lại," luôn lỗi nên lời S5_3 là "Khi có mạng lại, ...". Không giả giọng người thật.
- **Phát âm (16/11):** giọng tiếng Việt đọc sai từ tiếng Anh ("EdgeFlow" thành "ét pheo", "YOLO" thành "y o l o"). `am_thanh_clip.PHAT_AM` phiên âm trước khi gửi TTS, phụ đề giữ đúng chữ: EdgeFlow › "ét phờ lâu", YOLO › "dô lô", AI › "ây ai", Raspberry Pi › "Rát bơ ri Pai", MQTT › "em kiu ti ti", ESP32 › "e ét pê ba hai", WiFi › "quai phai", ROI › "roi" (Hiển chọn). J1–J5 giữ nguyên ("Di một"...).
- **Nhạc nền:** tự tổng hợp bằng numpy trong `am_thanh_clip.py`: pad hợp âm Am–F–C–G chậm và chuông thưa. Không dùng mẫu hay bản nhạc ngoài, **không có bản quyền bên thứ ba**. Nhạc được hạ thấp khi có giọng.

**Vùng đếm xe (ROI) là gì:** đoạn đường ngay trước vạch dừng của mỗi hướng (5 nút × 4 hướng = 20 vùng, `rois_video_5nut.json`). ROI **không phải** vùng camera nhìn; camera nhìn cả sa bàn. Vision chỉ đếm hộp xe có tâm nằm trong ROI.

Đối chiếu tình huống thiết kế với clip:

| Trường hợp | Có trong clip |
|---|---|
| Chu kỳ cố định / thích ứng | Có |
| Xe hỏng (luật KẸT) | Có |
| Xe sau vượt | Có |
| Che camera (unobserved) | Có |
| Một nút mất mạng (dự phòng 15 s/pha) | Có |
| Nút khẩn | Có (3D, vòng kín ESP32 ảo) |
| Mất camera hoàn toàn | Chỉ thẻ chữ (mất camera hoặc mất lệnh quá 5 s › dự phòng) |
| Vàng 3 s, đỏ toàn phần 2 s | Có (cảnh nút khẩn và thẻ) |
| Xanh tối đa 60 s | Có (cảnh xe hỏng, video mô phỏng) |
| Xanh tối thiểu 5 s / từ chối lệnh | Chỉ thẻ chữ, chưa có cảnh |
| Chân LED chập → nháy vàng | Chỉ thẻ chữ, chưa có cảnh |
| Mất điện (khởi động nháy vàng 4 s) | Chưa có cảnh |

## Xe máy (16/11, cờ `--xe-may`)

Hiển (16/11): xe hơi trông như chiếm hết làn; thêm xe máy vào demo 3D, **sa bàn in giữ nguyên**.

- **Kích thước xe hơi giữ 75 × 31 mm.** So với làn 60 mm (~3,5 m), tỉ lệ này bằng xe 4,4 × 1,8 m: đúng thực tế. Xe trông như chiếm cả làn vì luôn chạy giữa làn, không có gì đi bên cạnh.
- Có `--xe-may <hệ số>` thì mỗi làn chia 2 làn con:
  - xe hơi dạt về phía tim đường (tâm cách tim 21 mm);
  - xe máy chạy làn con sát lề (tâm cách tim 49,5 mm), 34 × 13 mm (~2,0 × 0,75 m), có người lái đội mũ (`linh_kien_3d.build_moto`).
- Xe máy bám xe, dừng đèn, chống chặn ngã tư như xe hơi nhưng không tương tác ngang với xe hơi. Xe máy rút số ngẫu nhiên riêng, nên quỹ đạo xe hơi gần như không đổi.
- Bộ điều khiển minh họa của mô phỏng tính hàng đợi theo **xe con quy đổi** (PCU: xe máy 0,3).
- Thêm 2 luật, chỉ bật khi có xe máy (chúng làm lộ 2 chỗ chồng hình vốn có):
  - không vào ngã tư khi có xe hướng ngang đang kẹt trong lòng ngã tư;
  - xe vào bãi biến mất khi đầu xe vào sâu 20 mm.
- **Không bật cờ thì kịch bản ra giống hệt từng byte bản trước** (đã so cảnh chính và cảnh vượt).
- Nhãn có thêm cột 6 là lớp: 0 = ô tô, 1 = xe máy. `video_ml.py dataset` tự ghi `names: o_to, xe_may`.

Bộ video mới nằm ở `../video_xe_may_5nut/` (hệ số 1,5; seed và tham số như cũ):
- Kịch bản `kich_ban_*.json`, nhãn `nhan_*.json`, video sạch `_dau_vao_vision/video_*.mp4`.
- Render lại: `bash render_tat_ca.sh [tên ...]`.

Khác bản cũ:
- **Xe hỏng:** làn ngang J1 làm thưa cả làn con xe máy; xe máy trên J1_N tắt (`DOC1_NAM~M` hệ số 0) để làn kẹt hẳn.
- **Cảnh vượt:** xe máy vẫn lách qua. Lượt vượt nay ở giây 36,4 (cũ 22,1), nên clip cắt đoạn `vuot` 32,8–41,3.
- Các mốc khác giữ nguyên: xe hỏng đứng yên 28,7 s, xanh tối đa 75 s, nút khẩn 8/22/27 s, mất mạng 8/13/20/38 s.

**Model cũ `yolo11n_sa_ban.onnx` trên khung có xe máy:** ô tô 65/70, **xe máy 10/105**, nên phải huấn luyện lại model 2 lớp (xem bước Model).

## Còn lại

- Luật STUCK mới chỉ được thử trên video vòng hở (xem "Cảnh xe hỏng v2"); chưa thử trên sa bàn có xe thật.
- Trên Pi thật:
  - chạy `sync_to_pi.sh`, mang theo video và ROI mới;
  - đo FPS với `VISION_NODE_IDS=J1..J5`.
- Commit file ROI trong repo: chờ Hiển quyết.

## Giới hạn

- Ảnh và video là **render 3D mô phỏng**, không phải ảnh camera. Hộp đèn trong video trình diễn là hình vẽ minh họa; sa bàn thật dùng module LED nằm phẳng, không có trụ.
- Video là **vòng hở**: xe không dừng theo đèn thật.
- Tốc độ xe chỉ là ước lượng.
