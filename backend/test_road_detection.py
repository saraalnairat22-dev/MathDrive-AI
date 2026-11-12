import cv2
from pathlib import Path
from app.services.road_detection import RoadDetectionService
backend_folder = Path(__file__).resolve().parent
image_path = backend_folder / "test_images" / "road.jpg"
image = cv2.imread(str(image_path))
if image is None:
    print("Error: Could not load road image.")
    print("Expected path:", image_path)
    raise SystemExit(1)
print("Image dimensions:", image.shape)
detector = RoadDetectionService()
result, information = detector.process_frame(image)
print("\nDetection Results:")
print(information)
cv2.imshow("Original Image", image)
cv2.imshow("Road Detection Result", result)
cv2.waitKey(0)
cv2.destroyAllWindows()
