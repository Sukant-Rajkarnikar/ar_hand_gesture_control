from enum import Enum


class Gesture(Enum):
    NONE = 0
    SPAWN_ITEM = 1
    MOVE_ITEM = 2
    RESIZE_ITEM = 3
    DELETE_ITEM = 4


class DetectionMode(Enum):
    ANGLE = "ANGLE"
    DISTANCE = "DISTANCE"


MODEL_PATH: str = "models/hand_landmarker.task"
WINDOW_NAME: str = "AR Hand Tracker"
CAMERA_INDEX: int = 0

NUM_HANDS: int = 1
MIN_HAND_DETECTION_CONFIDENCE: float = 0.7
MIN_HAND_PRESENCE_CONFIDENCE: float = 0.5
MIN_TRACKING_CONFIDENCE: float = 0.5

HAND_CONNECTIONS: list[tuple[int, int]] = [
    (0, 1),
    (1, 2),
    (2, 3),
    (3, 4),
    (0, 5),
    (5, 6),
    (6, 7),
    (7, 8),
    (5, 9),
    (9, 10),
    (10, 11),
    (11, 12),
    (9, 13),
    (13, 14),
    (14, 15),
    (15, 16),
    (13, 17),
    (0, 17),
    (17, 18),
    (18, 19),
    (19, 20),
]

INDEX_ANGLE_THRESHOLD: float = 160.0
RESIZE_INDEX_ANGLE_THRESHOLD: float = 120.0
FINGER_ANGLE_THRESHOLD: float = 160.0
THUMB_ANGLE_THRESHOLD: float = 120.0

FINGER_DISTANCE_THRESHOLD: float = 55.0
THUMB_DISTANCE_THRESHOLD: float = 60.0
PINCH_DISTANCE_THRESHOLD: float = 55.0

MIN_PINCH_ANGLE: float = 5.0
MIN_PINCH_DISTANCE: float = 10.0
ZOOM_SMOOTHING_ALPHA: float = 0.25

DEFAULT_OBJECT_RADIUS: int = 20
MIN_OBJECT_RADIUS: int = 10
MAX_OBJECT_RADIUS: int = 250
FPS_WARMUP_FRAMES: int = 10
