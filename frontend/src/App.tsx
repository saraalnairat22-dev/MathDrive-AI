
import { useEffect, useRef, useState } from "react";
import "./App.css";
const API = `${(import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "")}/api`;

type SystemStatus = {
  system_name: string;
  status: string;
  mode: string;
  camera_connected: boolean;
  gps_connected: boolean;
  obd_connected: boolean;
};

type DetectedObject = {
  object: string;
  confidence: number;
  position: string;
  bounding_box: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
  center: {
    x: number;
    y: number;
  };
};

type ObjectInformation = {
  total_objects: number;
  objects: DetectedObject[];
};

type RoadInformation = {
  left_lane_detected: boolean;
  right_lane_detected: boolean;
  left_lane_candidates: number;
  right_lane_candidates: number;
  lane_center: number | null;
  lane_offset_pixels: number | null;
  lane_position: string;
};

type FrameResponse = {
  success: boolean;
  objects: ObjectInformation;
  road: RoadInformation;
  processed_image: string;
};

type AlertItem = {
  id: number;
  object: string;
  title: string;
  icon: string;
  category: string;
  confidence: number;
  position: string;
  time: string;
};

type AlertConfig = {
  title: string;
  icon: string;
  category: string;
};

const alertTypes: Record<string, AlertConfig> = {
  person: {
    title: "Person Detected",
    icon: "👤",
    category: "person",
  },
  bicycle: {
    title: "Bicycle Detected",
    icon: "🚲",
    category: "vehicle",
  },
  car: {
    title: "Car Detected",
    icon: "🚗",
    category: "vehicle",
  },
  motorcycle: {
    title: "Motorcycle Detected",
    icon: "🏍️",
    category: "vehicle",
  },
  bus: {
    title: "Bus Detected",
    icon: "🚌",
    category: "vehicle",
  },
  truck: {
    title: "Truck Detected",
    icon: "🚚",
    category: "vehicle",
  },
  "traffic light": {
    title: "Traffic Light Detected",
    icon: "🚦",
    category: "traffic",
  },
  "stop sign": {
    title: "Stop Sign Detected",
    icon: "🛑",
    category: "traffic",
  },
};

const modules = [
  {
    name: "Road Detection",
    icon: "🛣️",
    description: "Road and lane monitoring",
  },
  {
    name: "Driver Monitoring",
    icon: "👤",
    description: "Driver attention monitoring",
  },
  {
    name: "Vehicle Health",
    icon: "🔧",
    description: "Vehicle condition monitoring",
  },
  {
    name: "Voice Assistant",
    icon: "🎙️",
    description: "Voice interaction system",
  },
  {
    name: "Navigation",
    icon: "🧭",
    description: "GPS navigation support",
  },
  {
    name: "Blind Spot",
    icon: "🚘",
    description: "Blind spot monitoring",
  },
];

