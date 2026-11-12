import cv2
class CameraService:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.camera = None
    def start(self):
        if self.camera is not None and self.camera.isOpened():
            return True
        self.camera = cv2.VideoCapture(self.camera_index)

        if not self.camera.isOpened():
            self.camera = None
            return False
        return True
    def read_frame(self):
        if self.camera is None or not self.camera.isOpened():
            return None
        success, frame = self.camera.read()
        if not success:
            return None
        return frame
    def stop(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None
    def get_status(self):
        return (
            self.camera is not None
            and self.camera.isOpened()
        )
if __name__ == "__main__":
    camera = CameraService()
    if camera.start():
        print("Camera connected successfully!")
        frame = camera.read_frame()
        if frame is not None:
            print("Camera is capturing frames!")
        camera.stop()
        print("Camera stopped.")
    else:
        print("Could not connect to camera.")