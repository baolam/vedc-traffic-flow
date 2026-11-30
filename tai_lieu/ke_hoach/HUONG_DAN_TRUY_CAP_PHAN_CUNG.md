# Hướng dẫn truy cập và dùng phần cứng EdgeFlow (cập nhật 23/10/2026)

File này nằm **ngoài git** vì có mật khẩu. Không chép mật khẩu vào repo. Đổi mật khẩu Pi trước khi vào mạng hội trường.

## 1. Sơ đồ khi chạy demo

```
 Raspberry Pi 5 (raspberrypi)                 Mac / laptop (192.168.1.3 ở mạng B28.10)
 - service edgeflow-vision (systemd)          - Docker: mqtt :1883, graph-control,
   đọc video -> YOLO -> telemetry  --WiFi-->    api :8000, dashboard :3000
 - USB: /dev/ttyUSB0, /dev/ttyUSB1                         |
   cấp nguồn + log cho 2 ESP32                             | WiFi (MQTT)
                                                           v
                                 ESP32 J1 và J2: nhận lệnh, gửi ACK + health
```

- ESP32 và Pi **chỉ nói chuyện qua WiFi/MQTT**. Cáp USB từ Pi sang ESP32 chỉ để cấp nguồn, xem log và nạp code.
- Broker MQTT chạy trên **Mac**. Mac phải bật Docker thì ESP32 mới nhận lệnh. Không có broker thì ESP32 tự chạy fallback (xanh 15 s mỗi pha).

## 2. Mạng

| Mạng | Mật khẩu | Dùng khi |
|---|---|---|
| `B28.10` | `123456789` | ở nhà (Mac đang là `192.168.1.3`) |
| `Công Thịnh` (hotspot của Thịnh) | `cth17122006` | lúc thi. iPhone: bật "Maximize Compatibility" (ESP32 chỉ chạy 2.4 GHz) |
| `Kingshouse A1-2-11-12` | `kingshouse2018` | dự phòng |

- **Pi** đã lưu cả 3 mạng, mạng nào có sóng thì tự vào.
- **ESP32 chỉ nhớ 1 mạng.** Đổi mạng thì làm đủ 3 bước:
  1. Trên Mac: `cd vedc-traffic-flow && bash src/hardware/set_network.sh "<SSID>" "<mật khẩu>"`. Script ghi `secrets.ini`, lấy IP Mac làm broker và build J1/J2.
  2. Nạp lại cả 2 board (mục 5).
  3. Sửa `MQTT_HOST=<IP Mac mới>` trong `~/vedc-traffic-flow/.env.rpi` trên Pi, rồi `sudo systemctl restart edgeflow-vision`.
- Xem IP Mac: `ipconfig getifaddr en0`. Xem IP Pi: `ssh pi@raspberrypi.local hostname -I` (hiện là `192.168.1.7`).

## 3. Vào Raspberry Pi

```bash
ssh pi@raspberrypi.local          # user pi, mật khẩu 123456 (Mac đã có key, không hỏi mật khẩu)
ssh pi@192.168.1.7                # nếu .local không phân giải được
```

- `sudo` cần mật khẩu: `echo 123456 | sudo -S <lệnh>`.
- Code nằm ở `~/vedc-traffic-flow`. Repo private nên **Pi không git clone được**. Đẩy code từ Mac bằng `bash infra/rpi/sync_to_pi.sh pi@raspberrypi.local` (gửi cả phần chưa commit và `models/*.onnx`, có kiểm sha256).
- Cấu hình vision: `~/vedc-traffic-flow/.env.rpi`. Python: `~/vedc-traffic-flow/.venv-pi/bin/python`.

Service vision:

