import cv2
import numpy as np
import onnxruntime as ort
from pathlib import Path
class ObjectDetectionService:
    def __init__(self):
        backend_folder = Path(__file__).resolve().parents[2]
        model_path = backend_folder / "models" / "yolov8n.onnx"
        self.session = ort.InferenceSession(
            str(model_path),
            providers=["CPUExecutionProvider"]
        )
        self.input_name = self.session.get_inputs()[0].name
        input_shape = self.session.get_inputs()[0].shape
        self.input_height = input_shape[2]
        self.input_width = input_shape[3]
        self.class_names = [
            "person", "bicycle", "car", "motorcycle", "airplane",
            "bus", "train", "truck", "boat", "traffic light",
            "fire hydrant", "stop sign", "parking meter", "bench",
            "bird", "cat", "dog", "horse", "sheep", "cow",
            "elephant", "bear", "zebra", "giraffe", "backpack",
            "umbrella", "handbag", "tie", "suitcase", "frisbee",
            "skis", "snowboard", "sports ball", "kite", "baseball bat",
            "baseball glove", "skateboard", "surfboard", "tennis racket",
            "bottle", "wine glass", "cup", "fork", "knife", "spoon",
            "bowl", "banana", "apple", "sandwich", "orange", "broccoli",
            "carrot", "hot dog", "pizza", "donut", "cake", "chair",
            "couch", "potted plant", "bed", "dining table", "toilet",
            "tv", "laptop", "mouse", "remote", "keyboard", "cell phone",
            "microwave", "oven", "toaster", "sink", "refrigerator",
            "book", "clock", "vase", "scissors", "teddy bear",
            "hair drier", "toothbrush"
        ]

        self.target_objects = {
            "person",
            "bicycle",
            "car",
            "motorcycle",
            "bus",
            "truck",
            "traffic light",
            "stop sign"
        }

        self.confidence_threshold = 0.35

        print("Object Detection Service initialized.")
        print(
            f"Model input size: "
            f"{self.input_width}x{self.input_height}"
        )
    def detect_objects(self, frame):
        height, width = frame.shape[:2]
        result_frame = frame.copy()
        scale = min(
            self.input_width / width,
            self.input_height / height
        )
        new_width = int(round(width * scale))
        new_height = int(round(height * scale))
        resized = cv2.resize(
            frame,
            (new_width, new_height)
        )
        pad_x = (self.input_width - new_width) // 2
        pad_y = (self.input_height - new_height) // 2

        padded = cv2.copyMakeBorder(
            resized,
            pad_y,
            self.input_height - new_height - pad_y,
            pad_x,
            self.input_width - new_width - pad_x,
            cv2.BORDER_CONSTANT,
            value=(114, 114, 114)
        )
        blob = cv2.dnn.blobFromImage(
            padded,
            scalefactor=1 / 255.0,
            size=(self.input_width, self.input_height),
            swapRB=True,
            crop=False
        )
        outputs = self.session.run(
            None,
            {self.input_name: blob}
        )
        predictions = outputs[0][0].T
        boxes = []
        confidences = []
        class_ids = []
        for prediction in predictions:
            scores = prediction[4:]
            class_id = int(np.argmax(scores))
            confidence = float(scores[class_id])
            if confidence < self.confidence_threshold:
                continue
            if class_id >= len(self.class_names):
                continue
            object_name = self.class_names[class_id]
            if object_name not in self.target_objects:
                continue
            center_x, center_y, box_width, box_height = prediction[:4]
            x1 = (center_x - box_width / 2 - pad_x) / scale
            y1 = (center_y - box_height / 2 - pad_y) / scale
            x2 = (center_x + box_width / 2 - pad_x) / scale
            y2 = (center_y + box_height / 2 - pad_y) / scale
            x1 = max(0, min(width - 1, int(x1)))
            y1 = max(0, min(height - 1, int(y1)))
            x2 = max(0, min(width, int(x2)))
            y2 = max(0, min(height, int(y2)))
            if x2 <= x1 or y2 <= y1:
                continue
            boxes.append([
                x1,
                y1,
                x2 - x1,
                y2 - y1
            ])
            confidences.append(confidence)
            class_ids.append(class_id)
        detections = []
        indices = cv2.dnn.NMSBoxes(
            boxes,
            confidences,
            self.confidence_threshold,
            0.45
        )
        if len(indices) > 0:
            for index in np.array(indices).flatten():
                x, y, box_width, box_height = boxes[index]
                class_id = class_ids[index]
                confidence = confidences[index]
                object_name = self.class_names[class_id]
                center_x = x + box_width // 2
                center_y = y + box_height // 2
                if center_x < width / 3:
                    position = "Left"
                elif center_x > width * 2 / 3:
                    position = "Right"
                else:
                    position = "Center"
                cv2.rectangle(
                    result_frame,
                    (x, y),
                    (x + box_width, y + box_height),
                    (0, 255, 0),
                    2
                )
                label = f"{object_name}: {confidence * 100:.1f}%"
                cv2.putText(
                    result_frame,
                    label,
                    (x, max(y - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )
                detections.append({
                    "object": object_name,
                    "confidence": round(confidence, 3),
                    "position": position,
                    "bounding_box": {
                        "x": x,
                        "y": y,
                        "width": box_width,
                        "height": box_height
                    },
                    "center": {
                        "x": center_x,
                        "y": center_y
                    }
                })
        information = {
            "total_objects": len(detections),
            "objects": detections
        }
        return result_frame, information