# CORTEXIUM: Context-Aware AI Driving Assistant & AR HUD Navigation System

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-green.svg)](https://github.com/ultralytics/ultralytics)
[![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-red.svg)](https://opencv.org/)
[![Google Maps API](https://img.shields.io/badge/Google%20Maps-Directions%20API-yellow.svg)](https://developers.google.com/maps/documentation/directions)

---

## 1. Project Title
**CORTEXIUM — Context-Aware AI Driving Assistant & Augmented Reality HUD System**

---

## 2. Overview
Driver distraction, tailgating, sudden lane departures, and situational blindness contribute significantly to roadway accidents worldwide. Traditional automotive navigation and safety systems operate in silos: turn-by-turn navigation occupies a separate screen requiring drivers to avert their eyes from the road, while basic Advanced Driver Assistance Systems (ADAS) often lack intelligent behavioral context and cohesive feedback.

**CORTEXIUM** is an end-to-end, context-aware driving assistant that unites **real-time computer vision**, **spatial geometry**, **Google Maps routing**, and a **futuristic cybernetic AR Heads-Up Display (HUD)**. Operating directly on dashcam video feeds or live webcam streams, Cortexium performs:
- Monocular vehicle detection and proximity collision risk assessment.
- Dynamic lane boundary detection and lateral lane drift measurement.
- Real-time driver behavior scoring with non-intrusive audio coaching alerts.
- Ground-anchored 3D curved AR navigation ribbons synchronized with GPS telemetry.
- Automated driving session safety analytics and downloadable multi-session PDF report generation.

---

## 3. Key Features
- **Real-Time Object Detection**: Uses YOLOv8 nano to detect and track vehicles (cars, motorcycles, buses, trucks) at edge-viable frame rates while filtering out ego-vehicle hood reflections.
- **Monocular Distance Estimation**: Calculates real-time distance in meters using pinhole camera geometric projection ($D = \frac{f \times H_{known}}{h_{bbox}}$) and triggers collision warnings when following distances drop below critical thresholds.
- **Lane Tracking & Stability Analysis**: Employs Canny edge detection, region-of-interest (ROI) filtering, and Probabilistic Hough Line Transforms to estimate lane centerlines and compute vehicle lateral lane deviation.
- **Dynamic Behavior Rule Engine**: Evaluates driver stability over sliding 30-frame windows, generating a dynamic 0–100 driving safety score with minimal, distraction-free actionable feedback.
- **GPS-Synchronized Google Maps Navigation**: Ingests GPS telemetry (latitude, longitude, speed, heading), anchors Google Maps Directions API polylines, prunes completed maneuvers, and automatically triggers dynamic re-routing when the vehicle deviates off-course.
- **Glassmorphic AR HUD Overlay**: Renders ground-anchored turn ribbons, tactical glass cards, telemetry rails, and alert banners in real time.
- **Asynchronous Audio Alert Manager**: Dedicated background worker thread powered by `pyttsx3` delivers spoken alerts with edge-triggered cooldowns to eliminate audio chatter.
- **Post-Session Analytics & PDF Reports**: Compiles session telemetry, tracks historical score trends across sessions, and generates publication-grade PDF safety performance reports using `fpdf2` and `matplotlib`.
- **Offline OCR Telemetry Extractor**: Includes an offline tooling pipeline leveraging `EasyOCR` to extract GPS coordinates, heading, and vehicle speed directly from dashcam video overlays.

---

## 4. Demo / Screenshots
> **Note on Visual Assets**: The system renders an interactive portrait HUD (`540x960` or native aspect ratio) entitled `CORTEXIUM OS`. Below are placeholders for live demo media:

```
+-------------------------------------------------------------------+
|  [Tactical Top Rail: Lat / Lon / Speed / Heading / Safety Score]  |
|                                                                   |
|             \                  /                                  |
|              \   [Car: 12.4m] /                                   |
|               \              /                                    |
|   <--- [Ground-Anchored 3D AR Turn Ribbon] --->                   |
|                 \          /                                      |
|                  \        /                                       |
|  [Tactical Card: Navigation & Maneuver Distance]                  |
+-------------------------------------------------------------------+
```
*(To add demo screenshots or GIFs, place your captured images inside an `assets/` folder and link them here).*

---

## 5. Architecture

Cortexium operates as a synchronized, multi-stage processing pipeline running a frame-by-frame loop:

```mermaid
flowchart TD
    A[Video Source: Dashcam MP4 / Webcam] --> B[VideoInput Module]
    T[Telemetry Source: telemetry.csv] --> C[GoogleRouteEngine & NavDirector]
    
    B --> D[VehicleDetector: YOLOv8 nano]
    B --> E[LaneDetector: Canny & Hough Lines]
    
    D --> F[DistanceEstimator: Pinhole Geometry]
    E --> G[BehaviorAnalyzer: Lateral Deviation & Stability]
    
    F --> H[RuleEngine: Safety Scoring 0-100]
    G --> H
    
    C --> I[ARProjector: Glassmorphic UI & 3D Turn Ribbon]
    H --> I
    
    H --> J[AudioAlertManager: Daemon TTS Queue]
    H --> K[SessionLogger: Telemetry & Safety Events]
    
    I --> L[Display: CORTEXIUM OS OpenCV Window]
    
    K --> M[SessionSummary & TrendAnalyzer]
    M --> N[ReportGenerator: PDF Report via FPDF2 & Matplotlib]
```

### Component Breakdown
1. **Perception**: `VehicleDetector` (YOLOv8) & `LaneDetector` (OpenCV).
2. **Kinematics & Spatial Reasoning**: `DistanceEstimator` computes relative metric distances; `BehaviorAnalyzer` computes moving standard deviation of lane offsets.
3. **Decision & Safety Logic**: `RuleEngine` computes penalties and triggers discrete warning states.
4. **Navigation & Mapping**: `GoogleRouteEngine` queries Google Maps Directions API, handles polyline decoding, and computes Haversine distances to maneuvers; `NavDirector` handles anti-desync lookahead pruning.
5. **Presentation**: `ARProjector` and `FeedbackDisplay` render graphics; `AudioAlertManager` handles thread-safe TTS voice synthesis.
6. **Persistence & Evaluation**: `SessionLogger` records time-series metrics for `TrendAnalyzer` and `ReportGenerator`.

---

## 6. Tech Stack

| Domain | Technology / Library | Purpose in Cortexium |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Core application runtime and pipeline coordination |
| **Object Detection** | Ultralytics YOLOv8 (`yolov8n.pt`) | Real-time vehicle detection with ego-hood suppression |
| **Computer Vision** | OpenCV (`cv2`) | Video ingestion, image transformations, Canny filtering, HUD drawing |
| **Numerical Processing** | NumPy & Pandas | Matrix operations, telemetry dataframe interpolation, heading calculations |
| **Routing & Navigation** | Google Maps Directions API & `polyline` | Dynamic multi-waypoint navigation, bearing calculations, and rerouting |
| **Optical Character Rec.** | EasyOCR | Offline telemetry scraping from dashcam video overlays |
| **Speech Synthesis** | `pyttsx3` | Non-blocking, offline text-to-speech driver coaching alerts |
| **Reporting & Analytics** | `fpdf2` & Matplotlib | Automatic generation of post-session PDF driving safety audits |
| **Configuration** | `python-dotenv` | Secure environment variable handling for external API keys |

---

## 7. Project Structure

```
cortexium/
├── core/
│   ├── GoogleRouteEngine.py    # Google Directions API routing, polyline parsing, rerouting
│   ├── ar_projector.py         # Glassmorphic tactical HUD, speed rails, 3D turn ribbons
│   ├── audio_alerts.py         # Threaded audio alert manager with cooldowns (pyttsx3)
│   ├── behavior_analyzer.py    # Lane stability analysis and deviation metrics
│   ├── distance_estimator.py   # Pinhole camera focal-length distance estimation
│   ├── driver_context.py       # Context verification for in-cabin / dashcam feeds
│   ├── feedback_display.py     # Keyboard guides, status indicators, and screen HUDs
│   ├── lane_detector.py        # Canny edge, ROI masking, and Hough line detection
│   ├── nav_director.py         # Navigation state machine, maneuver pruning, milestones
│   ├── report_generator.py     # Automated PDF safety audit generation
│   ├── rule_engine.py          # Safety rule evaluation and 0-100 score computation
│   ├── session_logger.py       # Time-series logger for events, scores, and telemetry
│   ├── session_summary.py      # Terminal session summary output
│   ├── trend_analyzer.py       # Multi-session trend comparison and coaching advice
│   ├── vehicle_detector.py     # YOLOv8 inference wrapper with bounding box filters
│   ├── video_input.py          # OpenCV VideoCapture wrapper for files and webcams
│   └── voice_engine.py         # Legacy voice interface stub
├── data/
│   ├── sample_videos/          # Directory containing sample dashcam footage
│   │   └── Dashcam_Video.mp4   # Reference driving video clip
│   ├── route_mock.json         # Mock routing data for offline execution
│   ├── telemetry.csv           # Interpolated GPS telemetry (lat, lon, speed, heading)
│   ├── telemetry_raw.csv       # Raw un-interpolated OCR telemetry
│   ├── telemetry_nav2.csv      # Telemetry dataset variant 2
│   └── telemetry_nav3.csv      # Telemetry dataset variant 3
├── models/
│   └── yolo_loader.py          # Ultralytics model loader
├── tools/
│   ├── extract_telemetry.py    # EasyOCR pipeline to extract telemetry from dashcam text
│   └── debug_crop.py           # Diagnostic script for sampling and inspecting OCR crops
├── utils/
│   ├── drawing.py              # Visual geometry drawing routines
│   ├── geometry.py             # Geometric conversion utilities
│   └── smoothing.py            # Exponential smoothing filters for bounding boxes
├── .env.example                # Safe template for environment variables
├── .gitignore                  # Git exclusions for secrets, caches, and large media
├── config.py                   # Central constants, camera parameters, and paths
├── main.py                     # Primary runtime entry point
├── requirements.txt            # Python dependencies
└── yolov8n.pt                  # Pretrained YOLOv8 nano model weights
```

---

## 8. Dataset / Data Sources

### Dashcam Video & GPS Telemetry
- **Video Source**: Dashcam video footage (e.g. `data/sample_videos/Dashcam_Video.mp4`) capturing road perspective, oncoming/lead vehicles, lane markings, and on-screen telemetry stamps.
- **GPS Telemetry CSVs (`data/telemetry*.csv`)**: Contains frame-indexed timestamps, geographic coordinates (latitude, longitude), vehicle heading in degrees ($0^\circ-360^\circ$), and speed in km/h.
- **Offline Extraction Pipeline**: If working with new dashcam videos featuring embedded telemetry, `tools/extract_telemetry.py` automatically reads text boxes via `EasyOCR`, parses numerical coordinates, applies linear interpolation across missed frames, and filters geographic coordinate anomalies.

---

## 9. Installation and Setup

### Prerequisites
- Python 3.10, 3.11, or 3.12
- Git installed on your system
- (Optional) A Google Maps Directions API key for live route navigation

### Step 1: Clone the Repository
```bash
git clone https://github.com/Dhruv6305/Cortexium.git
cd Cortexium
```

### Step 2: Create and Activate a Virtual Environment
```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Copy the `.env.example` file to `.env`:
```bash
# Windows
copy .env.example .env

# Linux / macOS
cp .env.example .env
```
Edit `.env` and provide your Google Maps API key:
```ini
GOOGLE_MAPS_API_KEY=your_actual_google_maps_api_key_here
```
> **Note**: If `GOOGLE_MAPS_API_KEY` is not provided or left blank, Cortexium automatically falls back to an internal mock route polyline, allowing full execution without external API billing.

---

## 10. How to Run

### Run on Sample Dashcam Video (Recommended)
```bash
python main.py --source data/sample_videos/Dashcam_Video.mp4 --telemetry data/telemetry.csv
```

### Run on Live Webcam Feed
```bash
python main.py --source 0
```

### Additional Runtime Arguments
| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--source` | `str` | `0` | Camera device index or path to video file |
| `--telemetry` | `str` | `data/telemetry.csv` | Path to pre-extracted GPS telemetry CSV |
| `--offset` | `float` | `16.0` | Synchronization offset in seconds between video and telemetry |
| `--ar` / `--no_ar` | `flag` | Enabled | Enable or disable AR display mode |
| `--dest` | `str` | `None` | Destination route (`downtown`, `airport`, `mall`) |

### In-App Interactive Keybindings
While the `CORTEXIUM OS` window is active:
- `P` — Toggle AR navigation ribbon on/off.
- `A` — Toggle HUD tactical alert overlay.
- `M` — Mute / unmute spoken audio alerts.
- `S` — Display session driving summary, generate the PDF report, and safely exit.
- `Q` or `Esc` — Quit application.

---

## 11. Methodology / Workflow

1. **Ingestion & Sync**: `VideoInput` captures frames sequentially. Concurrently, the video timestamp is mapped to the closest GPS telemetry record using `--offset` compensation.
2. **Spatial Perception**:
   - Vehicles in classes `[2 (car), 3 (motorcycle), 5 (bus), 7 (truck)]` are localized with confidence $> 0.4$.
   - Detections near the bottom 15% of the frame with large areas are filtered to discard ego-vehicle hood interference.
   - Pinhole geometry computes relative distance based on bounding box pixel height.
3. **Lane Boundary Extraction**:
   - Frames are converted to grayscale and Gaussian blurred.
   - Canny edge detection ($50, 150$) isolates high-gradient edges.
   - A trapezoidal Region-of-Interest (ROI) mask isolates the lower roadway forward view.
   - Probabilistic Hough Transform detects line segments to estimate lateral offset from lane center.
4. **Behavior Analysis & Scoring**:
   - Rolling standard deviation of lane offset gauges steering stability.
   - The Rule Engine penalizes tailgating ($<15m$: $-20$ pts), severe lane deviation ($>0.3$: $-10$ pts), unstable steering ($-10$ pts), or critical collision risk ($<10m$: $-30$ pts).
5. **AR Glassmorphic Rendering & Voice Alerts**:
   - Turn ribbons, tactical cards, and telemetry rails are blended over the frame using alpha compositing.
   - Spoken warnings are dispatched to the thread-safe `AudioAlertManager`.
6. **Reporting**:
   - On exit (`S` key), historical performance is updated in `data/session_history.json`, and an audit PDF is compiled.

---

## 12. Model and Evaluation

### Object Detection Model
- **Architecture**: Ultralytics YOLOv8 nano (`yolov8n.pt`).
- **Rationale**: Edge-optimized parameter count (~3.2M parameters) delivering high inference speed ($>30$ FPS on modern GPUs, real-time capable on multi-core CPUs) with sufficient precision for automotive vehicle classes.
- **Classes Tracked**: COCO index `2` (car), `3` (motorcycle), `5` (bus), `7` (truck).

### Geometric Distance Estimation
Distance is estimated using the classical pinhole camera projection formula:
$$D = \frac{f \times H_{known}}{h_{bbox}}$$
Where:
- $H_{known} = 1.5\text{ meters}$ (average passenger vehicle height).
- $f = 700\text{ pixels}$ (calibrated focal length estimate for dashcam perspective).
- $h_{bbox}$ = Bounding box pixel height $(y_2 - y_1)$.

### Lane Deviation
$$\Delta_{\text{lane}} = \left( x_{\text{center, lane}} - \frac{W_{\text{frame}}}{2} \right) \times 0.01\text{ m/px}$$

---

## 13. Results & Generated Outputs
- **Live Visual HUD**: Provides immediate visual clarity on lead vehicle distances, lane alignment, turn directions, and driver score.
- **Session Reports**: Every session automatically compiles a multi-page PDF (`session_report_<timestamp>.pdf`) containing:
  - Safety score timeline graph.
  - Frequency counts for tailgating, lane drift, and collision hazards.
  - Key event highlight timestamps where score dips occurred.
  - Comparative trend analysis against previous runs.

---

## 14. Limitations
- **Monocular Depth Assumption**: Distance estimation relies on a fixed assumed vehicle height ($1.5\text{m}$) and flat-ground plane assumption. Extreme road grades or atypical vehicles (e.g., lifted trucks) may introduce metric variance.
- **Hough Line Sensitivity**: Traditional edge-based lane detection requires visible lane markings and can degrade under heavy precipitation, glare, or night conditions.
- **Dashcam Field of View**: Does not monitor blind spots or rear traffic without multi-camera setup.

---

## 15. Future Improvements
- [ ] **Monocular Deep Depth Estimation**: Integration of depth foundation models (e.g., Depth Anything / MiDaS) for dense 3D obstacle modeling.
- [ ] **Deep Learning Lane Segmentation**: Upgrade from Hough transforms to deep lane segmentation (e.g., Ultra-Fast-Lane-Detection or SegFormer).
- [ ] **Multi-Object Tracking (MOT)**: Integration of ByteTrack / BoT-SORT for persistent vehicle ID tracking across frame occlusions.
- [ ] **OBD-II CAN Bus Telemetry**: Direct integration with vehicle onboard diagnostics for native speed, steering angle, and brake pedal telemetry.

---

## 16. Reproducibility
To reproduce the full pipeline end-to-end:
1. Clone the repository.
2. Install dependencies via `pip install -r requirements.txt`.
3. Run `python main.py --source data/sample_videos/Dashcam_Video.mp4 --telemetry data/telemetry.csv`.
4. Press `S` after 30–60 seconds of playback to inspect the generated PDF report in the root directory.

---

## 17. Contributing
Contributions are welcome. Please open an issue first to discuss intended changes or submit a pull request with clear documentation.

---

## 18. License
This repository currently does not specify an explicit open-source license. All rights are reserved by the repository owner. Contact the author if you wish to use or license this code.

---

## 19. Author
- **Dhruv Chudasama** ([@Dhruv6305](https://github.com/Dhruv6305))

---

## 20. Acknowledgements & References
- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) — Real-time Object Detection.
- [OpenCV](https://opencv.org/) — Computer Vision & Image Processing.
- [Google Maps Directions API](https://developers.google.com/maps/documentation/directions) — Global Routing & Navigation.
- [EasyOCR (JaidedAI)](https://github.com/JaidedAI/EasyOCR) — Ready-to-use OCR with 80+ supported languages.
- [FPDF2](https://github.com/py-pdf/fpdf2) — Minimalist PDF creation library for Python.
