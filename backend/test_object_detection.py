import cv2
from pathlib import Path
from app.services.object_detection import ObjectDetectionService
backend_folder = Path(__file__).resolve().parent
image_path = backend_folder / "test_images" / "road.jpg"
image = cv2.imread(str(image_path))
if image is None:
    print("Error: Could not load test image.")
    raise SystemExit(1)
detector = ObjectDetectionService()
result, information = detector.detect_objects(image)
print("\nObject Detection Results")
print("========================")
print("Total objects:", information["total_objects"])
for index, obj in enumerate(information["objects"], start=1):
    print(f"\nObject {index}")
    print("Name:", obj["object"])
    print("Confidence:", obj["confidence"])
    print("Position:", obj["position"])
    print("Bounding Box:", obj["bounding_box"])
    print("Center:", obj["center"])
cv2.imshow("Original Road Image", image)
cv2.imshow("YOLO Object Detection", result)
cv2.waitKey(0)
cv2.destroyAllWindows()