```bash
systemctl is-active edgeflow-vision                      # active = đang chạy
echo 123456 | sudo -S systemctl restart edgeflow-vision  # chạy lại sau khi sửa .env.rpi
echo 123456 | sudo -S systemctl stop edgeflow-vision     # tắt (giả lập mất camera)
journalctl -u edgeflow-vision -f                         # log trực tiếp
vcgencmd get_throttled                                   # 0x0 = nguồn ổn, không sụt áp/quá nhiệt
```

Pi không lên mạng: nghi thẻ microSD trước (thẻ 64 GB chập chờn). Mac chỉ đọc thẻ qua khe microSD của hub, mặt chữ úp xuống.

## 4. Trên Mac: Docker, dashboard, MQTT

Docker CLI không có trong PATH:

```bash
export PATH=/Applications/Docker.app/Contents/Resources/bin:$PATH
open -a Docker                                    # bật daemon, đợi khoảng 20 s
cd ~/Documents/AI/VEDC/vedc-traffic-flow
docker compose --profile hardware up -d           # mqtt, graph-control, api, dashboard
docker compose ps
docker compose stop graph-control                 # tạm dừng AI để điều khiển tay
docker compose start graph-control
```

- Dashboard: http://localhost:3000. API: http://localhost:8000/health (báo controller đang dùng, hiện là `edgeflow`).
- Xem mọi bản tin MQTT:

  ```bash
  docker exec edgeflow-mqtt mosquitto_sub -h localhost -v -t 'edgeflow/v1/#'
  ```

Python cho các công cụ test (tạo một lần):

```bash
uv venv -p 3.11 /tmp/edgeflow-demo && VIRTUAL_ENV=/tmp/edgeflow-demo uv pip install paho-mqtt jsonschema
PY=/tmp/edgeflow-demo/bin/python; D=src/hardware/demo
$PY $D/laptop_command_test.py --mqtt-host 127.0.0.1 status                 # J1, J2, vision có online không
$PY $D/laptop_command_test.py --mqtt-host 127.0.0.1 send J1 EW             # đổi pha tay (dừng graph-control trước)
$PY $D/laptop_command_test.py --mqtt-host 127.0.0.1 cycle J1 J2 --period 12
```

## 5. ESP32 J1/J2

| Board | Chân đèn | Nút khẩn | Kiểu nút |
|---|---|---|---|
| J1 | NS 23/22/21, EW 19/18/5 | **GPIO 16** | NC |
| J2 | NS 23/22/21, EW 19/18/5 | **GPIO 4** | NC |

Hai board đều nối nút qua tiếp điểm NC: **nhả = chạy, ấn = vàng nhấp nháy**. Xem `src/hardware/HUONG_DAN_LAP_RAP.md` mục 3a.

**Nạp firmware (từ Mac).** Cắm USB board vào Mac. Pi chưa cài công cụ nạp.

```bash
cd ~/Documents/AI/VEDC/vedc-traffic-flow/src/hardware
ls /dev/cu.wchusbserial*                                       # tìm cổng
uvx --from platformio pio run -e J1 -t upload --upload-port /dev/cu.wchusbserial1130
uvx --from platformio pio run -e J2 -t upload --upload-port /dev/cu.wchusbserial1130
```

- Không thấy cổng: thử cáp hoặc cổng khác. Cáp chỉ có dây nguồn thì không truyền dữ liệu.
- Kẹt ở `Connecting...`: giữ nút BOOT trên board.
- Nạp nhầm env (J1 vào board J2) thì board báo sai tên, đèn chạy nhưng nút đọc sai chân.

**Xem log serial.**

- Cách gọn nhất là để board cắm trên Pi:

  ```bash
  ssh pi@raspberrypi.local 'python3 /tmp/serlog.py /dev/ttyUSB0 30'
  ```

  Nếu chưa có `/tmp/serlog.py` trên Pi thì chép lên trước: `scp cong_cu_phan_cung/serlog.py pi@raspberrypi.local:/tmp/`.
  - Không biết `ttyUSB0` là J1 hay J2: đọc vài giây, dòng `Node [J1]`/`[J2]` hoặc `TRACE,...,J1,...` cho biết.
  - **Mở cổng trên Pi làm board khởi động lại** (khoảng 3 s đỏ hết rồi chạy tiếp). Không mở cổng giữa lúc đang trình diễn.
