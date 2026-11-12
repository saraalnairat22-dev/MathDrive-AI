import cv2
import numpy as np
class RoadDetectionService:
    def process_frame(self, frame):
        height, width = frame.shape[:2]
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        white_mask = cv2.inRange(
            hsv,
            np.array([0, 0, 175]),
            np.array([180, 85, 255])
        )
        yellow_mask = cv2.inRange(
            hsv,
            np.array([15, 70, 100]),
            np.array([40, 255, 255])
        )
        color_mask = cv2.bitwise_or(
            white_mask,
            yellow_mask
        )
        kernel = np.ones((3, 3), np.uint8)
        color_mask = cv2.morphologyEx(
            color_mask,
            cv2.MORPH_OPEN,
            kernel
        )
        color_mask = cv2.morphologyEx(
            color_mask,
            cv2.MORPH_CLOSE,
            kernel
        )
        edges = cv2.Canny(color_mask, 50, 150)
        road_polygon = np.array([[
            (int(width * 0.05), height),
            (int(width * 0.30), int(height * 0.48)),
            (int(width * 0.70), int(height * 0.48)),
            (int(width * 0.95), height)
        ]], dtype=np.int32)
        road_mask = np.zeros_like(edges)
        cv2.fillPoly(
            road_mask,
            road_polygon,
            255
        )
        road_edges = cv2.bitwise_and(
            edges,
            road_mask
        )
        lines = cv2.HoughLinesP(
            road_edges,
            1,
            np.pi / 180,
            threshold=45,
            minLineLength=40,
            maxLineGap=50
        )
        result = frame.copy()
        left_points = []
        right_points = []
        left_candidates = 0
        right_candidates = 0
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = np.asarray(line).reshape(-1)
                dx = x2 - x1
                dy = y2 - y1
                if abs(dx) < 2:
                    continue
                slope = dy / dx
                midpoint_x = (x1 + x2) / 2
                midpoint_y = (y1 + y2) / 2
                if midpoint_y < height * 0.50:
                    continue
                if abs(slope) < 0.4 or abs(slope) > 3.5:
                    continue
                if slope < 0 and midpoint_x < width * 0.55:
                    left_points.extend([
                        (x1, y1),
                        (x2, y2)
                    ])
                    left_candidates += 1
                elif slope > 0 and midpoint_x > width * 0.45:
                    right_points.extend([
                        (x1, y1),
                        (x2, y2)
                    ])

                    right_candidates += 1
        def fit_lane(points):
            if len(points) < 2:
                return None
            points = np.array(points)

            x_values = points[:, 0]
            y_values = points[:, 1]

            try:
                coefficients = np.polyfit(
                    y_values,
                    x_values,
                    1
                )

                return coefficients

            except (ValueError, np.linalg.LinAlgError):
                return None

        left_lane = fit_lane(left_points)
        right_lane = fit_lane(right_points)
        y_bottom = height - 1
        y_top = int(height * 0.52)

        def get_line_coordinates(coefficients):

            if coefficients is None:
                return None

            slope, intercept = coefficients

            x_bottom = int(
                slope * y_bottom + intercept
            )

            x_top = int(
                slope * y_top + intercept
            )

            x_bottom = int(np.clip(x_bottom, 0, width - 1))
            x_top = int(np.clip(x_top, 0, width - 1))

            return (
                (x_bottom, y_bottom),
                (x_top, y_top)
            )

        left_line = get_line_coordinates(left_lane)
        right_line = get_line_coordinates(right_lane)
        if left_line is not None:

            cv2.line(
                result,
                left_line[0],
                left_line[1],
                (0, 255, 0),
                5
            )

        if right_line is not None:

            cv2.line(
                result,
                right_line[0],
                right_line[1],
                (0, 255, 0),
                5
            )
        lane_center = None
        lane_offset = None
        lane_position = "Unknown"
        if left_line is not None and right_line is not None:

            lane_polygon = np.array([[
                left_line[0],
                left_line[1],
                right_line[1],
                right_line[0]
            ]], dtype=np.int32)

            overlay = result.copy()

            cv2.fillPoly(
                overlay,
                lane_polygon,
                (0, 200, 100)
            )

            result = cv2.addWeighted(
                overlay,
                0.25,
                result,
                0.75,
                0
            )
            cv2.line(
                result,
                left_line[0],
                left_line[1],
                (0, 255, 0),
                5
            )

            cv2.line(
                result,
                right_line[0],
                right_line[1],
                (0, 255, 0),
                5
            )
            lane_center = int(
                (left_line[0][0] + right_line[0][0]) / 2
            )
            image_center = width // 2
            lane_offset = lane_center - image_center
            if lane_offset < -20:
                lane_position = "Right"
            elif lane_offset > 20:
                lane_position = "Left"
            else:
                lane_position = "Center"
            cv2.circle(
                result,
                (lane_center, y_bottom - 10),
                7,
                (0, 255, 255),
                -1
            )
            cv2.circle(
                result,
                (image_center, y_bottom - 10),
                7,
                (255, 0, 0),
                -1
            )
        cv2.putText(
            result,
            f"Left Lane: {'Detected' if left_line else 'Not Detected'}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2
        )
        cv2.putText(
            result,
            f"Right Lane: {'Detected' if right_line else 'Not Detected'}",
            (20, 65),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2
        )
        cv2.putText(
            result,
            f"Lane Position: {lane_position}",
            (20, 95),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 255),
            2
        )
        information = {
            "left_lane_detected": left_line is not None,
            "right_lane_detected": right_line is not None,
            "left_lane_candidates": left_candidates,
            "right_lane_candidates": right_candidates,
            "lane_center": lane_center,
            "lane_offset_pixels": lane_offset,
            "lane_position": lane_position
        }
        return result, information