import cv2
import time
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not camera.isOpened():
    print("Camera could not open")
    exit()
print("Camera opened successfully")
for i in range(30):
    success, frame = camera.read()
    if not success:
        print("Failed to read frame:", i)
        break
    print(f"Frame {i + 1}: {frame.shape}")
    cv2.imshow("Camera Test", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
camera.release()
cv2.destroyAllWindows()
print("Camera test finished")