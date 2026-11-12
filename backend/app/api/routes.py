import cv2
import time
from fastapi import APIRouter, HTTPException, UploadFile, File
import numpy as np
from fastapi.responses import StreamingResponse
from app.models.schemas import ModeRequest, SystemStatus
from app.services.camera import CameraService
from app.services.object_detection import ObjectDetectionService
from app.services.road_detection import RoadDetectionService
router = APIRouter(prefix="/api", tags=["MathDrive API"])
current_mode = "monitor"
camera_service = CameraService()
object_detection_service = ObjectDetectionService()
road_detection_service = RoadDetectionService()
latest_object_information = {
    "total_objects": 0,
    "objects": []
}
latest_road_information = {
    "left_lane_detected": False,
    "right_lane_detected": False,
    "left_lane_candidates": 0,
    "right_lane_candidates": 0,
    "lane_center": None,
    "lane_offset_pixels": None,
    "lane_position": "Unknown"
}
modules = {
    "road_detection": {
        "name": "Road Detection",
        "status": "prototype"
    },
    "driver_monitoring": {
        "name": "Driver Monitoring",
        "status": "planned"
    },
    "vehicle_health": {
        "name": "Vehicle Health",
        "status": "planned"
    },
    "voice_assistant": {
        "name": "Voice Assistant",
        "status": "planned"
    },
    "navigation": {
        "name": "Navigation",
        "status": "planned"
    },
    "blind_spot": {
        "name": "Blind Spot Monitoring",
        "status": "planned"
    }
}
@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "MathDrive AI Backend is running"
    }
@router.get("/status", response_model=SystemStatus)
def get_system_status():
    return SystemStatus(
        mode=current_mode,
        camera_connected=camera_service.get_status()
    )
@router.post("/mode")
def change_mode(request: ModeRequest):
    global current_mode
    if request.mode not in ["monitor", "simulation"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid mode. Choose monitor or simulation."
        )
    current_mode = request.mode
    return {
        "success": True,
        "current_mode": current_mode
    }
@router.get("/modules")
def get_modules():
    return {
        "total_modules": len(modules),
        "modules": modules
    }
@router.get("/modules/{module_id}")
def get_module(module_id: str):
    if module_id not in modules:
        raise HTTPException(
            status_code=404,
            detail="Module not found"
        )
    return modules[module_id]
@router.post("/camera/start")
def start_camera():
    success = camera_service.start()
    if not success:
        raise HTTPException(
            status_code=500,
            detail="Could not connect to camera"
        )
    return {
        "success": True,
        "message": "Camera connected successfully",
        "camera_connected": True
    }
@router.post("/camera/stop")
def stop_camera():
    global latest_object_information
    global latest_road_information
    camera_service.stop()
    latest_object_information = {
        "total_objects": 0,
        "objects": []
    }
    latest_road_information = {
        "left_lane_detected": False,
        "right_lane_detected": False,
        "left_lane_candidates": 0,
        "right_lane_candidates": 0,
        "lane_center": None,
        "lane_offset_pixels": None,
        "lane_position": "Unknown"
    }
    return {
        "success": True,
        "message": "Camera stopped",
        "camera_connected": False
    }
@router.get("/camera/status")
def camera_status():
    return {
        "camera_connected": camera_service.get_status()
    }
@router.get("/camera/objects")
def get_detected_objects():
    return latest_object_information
@router.get("/camera/road-position")
def get_road_position():
    return latest_road_information
def generate_camera_frames():
    global latest_object_information
    global latest_road_information
    while camera_service.get_status():
        frame = camera_service.read_frame()
        if frame is None:
            time.sleep(0.03)
            continue
        try:
            road_frame, road_information = (
                road_detection_service.process_frame(frame)
            )
            latest_road_information = road_information
            result_frame, object_information = (
                object_detection_service.detect_objects(road_frame)
            )
            latest_object_information = object_information
            success, buffer = cv2.imencode(
                ".jpg",
                result_frame
            )
            if not success:
                continue
            frame_bytes = buffer.tobytes()
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + frame_bytes
                + b"\r\n"
            )
        except Exception as error:
            print(f"Frame processing error: {error}")
            time.sleep(0.05)
            continue
@router.get("/camera/stream")
def camera_stream():
    if not camera_service.get_status():
        raise HTTPException(
            status_code=409,
            detail="Camera is not running. Start the camera first."
        )
    return StreamingResponse(
        generate_camera_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )
@router.post("/camera/process-frame")
async def process_camera_frame(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file must be an image."
        )
    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )
    image_array = np.frombuffer(image_bytes, dtype=np.uint8)
    frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(
            status_code=400,
            detail="Could not decode uploaded image."
        )
    try:
        road_frame, road_information = (
        road_detection_service.process_frame(frame)
        )
        result_frame, object_information = (
            object_detection_service.detect_objects(road_frame)
        )
        success, buffer = cv2.imencode(
            ".jpg",
            result_frame,
            [cv2.IMWRITE_JPEG_QUALITY, 75]
        )
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Could not encode processed image."
            )
        import base64
        processed_image = base64.b64encode(
            buffer.tobytes()
        ).decode("utf-8")
        return {
            "success": True,
            "objects": object_information,
            "road": road_information,
            "processed_image": processed_image
        }
    except HTTPException:
        raise
    except Exception as error:
        print(f"Frame processing error: {error}")
        raise HTTPException(
            status_code=500,
            detail="Image processing failed."
        )