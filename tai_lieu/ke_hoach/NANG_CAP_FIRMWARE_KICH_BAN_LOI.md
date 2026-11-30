# Nâng cấp firmware ESP32 + kịch bản lỗi, sa bàn 5 nút (09/11/2026)

Trạng thái: đã duyệt và **đã làm trong working tree, chưa commit** (phiên 08–09/11 đêm). Đề xuất gốc giữ nguyên bên dưới.

**Kiểm 09/11 chiều [ĐK]:**
- Build `pio run` J1–J5: cả 5 exit 0.
- pytest `tests/unit tests/integration`: 452 test, 1 fail, 10 skip. Fail còn lại là `test_get_benchmarks_list`: test cần thư mục `artifacts/sumo_benchmark_*` có `benchmark_comparison_report.json`, máy này các thư mục đó rỗng (gitignored). Lỗi môi trường, có cả trên HEAD sạch.
- Đã sửa 2 test cũ còn kiểm hành vi trước nâng cấp: `test_signal_fault_and_db` (boot giờ có vàng nháy 4 s, `set_safe_stop` nhận `now`), `test_vision_phase_tracker` (health dùng `canonicalPhaseString`).
- Rehearsal `--topology tabletop_5nut_v1 --controller edgeflow --duration 90` với `J3:wifi_drop@20+15 J5:kill@25+20 J2:safe_stop@30+8 J4:reboot@40=BROWNOUT`: **RESULT: PASS**. Mỗi khoảng mất kết nối đều có fault hoặc reboot giải thích; nút không lỗi vẫn APPLIED.
- Ngoài firmware, cùng chiều 09/11 (chưa commit, Hiển giao toàn quyền):
  - `services/api/db.py`: API **crash khi khởi động trong Docker** trên `main` (c389b15). `Path(__file__).parents[2]` lỗi IndexError vì trong container file nằm ở `/app/db.py`. Đã sửa: ở repo vẫn là `<repo>/data/edgeflow.db`, trong container là `/app/data/edgeflow.db`. Đã chạy lại compose `hardware`, API HEALTHY.
  - `services/dashboard/.../TopologyMap.jsx`: topology 5 nút bị vẽ chồng tấm bạt 2 nút và ghi "1200 × 600 mm". Giờ tấm bạt chi tiết chỉ vẽ cho bạt 2 nút; 5 nút dùng sơ đồ theo x/y, nhãn "1800 × 1200 mm, 5 nút". Đã chụp cả 2 topology bằng Chrome headless.
  - `services/vision/roi_manager.py`: ROI mặc định gắn sai nhãn (ô phía Tây mang tên `_N_IN`), do thứ tự ID lệch thứ tự ô. Chỉ ảnh hưởng chế độ không có file ROI.
- Còn mở: J4/J5 ở hàng dưới bị khung thông tin trạm che trên bản đồ dashboard (chọn trạm khác thì thấy). Vòng tròn J1/J2 trên hình bạt 2 nút lệch tâm ngã tư (có từ trước).
- Vẫn chưa kiểm trên board: F3, F8, F10, LED đứt, Wi-Fi nhiều mạng.
Ký hiệu: **[ĐK]** = đã kiểm (đọc code / tài liệu gốc / build), **[SL]** = suy luận, chưa kiểm trên board.
Không có board 32U trong tay: mọi thứ về hành vi thật của board đều là [SL] cho tới khi nạp.

Mốc còn lại: chung kết dự kiến 25/11 (VKU). Bán kết đã qua.

---

## 0. Trạng thái code lúc bắt đầu [ĐK]

- Working tree: `publishSignalFault()` đã có thân hàm; `platformio.ini` 5 env J1–J5, `board = esp32dev`, nút khẩn GPIO 4, NC.
- `pio run -e J1` build OK: RAM 13,8 %, Flash 59,5 % (779 693 / 1 310 720 B). Core Arduino-ESP32 **2.0.17** (`framework-arduinoespressif32 4.20017`).
- graph-control (`services/graph-control/main.py`) **chỉ nghe telemetry và command**, không nghe health hay ACK của ESP32. Nó không biết nút nào chết.
- API (`services/api/main.py`) đã nhận `signal_fault/#`, lưu DB, đẩy vào `recent_inter_service_events`. Dashboard **chưa có chỗ nào đọc** `signal_faults` (grep `services/dashboard/src` không ra).
- Lệnh từ graph-control **không có** `expires_at_ms` (chỉ `src/control/gateway.py` đặt, mà gateway chưa được nối, G5). Kiểm tra hết hạn trong firmware hiện không bao giờ chạy.
- Schema `signal_fault_event.json` bắt buộc `timestamp_ms`, nhưng firmware bỏ trường này khi chưa có SNTP. API vẫn lưu (chỉ log cảnh báo validate).
- Schema `health.json` **không** khóa `additionalProperties`, nên thêm trường vào health (lý do reset, số lần boot…) **không cần sửa contracts**.
- Mật khẩu hotspot ghi cứng làm mặc định trong `.ino` đến từ commit `c389b15` của **baolam** (05/11). Repo private, nhưng nằm trong lịch sử git.