function App() {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [cameraActive, setCameraActive] = useState(false);
  const [processedImage, setProcessedImage] = useState("");

  const [objectInformation, setObjectInformation] =
    useState<ObjectInformation>({
      total_objects: 0,
      objects: [],
    });

  const [roadInformation, setRoadInformation] =
    useState<RoadInformation | null>(null);

  const [alertHistory, setAlertHistory] = useState<AlertItem[]>([]);

  const previousObjects = useRef<Set<string>>(new Set());

  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const processingRef = useRef(false);
  async function fetchStatus() {
    try {
      const response = await fetch(`${API}/status`);

      if (!response.ok) {
        throw new Error("Backend connection failed");
      }

      const data: SystemStatus = await response.json();

      setStatus(data);
      setError("");
    } catch {
      setError("Backend is not available");
      setStatus(null);
    }
  }
  async function processFrame() {
    if (
      !cameraActive ||
      !videoRef.current ||
      !canvasRef.current ||
      processingRef.current
    ) {
      return;
    }

    const video = videoRef.current;
    const canvas = canvasRef.current;

    if (
      video.readyState < HTMLMediaElement.HAVE_CURRENT_DATA ||
      video.videoWidth === 0 ||
      video.videoHeight === 0
    ) {
      return;
    }

    processingRef.current = true;

    try {
      const width = 640;
      const height = Math.round(
        (video.videoHeight / video.videoWidth) * width
      );

      canvas.width = width;
      canvas.height = height;

      const context = canvas.getContext("2d");

      if (!context) {
        throw new Error("Could not access canvas");
      }

      context.drawImage(video, 0, 0, width, height);

      const blob = await new Promise<Blob | null>((resolve) => {
        canvas.toBlob(resolve, "image/jpeg", 0.75);
      });

      if (!blob) {
        throw new Error("Could not capture camera frame");
      }

      const formData = new FormData();

      formData.append("file", blob, "camera-frame.jpg");

      const response = await fetch(`${API}/camera/process-frame`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Image processing request failed");
      }

      const data: FrameResponse = await response.json();

      if (!data.success) {
        throw new Error("Image processing was unsuccessful");
      }
      setObjectInformation(data.objects);
      setRoadInformation(data.road);

      setProcessedImage(
        `data:image/jpeg;base64,${data.processed_image}`
      );

      setError("");
    } catch (err) {
      console.error("Frame processing error:", err);

      setError(
        "Could not process camera frame. Check the backend connection."
      );
    } finally {
      processingRef.current = false;
    }
  }

  async function startCamera() {
    if (loading || cameraActive) return;

    setLoading(true);
    setError("");

    try {
      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error(
          "Camera access requires HTTPS or localhost."
        );
      }

      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 640 },
          height: { ideal: 480 },
          facingMode: "environment",
        },
        audio: false,
      });

      streamRef.current = stream;

      const video = videoRef.current;

      if (!video) {
        throw new Error("Camera preview element is unavailable");
      }

      video.srcObject = stream;

      await video.play();

      previousObjects.current.clear();

      setObjectInformation({
        total_objects: 0,
        objects: [],
      });

      setRoadInformation(null);
      setProcessedImage("");
      setAlertHistory([]);

      setCameraActive(true);
    } catch (err) {
      console.error("Camera start error:", err);

      setError(
        err instanceof Error
          ? err.message
          : "Unable to start camera. Please allow camera permission."
      );

      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
        streamRef.current = null;
      }

      setCameraActive(false);
    } finally {
      setLoading(false);
    }
  }
  function stopCamera() {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }

    if (videoRef.current) {
      videoRef.current.pause();
      videoRef.current.srcObject = null;
    }

    processingRef.current = false;

    setCameraActive(false);
    setProcessedImage("");

    setObjectInformation({
      total_objects: 0,
      objects: [],
    });

    setRoadInformation(null);
    setAlertHistory([]);

    previousObjects.current.clear();
    setError("");
  }
  useEffect(() => {
    const currentObjects = objectInformation.objects;

    const currentKeys = new Set(
      currentObjects
        .filter((obj) => alertTypes[obj.object.toLowerCase()])
        .map((obj) => obj.object.toLowerCase())
    );

    const newAlerts: AlertItem[] = [];

    currentObjects.forEach((obj) => {
      const objectName = obj.object.toLowerCase();
      const config = alertTypes[objectName];

      if (!config) return;

      if (!previousObjects.current.has(objectName)) {
        newAlerts.push({
          id: Date.now() + newAlerts.length,
          object: obj.object,
          title: config.title,
          icon: config.icon,
          category: config.category,
          confidence: obj.confidence,
          position: obj.position,
          time: new Date().toLocaleTimeString("en-US", {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
          }),
        });
      }
    });

    if (newAlerts.length > 0) {
      setAlertHistory((previous) =>
        [...newAlerts.reverse(), ...previous].slice(0, 6)
      );
    }

    previousObjects.current = currentKeys;
  }, [objectInformation]);
  useEffect(() => {
    fetchStatus();
    const statusInterval = window.setInterval(fetchStatus, 5000);
    return () => {
      window.clearInterval(statusInterval);
    };
  }, []);
  useEffect(() => {
    if (!cameraActive) return;
    const frameInterval = window.setInterval(() => {
      processFrame();
    }, 1200);
    processFrame();

    return () => {
      window.clearInterval(frameInterval);
    };
  }, [cameraActive]);
  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  const currentAlerts = objectInformation.objects.filter(
    (obj) => alertTypes[obj.object.toLowerCase()]
  );

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">M</div>

          <div>
            <h2>
              MathDrive <span>AI</span>
            </h2>

            <small>INTELLIGENT VEHICLE SYSTEM</small>
          </div>
        </div>

        <nav className="navigation">
          <p className="nav-label">MAIN MENU</p>

          <a className="nav-item active" href="#dashboard">
            ◈ Dashboard
          </a>

          <a className="nav-item" href="#camera">
            ▣ Live Camera
          </a>

          <a className="nav-item" href="#alerts">
            🔔 Smart Alerts
          </a>

          <a className="nav-item" href="#modules">
            ◉ AI Modules
          </a>

          <a className="nav-item" href="#system">
            ⚙ System Status
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="vehicle-card">
            <span>CONNECTED VEHICLE</span>
            <h3>Range Rover</h3>
            <p>2008 Model</p>

            <div className="vehicle-indicator">
              <span className="dot green"></span>
              Monitoring Platform
            </div>
          </div>

          <small className="version">
            MathDrive AI · Version 1.0
          </small>
        </div>
      </aside>

      <main className="main-content" id="dashboard">
        <header className="topbar">
          <div>
            <p className="eyebrow">
              VEHICLE INTELLIGENCE PLATFORM
            </p>

            <h1>Dashboard</h1>

            <p className="subtitle">
              Welcome to your intelligent driving assistant.
            </p>
          </div>

          <div className="top-status">
            <span className={`dot ${status ? "green" : "red"}`}></span>
            {status ? "Backend Connected" : "Backend Offline"}
          </div>
        </header>

        {error && <div className="error-message">{error}</div>}

        <section className="stats-grid">
          <div className="stat-card">
            <span className="stat-icon">📷</span>
            <p>Camera Status</p>
            <h2>{cameraActive ? "Connected" : "Disconnected"}</h2>
            <span className="stat-note">Browser Camera</span>
          </div>

          <div className="stat-card">
            <span className="stat-icon">📡</span>
            <p>GPS Status</p>
            <h2>
              {status?.gps_connected ? "Connected" : "Disconnected"}
            </h2>
            <span className="stat-note">GPS Integration</span>
          </div>

          <div className="stat-card">
            <span className="stat-icon">🔌</span>
            <p>OBD-II Status</p>
            <h2>
              {status?.obd_connected ? "Connected" : "Disconnected"}
            </h2>
            <span className="stat-note">Vehicle Diagnostics</span>
          </div>

          <div className="stat-card">
            <span className="stat-icon">⚙️</span>
            <p>System Mode</p>
            <h2>{status?.mode ?? "Unknown"}</h2>
            <span className="stat-note">Monitoring Mode</span>
          </div>
        </section>

        <section className="camera-section" id="camera">
          <div className="section-heading">
            <div>
              <p className="eyebrow">REAL-TIME MONITORING</p>
              <h2>Live Camera</h2>
            </div>

            <span className={`live-badge ${cameraActive ? "is-live" : ""}`}>
              <span className="dot"></span>
              {cameraActive ? "CAMERA ACTIVE" : "CAMERA OFFLINE"}
            </span>
          </div>

          <div className="camera-layout">
            <div className="camera-view">
              {/* Browser camera used as the source for AI processing */}
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                style={{ display: "none" }}
              />

              <canvas
                ref={canvasRef}
                style={{ display: "none" }}
              />

              {cameraActive && processedImage ? (
                <img
                  src={processedImage}
                  alt="AI processed camera frame"
                />
              ) : (
                <div className="camera-placeholder">
                  <span>📷</span>

                  <h3>
                    {cameraActive
                      ? "Preparing AI camera..."
                      : "Camera is not active"}
                  </h3>

                  <p>
                    {cameraActive
                      ? "Waiting for the first processed frame."
                      : "Start the camera to view the live AI monitoring."}
                  </p>
                </div>
              )}
            </div>

            <div className="camera-controls">
              <h3>Camera Controls</h3>

              <p>
                Use your browser camera for live AI monitoring.
              </p>

              <button
                className="start-button"
                onClick={startCamera}
                disabled={loading || cameraActive}
              >
                {loading ? "Connecting..." : "▶ Start Camera"}
              </button>

              <button
                className="stop-button"
                onClick={stopCamera}
                disabled={loading || !cameraActive}
              >
                ■ Stop Camera
              </button>

              <div className="control-info">
                <span>Connection</span>
                <strong>
                  {cameraActive ? "Active" : "Inactive"}
                </strong>
              </div>

              <div className="control-info">
                <span>Lane Position</span>
                <strong>
                  {roadInformation?.lane_position ?? "Unknown"}
                </strong>
              </div>

              <div className="control-info">
                <span>Left Lane</span>
                <strong>
                  {roadInformation?.left_lane_detected
                    ? "Detected"
                    : "Not Detected"}
                </strong>
              </div>

              <div className="control-info">
                <span>Right Lane</span>
                <strong>
                  {roadInformation?.right_lane_detected
                    ? "Detected"
                    : "Not Detected"}
                </strong>
              </div>
            </div>
          </div>

          <div className="detection-section">
            <div className="section-heading">
              <div>
                <p className="eyebrow">YOLO AI MODEL</p>
                <h2>Object Detection Results</h2>
              </div>

              <span className="module-count">
                {objectInformation.total_objects} Objects
              </span>
            </div>

            {objectInformation.objects.length > 0 ? (
              <div className="detection-grid">
                {objectInformation.objects.map((obj, index) => (
                  <div
                    className="detection-card"
                    key={`${obj.object}-${index}`}
                  >
                    <div className="detection-card-header">
                      <span className="detection-icon">🎯</span>

                      <span className="detection-number">
                        Object {index + 1}
                      </span>
                    </div>

                    <h3>{obj.object}</h3>

                    <div className="detection-detail">
                      <span>Confidence</span>
                      <strong>
                        {(obj.confidence * 100).toFixed(1)}%
                      </strong>
                    </div>

                    <div className="detection-detail">
                      <span>Position</span>
                      <strong>{obj.position}</strong>
                    </div>

                    <div className="detection-detail">
                      <span>Bounding Box</span>
                      <strong>
                        {obj.bounding_box.width} × {obj.bounding_box.height}
                      </strong>
                    </div>

                    <div className="detection-detail">
                      <span>Center Point</span>
                      <strong>
                        ({obj.center.x}, {obj.center.y})
                      </strong>
                    </div>

                    <div className="confidence-track">
                      <div
                        className="confidence-fill"
                        style={{
                          width: `${obj.confidence * 100}%`,
                        }}
                      ></div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="no-detections">
                <span>🔍</span>
                <h3>No Objects Detected</h3>

                <p>
                  {cameraActive
                    ? "Waiting for the AI model to detect objects..."
                    : "Start the camera to detect objects."}
                </p>
              </div>
            )}

            <p className="detection-note">
              Object positions are relative to the camera image.
              Physical distance is not measured.
            </p>
          </div>
        </section>

        {/* SMART DETECTION ALERTS */}
        <section className="alert-section" id="alerts">
          <div className="section-heading">
            <div>
              <p className="eyebrow">INTELLIGENT NOTIFICATIONS</p>
              <h2>Smart Detection Alerts</h2>
            </div>

            <span className="module-count">
              {currentAlerts.length} Active Alerts
            </span>
          </div>

          <div className="alert-status">
            <span
              className={`dot ${currentAlerts.length > 0 ? "green" : ""}`}
            ></span>

            {cameraActive
              ? currentAlerts.length > 0
                ? "Objects currently detected"
                : "Monitoring for objects"
              : "Camera is offline"}
          </div>

          {currentAlerts.length > 0 ? (
            <div className="alert-grid">
              {currentAlerts.map((obj, index) => {
                const config = alertTypes[obj.object.toLowerCase()];

                return (
                  <div
                    className={`alert-card ${config.category}`}
                    key={`${obj.object}-${index}`}
                  >
                    <div className="alert-icon">{config.icon}</div>

                    <div className="alert-content">
                      <h3>{config.title}</h3>

                      <p>
                        Confidence: {(obj.confidence * 100).toFixed(1)}%
                      </p>

                      <p>Position: {obj.position}</p>
                    </div>

                    <span className="alert-live">LIVE</span>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="alert-empty">
              <span>🔔</span>
              <h3>No Active Alerts</h3>

              <p>
                {cameraActive
                  ? "The system is waiting for a supported object to appear."
                  : "Start the camera to activate smart alerts."}
              </p>
            </div>
          )}

          <div className="alert-history">
            <div className="section-heading">
              <div>
                <h3>Recent Alert History</h3>
                <p className="subtitle">Latest detection events</p>
              </div>

              <span className="module-count">
                {alertHistory.length} Events
              </span>
            </div>

            {alertHistory.length > 0 ? (
              <div className="alert-history-list">
                {alertHistory.map((alert) => (
                  <div className="alert-history-item" key={alert.id}>
                    <span className="history-icon">{alert.icon}</span>

                    <div className="history-details">
                      <strong>{alert.title}</strong>

                      <span>
                        {alert.position} · Confidence:{" "}
                        {(alert.confidence * 100).toFixed(1)}%
                      </span>
                    </div>

                    <time>{alert.time}</time>
                  </div>
                ))}
              </div>
            ) : (
              <p className="alert-history-empty">
                No detection events recorded yet.
              </p>
            )}
          </div>

          <p className="detection-note">
            Alerts are based on visual object classification only.
            They do not measure physical distance or predict collisions.
          </p>
        </section>

        <section className="modules-section" id="modules">
          <div className="section-heading">
            <div>
              <p className="eyebrow">INTELLIGENT FEATURES</p>
              <h2>AI Modules</h2>
            </div>

            <span className="module-count">06 Modules</span>
          </div>

          <div className="modules-grid">
            {modules.map((module) => (
              <div className="module-card" key={module.name}>
                <div className="module-icon">{module.icon}</div>
                <h3>{module.name}</h3>
                <p>{module.description}</p>
                <span className="planned-badge">Planned</span>
              </div>
            ))}
          </div>
        </section>

        <footer id="system">
          <span>MathDrive AI © 2026</span>
          <span>
            Intelligent Driving Assistant · Monitoring Only
          </span>
        </footer>
      </main>
    </div>
  );
}

export default App;