- Trên Mac:

  ```bash
  uv run -q --with pyserial python cong_cu_phan_cung/serlog.py /dev/cu.wchusbserial1130 30
  ```

  Ngày 22/10 USB trên Mac rớt liên tục ngay sau khi nạp, nghi do hub hoặc dây 5 V chung giữa hai board.

Dòng log quan trọng:

| Dòng | Nghĩa |
|---|---|
| `TRACE,<ms>,J1,G,R,GREEN` | NS xanh, EW đỏ. Mỗi lần đổi đèn có 1 dòng (bằng chứng timing, chấm bằng `verify_trace.py`) |
| `[WATCHDOG] Coordinator timeout` | không có lệnh quá 5 s, vào fallback |
| `[SAFE-STOP] Engaged` / `Released` | ấn / nhả nút khẩn |
| `MQTT Connect failed, rc=-2` | broker không tới được: Docker chưa chạy, hoặc sai IP |

**Dò dây đèn bằng firmware kiểm chân** (`cong_cu_phan_cung/pintest/`):
- Bật từng chân 23 → 22 → 21 → 19 → 18 → 5, mỗi chân 4 s, rồi tắt hết 4 s.
- Log in mức chân 4 và chân 16 mỗi khi đổi (để kiểm nút).
- Mỗi bước phải có đúng 2 module (N+S hoặc E+W) sáng cùng một màu. Ở bước tắt hết mà còn đèn sáng thì dây đèn đó đang cắm vào nguồn.

```bash
cd ~/Documents/AI/VEDC/cong_cu_phan_cung/pintest
uvx --from platformio pio run -e diag -t upload --upload-port /dev/cu.wchusbserial1130
```

Dò xong **phải nạp lại firmware thật** (`pio run -e J1|J2 -t upload`).

## 6. Kiểm cả hệ thống (đã làm 22–23/10, PASS)

Bằng chứng ở `bang_chung_2026-10-22/`.

| Bước | Lệnh / thao tác | Kết quả 22/10 |
|---|---|---|
| Logic firmware (chỉ chạy broker, tắt graph-control) | `$PY $D/laptop_command_test.py --mqtt-host 127.0.0.1 --topology tabletop_j1_j2_v1 test J1 J2 --with-watchdog --json <file>` | PASS 10/10 mỗi board. `expired_command` SKIP vì ESP32 chưa có giờ SNTP |
| Vòng kín có AI 180 s | ghi log `docker exec edgeflow-mqtt timeout 180 mosquitto_sub -h localhost -v -F '%U %t %p' -t 'edgeflow/v1/#' > run.log`, chấm `$PY $D/flow_report.py run.log --nodes J1,J2` | PASS 16/16. Đổi pha 4,9–6,4 s |
| Mất camera | dừng `edgeflow-vision` 40 s | vision OFFLINE sau 1 s; 2 ESP32 vào fallback sau 6 s; bật lại thì về HEALTHY sau 5 s |
| Nút khẩn | ấn rồi nhả từng nút | `SAFE_STOP`, vàng nhấp nháy, lệnh bị REJECTED; nhả thì ALL_RED rồi chạy lại |

## 7. Trước giờ thi

1. Mac và Pi vào hotspot `Công Thịnh`.
2. Chạy `set_network.sh` với hotspot, nạp lại J1/J2, sửa `MQTT_HOST` trên Pi, restart vision.
3. Đổi mật khẩu Pi: `passwd`.
4. Bật Docker → `docker compose --profile hardware up -d` → `status` thấy đủ J1, J2, vision → mở dashboard.
5. Nhả cả 2 nút khẩn (xoay ra). Nút đang ấn thì đèn vàng nhấp nháy.
