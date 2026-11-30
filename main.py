import time

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from src import angle_gestures, distance_gestures
from src.config import (
    CAMERA_INDEX,
    DEFAULT_OBJECT_RADIUS,
    DetectionMode,
    FPS_WARMUP_FRAMES,
    Gesture,
    HAND_CONNECTIONS,
    MAX_OBJECT_RADIUS,
    MIN_HAND_DETECTION_CONFIDENCE,
    MIN_HAND_PRESENCE_CONFIDENCE,
    MIN_OBJECT_RADIUS,
    MIN_PINCH_ANGLE,
    MIN_PINCH_DISTANCE,
    MIN_TRACKING_CONFIDENCE,
    MODEL_PATH,
    NUM_HANDS,
    WINDOW_NAME,
    ZOOM_SMOOTHING_ALPHA,
)


def main() -> None:
    base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
    options = vision.HandLandmarkerOptions(
        base_options=base_options,
        num_hands=NUM_HANDS,
        min_hand_detection_confidence=MIN_HAND_DETECTION_CONFIDENCE,
        min_hand_presence_confidence=MIN_HAND_PRESENCE_CONFIDENCE,
        min_tracking_confidence=MIN_TRACKING_CONFIDENCE,
    )
    detector = vision.HandLandmarker.create_from_options(options)
    cap = cv2.VideoCapture(CAMERA_INDEX)

    mode = DetectionMode.ANGLE
    current_gesture = Gesture.NONE

    ball_active = False
    ball_radius = DEFAULT_OBJECT_RADIUS
    ball_x, ball_y = 0, 0

    is_zooming = False
    start_pinch_value = 0.0
    start_ball_radius = 0

    prev_time = 0.0
    min_fps = float("inf")
    max_fps = 0.0
    frame_count = 0

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            continue

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        detection_result = detector.detect(mp_image)
        current_gesture = Gesture.NONE

        if detection_result.hand_landmarks:
            # Pair each hand's 21 landmarks with its handedness classification
            for hand_landmarks, handedness in zip(
                detection_result.hand_landmarks, detection_result.handedness
            ):
                # 1. Fast list comprehension to convert normalized coordinates to pixels
                pixel_points = [
                    (int(lm.x * w), int(lm.y * h)) for lm in hand_landmarks
                ]

                # 2. Draw skeleton lines and joint circles
                for start_idx, end_idx in HAND_CONNECTIONS:
                    cv2.line(
                        frame,
                        pixel_points[start_idx],
                        pixel_points[end_idx],
                        (255, 255, 255),
                        1,
                    )
                for px, py in pixel_points:
                    cv2.circle(frame, (px, py), 5, (223, 192, 131), -1)

                if mode == DetectionMode.ANGLE:
                    current_gesture = angle_gestures.map_gestures(pixel_points)
                else:
                    current_gesture = distance_gestures.map_gestures(
                        pixel_points
                    )

                if current_gesture != Gesture.RESIZE_ITEM or not ball_active:
                    is_zooming = False

                match current_gesture:
                    case Gesture.SPAWN_ITEM:
                        if not ball_active:
                            ball_x, ball_y = pixel_points[8]
                            ball_active = True
                    case Gesture.DELETE_ITEM:
                        ball_active = False
                    case Gesture.MOVE_ITEM:
                        if ball_active:
                            ball_x, ball_y = pixel_points[8]
                    case Gesture.RESIZE_ITEM:
                        if ball_active:
                            if mode == DetectionMode.ANGLE:
                                zoom_value: float | None = (
                                    angle_gestures.get_pinch_zoom_angle(
                                        pixel_points
                                    )
                                )
                                min_start = MIN_PINCH_ANGLE
                            else:
                                zoom_value = (
                                    distance_gestures.get_pinch_zoom_distance(
                                        pixel_points
                                    )
                                )
                                min_start = MIN_PINCH_DISTANCE

                            if zoom_value is not None:
                                if not is_zooming:
                                    is_zooming = True
                                    start_pinch_value = max(
                                        zoom_value, min_start
                                    )
                                    start_ball_radius = ball_radius
                                else:
                                    ratio = zoom_value / start_pinch_value
                                    target_radius = start_ball_radius * ratio
                                    smoothed_radius = int(
                                        ZOOM_SMOOTHING_ALPHA * target_radius
                                        + (1.0 - ZOOM_SMOOTHING_ALPHA)
                                        * ball_radius
                                    )
                                    ball_radius = max(
                                        MIN_OBJECT_RADIUS,
                                        min(MAX_OBJECT_RADIUS, smoothed_radius),
                                    )
                            else:
                                is_zooming = False
        else:
            is_zooming = False

        curr_time = time.time()
        if curr_time - prev_time > 0:
            fps = 1 / (curr_time - prev_time)
        else:
            fps = 0.0
        prev_time = curr_time

        frame_count += 1
        if frame_count > FPS_WARMUP_FRAMES:
            min_fps = min(min_fps, fps)
            max_fps = max(max_fps, fps)

        cv2.putText(
            frame,
            f"Mode: {mode.value} (M)",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2,
        )
        cv2.putText(
            frame,
            f"FPS: {int(fps)}",
            (w - 200, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 0, 0),
            2,
        )
        if min_fps != float("inf"):
            cv2.putText(
                frame,
                f"Min FPS: {int(min_fps)}",
                (w - 200, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2,
            )
            cv2.putText(
                frame,
                f"Max FPS: {int(max_fps)}",
                (w - 200, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )

        if ball_active:
            distance_gestures.spawn_item(ball_x, ball_y, frame, ball_radius)

        cv2.imshow(WINDOW_NAME, frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("m"):
            mode = (
                DetectionMode.DISTANCE
                if mode == DetectionMode.ANGLE
                else DetectionMode.ANGLE
            )
            is_zooming = False

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
