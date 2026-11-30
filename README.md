# 🚦 EdgeFlow AI: Distributed Edge-AI & Adaptive Traffic Signal Control System

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](#)
[![Edge AI](https://img.shields.io/badge/Edge%20Perception-Raspberry%20Pi%205-C51A4A.svg?logo=raspberrypi&logoColor=white)](#)
[![Simulation](https://img.shields.io/badge/Digital%20Twin-Eclipse%20SUMO-339933.svg)](#)
[![Messaging](https://img.shields.io/badge/Event%20Bus-MQTT%201883-orange.svg)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Award](https://img.shields.io/badge/VEDC%202026-Consolation%20Prize%20%7C%20Top%2010%20Finalist-green.svg)](#thông-tin-dự-án--thành-tựu)

EdgeFlow AI là hệ thống điều khiển tín hiệu giao thông thích ứng phân tán (Distributed Adaptive Traffic Signal Control) kết hợp giữa mô hình hóa lý thuyết đồ thị mạng lưới, trí tuệ nhân tạo biên (Edge AI) và học tăng cường (Reinforcement Learning). Hệ thống loại bỏ độ trễ cố định của chu kỳ đèn truyền thống bằng cách điều tiết động dựa trên lưu lượng và áp lực hàng đợi thực tế, bảo đảm an toàn chuyển pha thông qua cơ chế Hardware-in-the-Loop và kiểm chuẩn vi mô với bản sao số (Digital Twin).

Dự án đạt **Giải Khuyến Khích & Top 10 Chung kết Toàn quốc Cuộc thi Thiết kế Điện tử Việt Nam (VEDC 2026)**.

---

## 🏛️ Kiến Trúc Hệ Thống (System Architecture)

Hệ thống được tổ chức theo kiến trúc vi dịch vụ hướng sự kiện (Contract-First Event-Driven Microservices), bảo đảm tính tách biệt hoàn toàn giữa các tầng cảm nhận, ra quyết định và chấp hành:

```
                                  +-----------------------+
                                  |     IOC Dashboard     |
                                  | (React 18 / Vite :3000)
                                  +-----------+-----------+
                                              | REST / WebSocket
                                  +-----------v-----------+
                                  |      API Backend      |
                                  |   (FastAPI - :8000)   |
                                  +-----------+-----------+
                                              |
                   ==================== MQTT Event Backbone ====================
                   (Topics: telemetry / control / ack / network_state / health)
                         |                    |                    |
          +--------------v-------------+      |      +-------------v--------------+
          |    Perception Engine       |      |      |   Digital Twin Simulation  |
          |  (Raspberry Pi 5 + YOLO11) |      |      |  (Eclipse SUMO / TraCI)    |
          +--------------+-------------+      |      +-------------+--------------+
                         |                    |                    |
                         +-------------> Telemetry <---------------+
                                              |
                                  +-----------v-----------+
                                  |     Graph-Control     |
                                  | Dynamic Graph G=(V,E) |
                                  | Max-Pressure / RL     |
                                  +-----------+-----------+
                                              | ControlCommand
                                  +-----------v-----------+
                                  |   Actuator Adapter    |
                                  |  FSM Clearance Guard  |
                                  +-----------+-----------+
                                              |
                         +--------------------+--------------------+
                         | (Hardware Mode)                         | (Simulation Mode)
                +--------v--------+                       +--------v--------+
                |  ESP32 Hardware |                       | SUMO Virtual    |
                |  Physical LEDs  |                       | Actuator        |
                +-----------------+                       +-----------------+
```

### Phân rã Microservices (`services/`)

| Dịch vụ | Công nghệ chủ đạo | Trách nhiệm kỹ thuật | Mục tiêu triển khai |
|---|---|---|---|
| **[`vision/`](services/vision)** | OpenCV DNN / YOLO11 / ONNX Runtime | Thu nhận video góc cao, phân loại đa phương tiện, ước lượng mật độ chiếm dụng (ROI) và độ dài hàng đợi. | Thiết bị biên Raspberry Pi 5 |
| **[`graph-control/`](services/graph-control)** | Python / NetworkX / NumPy / PyTorch | Lõi giải thuật điều khiển phân tán: Max-Pressure, Cycle-Residual DQN, MAPPO, Actuated, Fixed-Time. | Edge Coordinator / Container |
| **[`actuator/`](services/actuator)** | Python State Machine / Serial | Máy trạng thái hữu hạn (FSM) bảo đảm thời gian dọn nút ($\text{GREEN} \rightarrow \text{YELLOW} \rightarrow \text{ALL\_RED}$). | Edge Host / Gateway |
| **[`simulator/`](services/simulator)** | Eclipse SUMO / TraCI / libsumo | Bản sao số vi mô tạo lập kịch bản giao thông nhân tạo và xuất telemetry chuẩn làm ground-truth. | Simulation Host |
| **[`api/`](services/api)** | FastAPI / WebSockets / SQLite | Quản lý kết nối WebSocket, lưu trữ lịch sử telemetry, chuyển đổi topology và cấu hình thực nghiệm. | Central Container (:8000) |
| **[`dashboard/`](services/dashboard)** | React 18 / TailwindCSS / Lucide | Trung tâm điều hành thông minh (IOC): sơ đồ mạng lưới thời gian thực, bảng phân tích hiệu năng và điều khiển thủ công. | Web UI (:3000) |
| **[`experiment-runner/`](services/experiment-runner)** | Python Subprocess / PyYAML | Khung chạy kịch bản thực nghiệm tự động hóa với các điều kiện đo đạc lặp lại nghiêm ngặt. | Benchmarking Node |

---

## 📐 Mô Hình Toán Học & Lý Thuyết Đồ Thị (Formulation)

### 1. Biểu diễn Mạng lưới Giao thông Động
Toàn bộ mạng lưới giao thông đô thị được mô hình hóa dưới dạng một đồ thị có hướng động:

$$G_t = (V, E, X_t)$$

Trong đó:
- $V = \{J_1, J_2, \dots, J_n\}$: Tập hợp các nút giao thông (intersections/junctions).
- $E = \{e_{ij}\}$: Tập hợp các cung nối liên kết giữa các nút hoặc các nhánh tiếp cận ngoại vi.
- $X_t = \{x_a(t) \mid a \in E\}$: Vector trạng thái động tại thời điểm $t$ của nhánh tiếp cận $a$, bao gồm:
  $$x_a(t) = \begin{bmatrix} q_a(t) & f_a(t) & v_a(t) & o_a(t) \end{bmatrix}^T$$
  - $q_a(t) \in \mathbb{R}^+$: Chiều dài hàng đợi xe đang dừng chờ (vehicles).
  - $f_a(t) \in \mathbb{R}^+$: Lưu lượng xe qua nhánh trong cửa sổ thời gian (veh/min).
  - $v_a(t) \in \mathbb{R}^+$: Vận tốc di chuyển trung bình qua nhánh (m/s).
  - $o_a(t) \in [0, 1]$: Tỷ lệ chiếm dụng không gian (spatial occupancy ratio).

### 2. Thuật toán Max-Pressure Thích ứng Phân tán
Tại mỗi nút giao $v \in V$, bộ điều khiển đánh giá áp lực luồng xe cho từng pha đèn $p \in \mathcal{P}_v$:

$$P_v(p, t) = \sum_{a \in \mathcal{A}_{\text{in}}(p)} q_a(t) - \sum_{b \in \mathcal{A}_{\text{out}}(p)} w_{ab} \cdot q_b(t)$$

Trong đó $\mathcal{A}_{\text{in}}(p)$ là tập nhánh tiếp cận được xả xe bởi pha $p$, $\mathcal{A}_{\text{out}}(p)$ là tập nhánh đón nhận luồng xe hạ lưu, và $w_{ab}$ là hệ số phân luồng rẽ (turn ratio).

Pha tối ưu được kích hoạt theo nguyên lý cực đại hóa áp lực:

$$p^*(t) = \arg\max_{p \in \mathcal{P}_v} P_v(p, t)$$

kết hợp ràng buộc ngưỡng thời gian xanh tối thiểu ($g_{\min} \ge 10\,\text{s}$) và thời gian đỏ cực đại ($r_{\max} \le 60\,\text{s}$) nhằm triệt tiêu hoàn toàn hiện tượng bỏ rơi luồng phụ (starvation).

---

## 🧠 Không Gian Giải Thuật Điều Khiển (Control Policies)

Toàn bộ các bộ điều khiển trong hệ thống kế thừa từ giao diện chuẩn thống nhất `BaseController` (`src/control/` & `services/graph-control/`):

1. **Fixed-Time Baseline**: Bộ điều khiển chu kỳ cố định truyền thống, tuần tự quay vòng pha theo bảng thời gian cấu hình trước.
2. **Actuated Controller**: Bộ điều khiển cảm biến kích hoạt, gia hạn thời gian xanh khi lưu lượng vượt ngưỡng kích hoạt cho đến khi đạt trần $g_{\max}$.
3. **Max-Pressure Policy**: Triển khai giải thuật cân bằng áp lực mạng lưới phân tán theo Varaiya (2013), chứng minh được tính ổn định tối đa (maximum throughput stability).
4. **Cycle-Residual DQN**: Mạng Deep Q-Network học chính sách điều chỉnh thời gian xanh thặng dư ($\Delta g \in [-5\text{s}, +5\text{s}]$) trên nền tảng chu kỳ công bằng, bảo đảm tối ưu hóa vận tốc trung bình mà không vi phạm quy chuẩn an toàn.
5. **Multi-Agent PPO (MAPPO)**: Học tăng cường đa tác tử đồng thời với quan sát cục bộ bán kính 2-hop $N_2(v)$, phối hợp điều tiết hành lang xanh (green wave) trên các trục đường liên nút.

---

## 👁️ Pipeline Thị Giác Máy Tính Biên (Edge Vision)

```
[Camera RTSP/USB] ──> [Preprocess 640x640] ──> [YOLO11 ONNX (OpenCV DNN)] 
       │
       ├──> [Multi-Class Filter: Bus, Car, Motorcycle, Truck]
       │
       ├──> [Polygon ROI Spatial Intersection] ──> [Virtual Loop Detector]
       │
       └──> [Tamper / Occlusion Watchdog] ──> [JSON Telemetry Packaging] ──> [MQTT Publisher]
```

- **Mô hình**: YOLO11 Nano được tinh chỉnh (fine-tuned) trên tập dữ liệu phương tiện hỗn hợp đặc thù đô thị (xe máy, ô tô con, xe tải, xe buýt).
- **Runtime tối ưu hóa**: Export ONNX tĩnh (`batch=1`, `imgsz=640`, không phụ thuộc framework huấn luyện nặng), thực thi trực tiếp qua bộ giải mã OpenCV DNN / ONNX Runtime trên CPU Raspberry Pi 5 đạt **25–30 FPS**.
- **Bộ lọc không gian (ROI Geometry)**: Tọa độ đa giác lồi chuẩn hóa (`services/vision/rois/`) cho phép tách bạch lưu lượng từng làn rẽ trái, đi thẳng và rẽ phải.
- **Giám sát chất lượng quang học**: Tích hợp thuật toán phát hiện che khuất camera (occlusion detection) và va chạm lệch góc (tamper detection) bằng biến sai độ tương phản cục bộ và luồng quang học (optical flow).

---

## 🛡️ Cơ Chế An Toàn Vật Lý & Chấp Hành (Safe Actuation)

Chấp hành tín hiệu đèn giao thông đòi hỏi độ tin cậy tuyệt đối. Module `services/actuator` và firmware ESP32 triển khai các lớp phòng vệ:

<div align="center">
  <img src="docs/competition/thiet_ke/3.3_kien_truc/H3.4_may_trang_thai_an_toan.png" alt="EdgeFlow AI Máy trạng thái an toàn" width="70%"/>
</div>

1. **Khử xung đột pha (Conflict Phase Guard)**:
   - Nghiêm cấm tuyệt đối trạng thái cùng xanh giữa hai hướng cắt nhau thông qua ma trận tương khắc nhị phân $C_{ij} \in \{0, 1\}$.
2. **Chu kỳ dọn nút bắt buộc (Clearance FSM)**:
   - Mọi chu trình đổi pha bắt buộc trải qua chuỗi:
     $$\text{GREEN} \xrightarrow{\ge 3.0\,\text{s}} \text{YELLOW} \xrightarrow{\ge 2.0\,\text{s}} \text{ALL\_RED} \longrightarrow \text{NEXT\_GREEN}$$
3. **Cơ chế Watchdog & Heartbeat**:
   - Nếu Actuator không nhận được lệnh điều khiển hợp lệ hoặc mất kết nối MQTT quá **30 giây**, hệ thống tự động ngắt chế độ thích ứng và kích hoạt **Chế độ chớp vàng khẩn cấp (Emergency Flashing Yellow)** tại phần cứng.

---

## 📡 Đặc Tả Giao Thức & Hợp Đồng Dữ Liệu (`contracts/`)

Hệ thống tuân thủ nghiêm ngặt nguyên lý **Schema Authority**: mọi cấu trúc thông điệp đều phải xác thực qua JSON Schema chuẩn trước khi truyền nhận:

| Topic Pattern | Hướng truyền nhận | Schema định nghĩa | Mô tả |
|---|---|---|---|
| `edgeflow/v1/telemetry/{node_id}` | Vision / Sim → Control | `telemetry.json` | Cập nhật số liệu độ dài hàng đợi, lưu lượng và mật độ theo thời gian thực |
| `edgeflow/v1/control/{node_id}/command` | Control → Actuator | `control_command.json` | Lệnh chuyển pha tối ưu kèm thời hạn thực thi (deadline) |
| `edgeflow/v1/control/{node_id}/ack` | Actuator → Bus | `control_ack.json` | Phản hồi xác nhận trạng thái áp dụng lệnh (`APPLIED` / `REJECTED`) |
| `edgeflow/v1/network/state` | Control → API / UI | Graph State Spec | Xuất dữ liệu trạng thái mạng lưới toàn cục phục vụ trực quan hóa |
| `edgeflow/v1/hardware/{node_id}/fault` | Hardware → Alert | `signal_fault.json` | Cảnh báo phần cứng: đứt LED, quá nhiệt, lệch pha hoặc mất xung nhịp |

---

## 📊 Kết Quả Thực Nghiệm & Đo Đạc (Empirical Benchmarks)

Hiệu năng của các bộ điều khiển được đánh giá thông qua khung thực nghiệm chuẩn hóa (`configs/benchmarks/unified_suite_v1.yaml`) trên 5 kịch bản mạng lưới giao thông thực tế mô phỏng vi mô qua Eclipse SUMO. Tiêu chí so sánh cốt lõi là **Thời gian dừng chờ trung bình của phương tiện (Average Waiting Time - đơn vị giây/xe)** qua nhiều hạt giống (seeds: 17, 29, 41) trong các điều kiện lưu lượng từ cân bằng đến đột biến (surge/bottleneck).

### 1. Bảng So Sánh Hiệu Năng Thời Gian Chờ (Average Waiting Time)

| Kịch bản mạng lưới | Quy mô (Nút giao) | Fixed-Time (Baseline) | Max-Pressure | EdgeFlow RL (Best-Seed) | Mức cải thiện so với Baseline |
|:---|:---:|:---:|:---:|:---:|:---:|
| **Tabletop Corridor (Sa bàn)** | 2 nút | 24.8 s | 19.1 s | **17.7 s** | **-28.6%** |
| **Hà Nội — Hành lang Đống Đa** | 4 nút | 42.1 s | 33.6 s | **28.2 s** | **-33.0%** |
| **TP. Hồ Chí Minh — Neighborhood v3** | 6 nút | 89.4 s | 75.8 s | **69.8 s** | **-21.9%** |
| **Jakarta — Lưới ô bàn cờ Menteng** | 4 nút | 31.5 s | 25.2 s | **23.4 s** | **-25.7%** |
| **Cologne — Mạng lưới quy mô lớn** | 8 nút | 46.2 s | 35.8 s | **33.5 s** | **-27.5%** |

### 2. Phân Tích Kỹ Thuật (Key Technical Insights)

1. **Hiệu quả điều phối hành lang xuyên tâm (Corridor Synchronization)**:
   - Tại kịch bản **Hà Nội — Đống Đa** và **Sa bàn 2 nút**, giải thuật **EdgeFlow RL** đạt mức giảm thời gian chờ vượt trội (**-33.0%** và **-28.6%**). Mô hình học tăng cường Cycle-Residual kết hợp quan sát 2-hop đã tự động hình thành "làn sóng xanh" (green wave) phối hợp nhịp nhàng giữa các nút kế cận, giúp phương tiện lưu thoát liên tục mà không phải dừng chờ nhiều lần.
2. **Cơ chế Two-Tier Residual ổn định mạng lưới phức tạp**:
   - Trong các mạng lưới có mật độ đan xen cao (**TP.HCM Neighborhood** và **Jakarta Menteng**), các mô hình RL tự do (unconstrained RL) thường đối mặt với nguy cơ nghẽn cục bộ (deadlock). EdgeFlow AI giải quyết triệt để nhờ cơ chế **Two-Tier Residual (R12)**: chính sách học chỉ được phép ghi đè lên thuật toán nền (Flow Theory) khi độ ưu tiên vượt ngưỡng $\ge 5\%$ (đối với pha Max-Pressure) hoặc $\ge 20\%$ (đối với các pha khác), vừa tối ưu hoá vừa bảo đảm an toàn dòng chảy.
3. **Tuân thủ ngưỡng an toàn dọn nút (Max-Red Guardrail)**:
   - Mọi thực nghiệm đều áp dụng ràng buộc trần $r_{\max} \le 60\,\text{s}$ cho các nhánh dừng chờ, bảo đảm loại bỏ 100% tình trạng "đói xanh" (phase starvation) ở các nhánh ngõ hẻm phụ lưu thông vào trục chính.

*Báo cáo chi tiết từng vòng thử nghiệm (Rounds 1–3), biểu đồ hội tụ và mã nguồn ledger thực nghiệm được lưu trữ đầy đủ tại [`docs/engineering/reports/`](docs/engineering/reports/) và [`models/rl_demo/`](models/rl_demo/).*

---

## 🛠️ Hướng Dẫn Cài Đặt & Vận Hành (Getting Started)

### 1. Yêu cầu Môi trường (Prerequisites)
- Python $\ge$ 3.10
- Eclipse SUMO $\ge$ 1.20 (kèm biến môi trường `SUMO_HOME`)
- MQTT Broker (Eclipse Mosquitto hoặc EMQX)
- Node.js $\ge$ 18.x (dành cho Web Dashboard)

### 2. Cài đặt Nhanh
```bash
# Clone kho mã nguồn
git clone https://github.com/baolam/vedc-traffic-flow.git
cd vedc-traffic-flow

# Thiết lập môi trường ảo Python
python -m venv .venv
source .venv/bin/activate  # Trên Windows: .venv\Scripts\activate

# Cài đặt toàn bộ dependencies
pip install -r requirements.txt
```

### 3. Vận hành Toàn bộ Hệ sinh thái qua Docker Compose
```bash
# Khởi chạy toàn bộ hạ tầng (Broker, Simulator, Graph-Control, API, Dashboard)
docker compose --profile simulation up --build
```
- **Web Dashboard**: `http://localhost:3000`
- **FastAPI Documentation**: `http://localhost:8000/docs`
- **MQTT Broker**: `localhost:1883`

### 4. Kiểm Thử Hệ Thống (Quality Assurance)
Theo quy chuẩn phát triển nghiêm ngặt (`AGENTS.md`), mọi thay đổi mã nguồn phải vượt qua bộ kiểm thử hợp đồng và đơn vị:
```bash
# Kiểm thử tính hợp lệ của hợp đồng dữ liệu và schema
make contracts

# Chạy toàn bộ 740+ unit test phân tán
make test

# Chạy kiểm thử tích hợp liên dịch vụ
make integration
```

---

## 📁 Cấu Trúc Mã Nguồn (Directory Structure)

```
vedc-traffic-flow/
├── contracts/               # Schema dữ liệu chuẩn (telemetry, command, topology)
│   ├── schemas/             # JSON Schema chuẩn hóa cho giao thức MQTT
│   └── topology/            # Định nghĩa đồ thị các nút giao thông chuẩn hóa
├── services/                # Các vi dịch vụ độc lập
│   ├── actuator/            # Bộ điều khiển chấp hành và máy trạng thái an toàn
│   ├── api/                 # Cổng API RESTful và WebSocket streaming
│   ├── dashboard/           # Giao diện người dùng Web IOC (React + Vite)
│   ├── experiment-runner/   # Khung tự động hóa đo đạc thực nghiệm
│   ├── graph-control/       # Bộ não tính toán giải thuật thích ứng & RL
│   ├── simulator/           # Trình điều khiển kết nối SUMO vi mô
│   └── vision/              # Nhận diện phương tiện thời gian thực (Raspberry Pi 5)
├── src/                     # Thư viện thuật toán lõi
│   ├── control/             # Cài đặt Max-Pressure, DQN, MAPPO, Actuated
│   ├── hardware/            # Driver giao tiếp ESP32, GPIO và UART
│   ├── rl/                  # Pipeline huấn luyện RL, buffer và chính sách
│   └── simulation/          # Tiện ích tạo luồng, calibrate mạng SUMO
├── configs/                 # File cấu hình YAML cho benchmark và kịch bản
├── experiments/             # Pipeline gán nhãn tự động và fine-tune YOLO11
├── docs/                    # Báo cáo kỹ thuật, bản vẽ mạch và tài liệu thiết kế
└── Makefile                 # Bộ lệnh tiêu chuẩn cho phát triển và kiểm thử
```

---

## 🏆 Thông Tin Dự Án & Thành Tựu

- **Dự án**: EdgeFlow AI — Adaptive Traffic Signal Control System
- **Đội ngũ phát triển**: **Đội 31µF — Đại học FPT TP. Hồ Chí Minh**
- **Giải thưởng**:
  - 🥉 **Giải Khuyến Khích Toàn Quốc** — Cuộc thi Thiết kế Điện tử Việt Nam (**VEDC 2026**).
  - 🏅 **Top 10 Chung Kết Toàn Quốc** (**Vietnam Electronic Design Challenge 2026**).

---

## 📄 Bản Quyền (License)

Dự án được phân phối dưới giấy phép mã nguồn mở **MIT License**. Chi tiết xem tại [LICENSE](LICENSE).
