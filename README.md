# 🚗 MathDrive AI
### Intelligent Vision for Smarter Driving

<p align="center">
  <img src="Autonomous%20Vehicle/this%20is%20app.jpg" alt="MathDrive AI Application Dashboard" width="900"/>
</p>

<p align="center">
  <strong>An AI-powered driving assistance prototype combining computer vision, real-time object detection, and road analysis.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black" alt="React"/>
  <img src="https://img.shields.io/badge/TypeScript-Enabled-3178C6?logo=typescript&logoColor=white" alt="TypeScript"/>
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?logo=opencv&logoColor=white" alt="OpenCV"/>
  <img src="https://img.shields.io/badge/YOLOv8-ONNX-orange" alt="YOLOv8"/>
</p>

---

## ✨ Overview

**MathDrive AI** is an intelligent driving assistance prototype designed to explore how Artificial Intelligence and Computer Vision can improve the way vehicles understand their surroundings.

The project processes camera frames in real time and applies computer vision techniques to identify objects and analyze road information.

It combines a modern web interface with a Python-based AI backend to demonstrate an interactive vehicle perception experience.

The main goal is to bring together AI, software engineering, and autonomous driving concepts in one practical project.

## 📸 Project Gallery

### Application Interface
<p align="center">
  <img src="Autonomous%20Vehicle/this%20is%20app.jpg" alt="MathDrive AI application interface" width="850"/>
</p>

### Autonomous Vehicle Concept
<p align="center">
  <img src="Autonomous%20Vehicle/this%20imge%20car.jpg" alt="Autonomous vehicle concept" width="850"/>
</p>

### Design Inspiration
<p align="center">
  <img src="Autonomous%20Vehicle/this%20is%20a%20disine.jpg" alt="MathDrive AI design concept" width="850"/>
</p>

### Early Prototype
<p align="center">
  <img src="Autonomous%20Vehicle/this%20is%20a%20first.jpg" alt="Early project prototype" width="850"/>
</p>

---

## 🧠 Core Features

### 1. Real-Time Camera Processing
- Captures camera frames through the frontend.
- Sends frames to the Python backend.
- Processes incoming frames using computer vision.
- Returns processed visual information to the application.

### 2. AI-Based Object Detection
- Integrates YOLOv8n in ONNX format.
- Uses ONNX Runtime for model inference.
- Detects supported road objects, including:
  - People
  - Cars
  - Bicycles
  - Motorcycles
  - Buses
  - Trucks
  - Traffic lights
  - Stop signs

### 3. Road Detection
- Uses OpenCV-based image processing.
- Analyzes road-related visual information.
- Provides road-position information through the backend.

### 4. Interactive Dashboard
- React-based user interface.
- Camera controls and processing status.
- Object information and road analysis.
- Real-time telemetry communication through WebSockets.

## ⚙️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API and WebSocket communication |
| React 19 | Frontend application |
| TypeScript | Frontend development |
| Vite | Frontend development server and build tooling |
| OpenCV | Image processing and computer vision |
| NumPy | Numerical operations |
| YOLOv8n ONNX | Object detection |
| ONNX Runtime | Model inference |

## 🏗️ System Architecture

```text
           CAMERA INPUT
                |
                v
       REACT FRONTEND
       (React + TypeScript)
                |
                | HTTP POST
                v
        FASTAPI BACKEND
                |
         +------+------+
         |             |
         v             v
   ROAD DETECTION  OBJECT DETECTION
      OpenCV        YOLOv8n ONNX
         |             |
         +------+------+
                |
                v
       PROCESSED RESULTS
                |
                v
       FRONTEND DASHBOARD
                |
                v
       VISUAL INFORMATION
```

## 🔄 How It Works

1. The frontend accesses the camera and captures image frames.
2. Frames are sent to the backend through the camera processing endpoint.
3. The backend processes the image using road detection and object detection services.
4. The system generates processed visual output and detection information.
5. Results are returned to the frontend for visualization.
6. WebSocket communication supports telemetry updates.

## 🚀 Getting Started

### Prerequisites

- Python 3
- Node.js and npm
- Git
- A webcam for camera-based testing

### 1. Clone the Repository

```bash
git clone https://github.com/saraalnairat22-dev/MathDrive-AI.git
cd MathDrive-AI
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open the local URL provided by Vite in your browser.

### 3. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a Python virtual environment:

**Windows:**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the backend dependencies according to the project's dependency file, then start the FastAPI application using the project's configured entry point.

> Note: The ONNX model and its required configuration must be available for object detection to work.

## 🔌 API Overview

The backend exposes endpoints for application health, camera processing, object information, road-position information, and telemetry.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/status` | Application status |
| GET | `/api/modules` | Module information |
| POST | `/api/mode` | Change application mode |
| POST | `/api/camera/start` | Start camera processing |
| POST | `/api/camera/stop` | Stop camera processing |
| GET | `/api/camera/status` | Camera status |
| GET | `/api/camera/objects` | Detected object information |
| GET | `/api/camera/road-position` | Road-position information |
| GET | `/api/camera/stream` | Camera stream |
| POST | `/api/camera/process-frame` | Process a camera frame |
| WebSocket | `/ws/telemetry` | Telemetry communication |

## 🧩 Development Status

MathDrive AI is an evolving prototype. Its modules have different implementation stages.

| Module | Status |
|---|---|
| Object Detection | Implemented |
| Road Detection | Prototype |
| Driver Monitoring | Planned |
| Vehicle Health Monitoring | Planned |
| Voice Assistant | Planned |
| Navigation | Planned |
| Blind Spot Detection | Planned |

## 🔭 Future Improvements

- Improve road detection accuracy.
- Expand object detection capabilities.
- Develop driver monitoring functionality.
- Explore vehicle health monitoring.
- Add intelligent navigation capabilities.
- Investigate integration with robotics and vehicle hardware.
- Improve real-time performance and system reliability.

## ⚠️ Safety Disclaimer

MathDrive AI is an educational and experimental software prototype.

It is **not a certified Advanced Driver Assistance System (ADAS)** and is not approved for controlling real vehicles.

It does not replace a driver's attention, professional automotive safety systems, or applicable road safety regulations.

All testing should be performed in controlled and safe environments.

---

## 👩‍💻 Author

**Sara Alnairat**

AI & Robotics Developer | Computer Vision | Machine Learning

- GitHub: [@saraalnairat22-dev](https://github.com/saraalnairat22-dev)
- LinkedIn: [Sara Alnairat](https://www.linkedin.com/in/sara-alnairat-4336aa297/)

---

<p align="center">
  <strong>Exploring the Future of Intelligent Mobility Through AI.</strong>
</p>