### Simulator đang lệch firmware [ĐK]

| Chỗ | Firmware | `esp32_simulator.py` |
|---|---|---|
| Nhả nút khẩn | vào ALL_RED 2 s rồi mới xanh lại | chỉ bỏ cờ, giữ nguyên trạng thái cũ |
| Ấn nút khẩn khi đang chuyển pha | gửi ACK `FAILED` cho lệnh đang chờ | không gửi |
| Fault khi chưa có đồng hồ | bỏ `timestamp_ms` | luôn có `timestamp_ms` |
| Fault `ERR_CONFLICT_GUARD_TRIGGERED` | có (trong `writeHeads`) | không có |

Bước C phải sửa các chỗ này trước, rồi mới thêm luật mới.

---

## 1. Nghiên cứu

### 1.1 Đèn giao thông thật xử lý lỗi thế nào

- **Bộ giám sát độc lập (CMU/MMU, NEMA TS1/TS2).** Một thiết bị riêng, không phải bộ điều khiển, theo dõi điện áp thật ở đầu ra đèn. Khi thấy hai hướng xung đột cùng xanh, nó bỏ qua bộ điều khiển và ép cả nút sang **nháy (fail-safe flash)**. Các lỗi kích hoạt gồm Conflict, Red Fail (một kênh không sáng màu nào), Clearance Fail (thiếu vàng/đỏ chuyển tiếp) và Dual Indication [ĐK, theo tài liệu hãng/Iowa DOT, chưa đọc nguyên văn NEMA].
  Nguồn: [Iowa DOT SP 150514](https://ia.iowadot.gov/specifications/provisions/2015/SP-150514.pdf), [Econolite MMU-16E](https://www.econolite.com/wp-content/uploads/2021/10/cabinets-components-mmu16e-datasheet.pdf), [IMSA: CMU và MMU](https://open-exam-prep.com/study-guides/imsa-traffic-signal-i/cabinet-wiring-and-components/cmu-and-mmu).
  → Với ta: `writeHeads()` chặn xanh kép **trong phần mềm**, tức là chính bộ điều khiển tự kiểm mình. Không có giám sát độc lập, không đọc ngược đầu ra. Có thể bổ sung một phần (mục 2.4).
- **Nháy khi lỗi (MUTCD 2009, 4D.30)**, nguyên văn: "a flashing yellow signal indication should be used for the major street", "a flashing red signal indication should be used for the other approaches unless flashing red signal indications are used on all approaches"; mọi đèn xanh phải tắt [ĐK].
  Nguồn: [MUTCD 2009 Ch. 4D](https://mutcd.fhwa.dot.gov/htm/2009/part4/part4d.htm).
- **Ra khỏi chế độ nháy (MUTCD 4D.31)**: không được đi từ vàng nháy sang đỏ "without first displaying the steady yellow signal indication"; với kiểu nháy đỏ toàn bộ, đỏ dọn đường nên dài khoảng 6 s; chuyển về bình thường ở đầu pha xanh của đường chính [ĐK].
  → **Firmware hiện vi phạm**: nhả nút khẩn đi thẳng từ vàng nháy sang ALL_RED, không có vàng đứng.
- Tần số nháy 50–60 lần/phút, thời gian sáng 1/2–2/3 chu kỳ (MUTCD 4D.28) [SL: chỉ đọc qua bản tóm tắt]. Firmware nháy 500 ms sáng/500 ms tắt = 60 lần/phút, sáng 1/2, nằm trong khoảng này.

### 1.2 QCVN 41:2024/BGTVT

- Điều 6.3.2: vàng nhấp nháy là "được đi nhưng phải quan sát, giảm tốc độ hoặc dừng lại nhường đường"; vàng đứng thì phải dừng trước vạch; đỏ là cấm đi [ĐK].
  Nguồn: [QCVN 41:2024 Điều 6](https://hethongphapluat.com/quy-chuan-ky-thuat-quoc-gia-qcvn-41-2024-bgtvt-ve-bao-hieu-duong-bo/dieu-6). Trang ghi tình trạng hiệu lực "Kiểm tra", nên cần đối chiếu Công báo nếu trích vào báo cáo.
- Điều 6 **không quy định** đèn làm gì khi sự cố hay mất điện, không nói đèn tắt nghĩa là gì, và không quy định thời gian vàng [ĐK, cho Điều 6; các điều khác chưa đọc].
- Kết luận: chọn **vàng nháy cả hai hướng** khi lỗi là hợp QCVN (mọi người phải quan sát, nhường đường) và giống cách vận hành ban đêm phổ biến ở Việt Nam [SL]. Thêm lý do: schema chỉ có `FLASHING_YELLOW` trong enum `clearance_state`; nháy đỏ sẽ phải sửa contracts. **Đề xuất giữ vàng nháy cả hai hướng.**

### 1.3 Khả năng của ESP32 / Arduino 2.0.17

| Tính năng | Kết luận | Mức kiểm |
|---|---|---|
| `WiFiMulti` | Có trong core; `run(connectTimeout=5000)`. **Có thể chặn tới 5 s**, nên không gọi trong vòng lặp đèn. Tự viết: thử lần lượt 2–3 cặp SSID ↔ IP broker, không chặn | [ĐK] API; [SL] mức chặn |
| Thời gian chặn của `mqttClient.connect()` | TCP connect của `WiFiClient` mặc định **3 s** (`WIFI_CLIENT_DEF_CONN_TIMEOUT_MS 3000`), cộng chờ CONNACK theo `setSocketTimeout(2)`, tổng **≈ 5 s**. `WiFiClient::setTimeout(s)` đổi được timeout connect | [ĐK] mã nguồn core; [SL] số đo thật |
| Watchdog 10 s | > 5 s nên không reset. Nhưng trong ~5 s đó **nút khẩn không được đọc, đèn nháy đứng hình, max green/fallback trễ tới 5 s** | [ĐK] đọc code |
| `esp_reset_reason()` | Phân biệt POWERON / SW / PANIC / INT_WDT / TASK_WDT / BROWNOUT | [ĐK] tài liệu ESP-IDF |
| `RTC_NOINIT_ATTR` | Giữ qua reset mềm/watchdog, **mất khi mất điện**; qua brownout thì không chắc, cần magic + checksum | [ĐK] forum Espressif; [SL] brownout |
| NVS (`Preferences`) | Giữ qua mất điện. Dùng cho bộ đếm boot (ghi 1 lần mỗi lần boot, không lo mòn flash) | [ĐK] |
| Brownout detector | sdkconfig của core: `CONFIG_ESP32_BROWNOUT_DET_LVL=0` (mức thấp nhất) | [ĐK] |
| `OUTPUT` = `0x03` (= `INPUT|0x02`) | Chân output vẫn bật bộ đệm vào, nên `digitalRead()` đọc được mức thật ở chân để **đọc ngược** | [ĐK] header; [SL] trên board |
| OTA | Bảng phân vùng mặc định có 2 khe app 1,25 MB; firmware 0,78 MB nên vừa. **Không làm trước chung kết**: 5 board đều cắm USB gần Pi/laptop; ArduinoOTA không mật khẩu thì ai cùng mạng hotspot cũng nạp đè được; thêm một đường lỗi mới mà không có board để thử | [ĐK] dung lượng; khuyến nghị |

Nguồn: [Arduino-ESP32 Wi-Fi API](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/wifi.html), [PubSubClient.h](https://github.com/knolleary/pubsubclient/blob/master/src/PubSubClient.h), [ESP-IDF misc system API](https://docs.espressif.com/projects/esp-idf/zh_CN/v5.1.6/esp32/api-reference/system/misc_system_api.html), [esp32.com: RTC_NOINIT](https://esp32.com/viewtopic.php?p=71096); mã nguồn core trong `~/.platformio/packages/framework-arduinoespressif32`.

---

## 2. Đề xuất thay đổi firmware (chỉ `src/hardware`, không đụng contracts)

| # | Thay đổi | Giải quyết lỗ hổng | Rủi ro |
|---|---|---|---|
| F1 | **Hàng đợi sự kiện gửi đi**: ring buffer 8 fault (đã serialize), xả khi MQTT nối lại. Mỗi event ghi `details.occurred_uptime_ms`, `details.queued_ms`; nếu lúc xả đã có đồng hồ thì tính ngược `timestamp_ms = epoch_now − (millis − occurred)` | 1, 9 | thấp |
| F2 | Phát đủ mã lỗi trong schema (bảng 2.1) | 2 | thấp |
| F3 | **Giảm thời gian chặn**: `espClient.setTimeout(1)` + `setSocketTimeout(1)`, nên tối đa ≈ 2 s thay vì ≈ 5 s. Đọc nút khẩn và cập nhật đèn nháy **ngay trước và sau** lần thử kết nối. Thử kết nối lại giãn dần 2 → 4 → 8 → 10 s | 8 | thấp |
| F3b | (Phương án lớn hơn, **không khuyên trước chung kết**) Tách đèn sang task FreeRTOS riêng ưu tiên cao, mạng ở task khác, trao đổi qua queue. Đèn không bao giờ đứng, nhưng thêm lỗi đồng bộ mà không có board để thử | 8 | trung bình |
| F4 | **Wi-Fi nhiều mạng không chặn**: tối đa 3 cặp `SSID/PASS/BROKER` trong `secrets.ini` (`WIFI_SSID_2`…). Mỗi lần mất mạng chỉ gọi `WiFi.begin` mạng kế tiếp sau 10 s (không phải `disconnect/begin` mỗi 3 s như hiện nay; DHCP trên hotspot có thể lâu hơn 3 s nên vòng cũ có thể tự huỷ kết nối đang dở [SL]). `set_network.sh` nhận nhiều mạng | 4 | thấp |
| F5 | **Bỏ mật khẩu khỏi `.ino`**: thiếu `secrets.ini` thì `#error` khi build. Phải báo baolam trước (commit của baolam), **đổi mật khẩu hotspot** vì nó còn trong lịch sử git | 5 | thấp; cần nhắn baolam |
| F6 | **Boot / reset**: đọc `esp_reset_reason()`, đếm boot trong NVS. Health thêm `reset_reason`, `boot_count`, `free_heap`. Reset bất thường (BROWNOUT, PANIC, *_WDT) thì gửi `ERR_HARDWARE_DEFECT` (vào hàng đợi F1, nên vẫn tới nơi dù mạng chưa lên) | 6, 7 | thấp |
| F7 | **Trình tự khởi động có nháy** (startup flash, giống tủ đèn thật): vàng nháy 4 s → vàng đứng 3 s → ALL_RED 2 s → xanh NS. Người xem thấy ngay "nút này vừa reset". Nhả nút khẩn cũng đi **vàng đứng 3 s → ALL_RED 2 s** (sửa vi phạm MUTCD 4D.31) | 6, 1.1 | thấp; mất thêm 7 s lúc boot |
| F8 | **Đọc ngược đầu ra** (`digitalRead` sau mỗi `writeHeads`, lệch quá 2 lần liên tiếp): chân bị chập GND/3V3 hay hàn chạm thì vào vàng nháy + `ERR_HARDWARE_DEFECT`. **Không** phát hiện được LED đứt (mục 2.2) | 3 (một phần) | [SL] cần thử trên board: nếu module kéo chân quá mạnh có thể báo nhầm, nên có cờ `-D OUTPUT_READBACK=0` để tắt |
| F9 | **Đồng hồ**: `configTime(0,0, NTP_SERVER, "pool.ntp.org", "time.google.com")`. Hotspot điện thoại có Internet; macOS không tự chạy NTP server nên mặc định "NTP = broker = laptop" sẽ không bao giờ đồng bộ [SL]. Health thêm `clock_synced`. Nhiều lệnh `EXPIRED` liên tiếp (≥ 3) thì coi đồng hồ sai: gửi fault và bỏ qua `expires_at_ms` | 9 | thấp |
| F10 | (tuỳ chọn) Lệch giờ bật Wi-Fi theo nút (J1 0 ms, J2 400 ms…) + `WiFi.setTxPower(WIFI_POWER_11dBm)` để giảm dòng đỉnh khi 5 board cùng hub | 7 | [SL] chưa đo; sa bàn nhỏ nên công suất thấp vẫn đủ sóng |

### 2.1 Gán mã lỗi (không thêm mã mới, chỉ dùng enum có sẵn)

| Mã | Khi nào phát | Mức |
|---|---|---|
| `ERR_COORDINATOR_TIMEOUT` | có rồi: > 5 s không có lệnh | WARNING |
| `ERR_BROKER_DISCONNECT` | khi MQTT nối lại sau khi rớt; `details.down_ms`, `details.wifi_lost` (gửi lúc **mất** thì không tới ai được) | WARNING |
| `ERR_FEEDBACK_MISMATCH` | có rồi: `target_phase_id` lạ | WARNING |
| `ERR_CONFLICT_GUARD_TRIGGERED` | có rồi | CRITICAL |
| `ERR_SAFE_STOP_ENGAGED/RELEASED` | có rồi. Nút NC: **đứt dây cũng đọc là "đang ấn"**, nên an toàn khi hỏng (fail-safe) | CRITICAL / INFO |
| `ERR_MIN_GREEN_VIOLATION` | lệnh đổi pha bị từ chối vì chưa đủ min green. **Tối đa 1 lần mỗi pha xanh** để không làm ngập DB (graph-control gửi lệnh mỗi chu kỳ telemetry) | INFO |
| `ERR_EMERGENCY_OVERRIDE` | lệnh override từ dashboard (`command_id` bắt đầu `cmd-override-`) được APPLIED | INFO |
| `ERR_HARDWARE_DEFECT` | reset bất thường (F6), đọc ngược lệch (F8), đồng hồ sai (F9, `details.kind`) | CRITICAL / WARNING |

### 2.2 LED đứt / module hỏng (lỗ hổng 3)

- Mỗi màu cắm thẳng vào GPIO, N//S và E//W mắc song song. **Firmware không có cách nào biết LED có sáng hay không** [ĐK: không có đo dòng].
- Phương án phần cứng (giống "Red Fail" của MMU): thêm 1 điện trở shunt ở dây GND chung của mỗi cặp module (NS, EW), đọc bằng ADC1 GPIO 34/35 (ADC2 không dùng được khi bật Wi-Fi). Dòng tụt ~½ thì 1 trong 2 module hỏng; tụt về 0 thì cả hướng tối. Cần: 10 điện trở, hàn lại 5 đế, đo dòng thật của module để đặt ngưỡng. **Chưa biết module nối GND chung hay không**, nên phải xem module thật trước.
- **Khuyến nghị**: không làm trước chung kết; ghi vào báo cáo là giới hạn. Firmware chuẩn bị sẵn khung `#ifdef LED_SENSE` để sau này bật.

---

## 3. Bảng kịch bản lỗi (mỗi nút J1–J5)

Cột "Hiện tại" là hành vi đã đọc trong code. Cột "Đề xuất" chỉ ghi phần thay đổi. **(svc)** = cần sửa service của đội, phải hỏi trước.

| # | Kịch bản | Phát hiện | Đèn làm gì | Báo lên MQTT | Dashboard hiện | Phục hồi | Cách test |
|---|---|---|---|---|---|---|---|
| K1 | **Mất Wi-Fi** | `WiFi.status() != WL_CONNECTED`; 5 s không lệnh → watchdog | Hiện tại: giữ pha đang chạy, sau 5 s chạy cố định 15 s/pha. Không đổi | Lúc mất: không gửi được gì (broker phát LWT `OFFLINE` sau keepalive ~15–22 s [SL]). **Đề xuất**: fault vào hàng đợi; khi nối lại gửi `ERR_COORDINATOR_TIMEOUT` + `ERR_BROKER_DISCONNECT{down_ms, wifi_lost:true}` | `HEARTBEAT_LOST` (LWT) → khi về: event trong nhật ký | Tự nối lại (F4 thử mạng kế tiếp sau 10 s); lệnh đầu tiên đưa nút ra khỏi fallback | Simulator: `--inject wifi_drop@20+15` (ngắt client, không gửi gì, rồi nối lại); rehearsal kiểm: fallback ≤ 5,x s, 2 event tới sau khi nối lại, 4 nút khác không ảnh hưởng. Board thật: tắt hotspot 20 s |
| K2 | **Mất broker** (Mosquitto chết, Wi-Fi còn) | `mqttClient.connected()==false` | Như K1. **Đề xuất F3**: mỗi lần thử nối chặn ≤ 2 s; nút khẩn vẫn được đọc trước/sau | Như K1, `wifi_lost:false` | Như K1 | Tự nối lại, giãn 2→10 s | Rehearsal: `kill -STOP` mosquitto 20 s rồi `-CONT` / khởi động lại. Board: dừng container `mqtt` |
| K3 | **Mất graph-control** (broker còn) | 5 s không lệnh | Fallback 15 s/pha (có rồi) | `ERR_COORDINATOR_TIMEOUT` ngay (MQTT còn); health `FALLBACK_AUTONOMOUS` | `FALLBACK` | Lệnh đầu tiên → ra fallback, không cần reset | Rehearsal: kill graph-control lúc 20 s, chạy lại lúc 50 s; flow_report đếm khoảng fallback trên cả 5 nút |
| K4 | **Mất camera / vision** | graph-control: telemetry `confidence 0` → BlindNodeGate không gửi lệnh (G1, có rồi) | Sau 5 s: fallback | `ERR_COORDINATOR_TIMEOUT` | `SIGNAL_LOST` / `CAMERA_FAULT` (có rồi) | Có quan sát lại → lệnh lại | `--source fake:camera_lost` (đã PASS cho 5 nút) |
| K5a | **Lệnh sai**: JSON hỏng, sai `target_phase_id` | parse lỗi / `parsePhaseString` | Không đổi | ACK `REJECTED` (+ `ERR_FEEDBACK_MISMATCH` với phase lạ) | event WARNING | không cần | unit test simulator (có), thêm test fault |
| K5b | **Lệnh trễ** | `expires_at_ms` (chỉ khi có đồng hồ **và** lệnh có trường này: hiện **không có**) | Không đổi | ACK `EXPIRED` | — | — | unit test; ghi rõ: hiện graph-control không đặt TTL nên thực tế không chạy. MQTT QoS0 trên một kết nối TCP giữ thứ tự, và nối lại với clean session không phát lại lệnh cũ [SL theo chuẩn MQTT], nên rủi ro lệnh cũ tới muộn thấp |
| K5c | **Lệnh trùng / gửi lại** | không cần phát hiện: logic theo trạng thái | Cùng pha → kéo dài xanh (≤ max 60 s); pha đang chờ → `ACCEPTED` | ACK như bảng hiện có | — | — | có test |
| K5d | **Lệnh đổi pha quá sớm** | chưa đủ min green | Không đổi pha | ACK `REJECTED` + **`ERR_MIN_GREEN_VIOLATION` INFO, 1 lần/pha** | event INFO | — | unit test: 10 lệnh sớm → đúng 1 fault |
| K6 | **Nút khẩn** (hoặc đứt dây NC) | đọc GPIO 4, chống dội 50 ms | Vàng nháy cả 2 hướng; lệnh bị từ chối. **Đề xuất F7**: nhả nút → **vàng đứng 3 s** → ALL_RED 2 s → xanh pha cũ | `ERR_SAFE_STOP_ENGAGED/RELEASED`, ACK `FAILED` cho lệnh đang chờ | overlay SAFE_STOP (có rồi) | nhả nút | simulator `--inject safe_stop@20+10`; unit test trình tự TRACE Y-nháy → Y → R → G; board: ấn từng nút J1–J5 |
| K7 | **Reset / brownout giữa chừng** | `esp_reset_reason()` lúc boot | Lúc reset đèn tắt ~0,5–1 s (chân GPIO thả nổi) [SL], **không tránh được bằng firmware**. Sau đó F7: vàng nháy 4 s → vàng 3 s → đỏ 2 s → xanh NS | Health `reset_reason`, `boot_count`; nếu bất thường: `ERR_HARDWARE_DEFECT` CRITICAL (qua hàng đợi) | event CRITICAL "J3 reset: BROWNOUT, boot #7" | tự chạy lại; brownout lặp lại thì kiểm nguồn/hub | simulator `--inject reboot@30:BROWNOUT`; board: rút USB, bấm EN, cố tình treo loop (cờ debug) để thử watchdog |
| K8 | **LED hỏng / đứt dây** | **không phát hiện được** (2.2). F8 chỉ bắt chân bị chập | Chập: vàng nháy + fault. Đứt: đèn đó tối, firmware không biết | `ERR_HARDWARE_DEFECT{kind:"output_readback"}` | event CRITICAL | sửa dây, reset | board: chập 1 chân với GND qua 100 Ω (không nối thẳng) để thử F8. Simulator không mô phỏng được |
| K9 | **Đồng hồ sai / không có** | `isClockSynced()`; ≥ 3 lệnh `EXPIRED` liên tiếp | Thời gian an toàn **chỉ dùng `millis()`, không phụ thuộc đồng hồ** [ĐK] | Không đồng bộ: bỏ `timestamp_ms` (API đóng dấu giờ nhận); fault xếp hàng tự tính ngược giờ khi đã có đồng hồ. Sai: `ERR_HARDWARE_DEFECT{kind:"clock"}` | health `clock_synced:false` | F9: NTP dự phòng `pool.ntp.org` | unit test với `epoch_ms` lệch +1 h |
| K10 | **1 nút chết, 4 nút còn chạy** | LWT `OFFLINE` / không có health > 30 s (API) | Nút chết: **đèn tối hẳn**. Ngoài đời, đèn tối thường được coi như dừng mọi hướng (luật Mỹ); QCVN 41 Điều 6 không quy định | LWT `OFFLINE` | `HEARTBEAT_LOST` (có rồi) | cắm lại → K7 | rehearsal `--inject J3:kill@20` (không LWT thì `kill -9`): flow_report phải thấy J1, J2, J4, J5 vẫn APPLIED đều |
| K10' | … graph-control và nút hàng xóm | Hiện tại: graph-control **không biết** (không nghe health), vẫn gửi lệnh cho J3 (vô hại, mất trong không khí). Vision báo pha của J3 là `default` sau 15 s. Hàng xóm vẫn tính áp lực với hàng đợi J3 do camera thấy, **vẫn đúng** vì camera còn nhìn được | — | — | — | — | **(svc) đề xuất cho đội**: graph-control nghe `health/+`, nút `OFFLINE/SAFE_STOP/FALLBACK` thì không gửi lệnh và ghi log 1 lần; dashboard hiện danh sách `signal_faults`. **Không bắt buộc cho demo** |
| K11 | **Xung đột xanh** (bug phần mềm) | `writeHeads` | ALL_RED (có rồi). **Đề xuất**: chuyển sang vàng nháy + khoá 10 s, giống MMU ép nháy | `ERR_CONFLICT_GUARD_TRIGGERED` CRITICAL | event CRITICAL | tự thoát sau 10 s qua vàng đứng → đỏ | unit test gọi thẳng writeHeads('G','G') bằng cờ test; simulator |
| K12 | **USB / nguồn chập chờn khi 5 board cùng hub** | K7 (`BROWNOUT` trong `reset_reason`) | như K7 | như K7 | đếm boot tăng | **phần cứng**: hub có nguồn riêng ≥ 5 V 3 A hoặc mỗi board 1 cục sạc; F10 giảm dòng đỉnh [SL] | board: bật cả 5 cùng lúc, đọc `boot_count` sau 10 phút |

---

## 4. Thứ tự làm sau khi duyệt (bước C)

1. Sửa simulator cho khớp firmware hiện tại (bảng ở mục 0) + test cho các chỗ lệch.
2. Firmware F1, F2, F3, F6, F7, F9, F5 (sau khi đã nhắn baolam), F4, rồi F8, F10 nếu kịp. Mỗi mục làm song song ở simulator + test (`tests/unit/test_demo_esp32_logic.py`).
3. Simulator thêm `--inject` (wifi_drop, broker_drop, safe_stop, reboot:<reason>, kill) để rehearsal tạo lỗi có kịch bản.
4. `closed_loop_rehearsal.sh --topology tabletop_5nut_v1` thêm `--fault <spec>`; `flow_report.py` thêm mục "faults": đếm event theo mã, thời gian vào/ra fallback, kiểm 4 nút còn lại vẫn APPLIED.
5. Build cả 5 env, pytest toàn bộ, rehearsal các kịch bản K1–K4, K6, K7, K10.
6. Ghi rõ những gì **chưa kiểm trên board**: F3 số giây chặn thật, F8 đọc ngược, F10 dòng nguồn, LED đứt, Wi-Fi nhiều mạng với hotspot thật.

Ngoài phạm vi (cần hỏi đội): graph-control nghe health (K10'), dashboard hiện fault, schema cho phép thiếu `timestamp_ms` hoặc thêm mã `ERR_DEVICE_RESET` riêng.
