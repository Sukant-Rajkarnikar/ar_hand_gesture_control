import cv2
import numpy as np

from src import math_functions
from src.config import (
    CUBE_EDGES,
    CUBE_VERTICES,
    FINGER_DISTANCE_THRESHOLD,
    Gesture,
    PINCH_DISTANCE_THRESHOLD,
    THUMB_DISTANCE_THRESHOLD,
)


def spawn_item(
    posx: int, posy: int, frame: np.ndarray, ball_radius: int
) -> None:
    cv2.circle(frame, (posx, posy), ball_radius, (0, 255, 0), 2)


def spawn_cube(
    frame: np.ndarray,
    cx: int,
    cy: int,
    size: int,
    color: tuple[int, int, int] = (0, 255, 255),
) -> None:
    # 1. Perspective offset for the back face
    # We shift it up and to the right by half the size to simulate depth
    depth = size // 2

    # 2. Define the 4 corners of the FRONT face
    f_tl = (cx - size, cy - size)  # Front Top-Left
    f_tr = (cx + size, cy - size)  # Front Top-Right
    f_br = (cx + size, cy + size)  # Front Bottom-Right
    f_bl = (cx - size, cy + size)  # Front Bottom-Left

    # 3. Define the 4 corners of the BACK face (shifted by 'depth')
    b_tl = (cx - size + depth, cy - size - depth)
    b_tr = (cx + size + depth, cy - size - depth)
    b_br = (cx + size + depth, cy + size - depth)
    b_bl = (cx - size + depth, cy + size - depth)

    thickness = 2

    # 4. Draw the FRONT face (4 lines)
    cv2.line(frame, f_tl, f_tr, color, thickness)
    cv2.line(frame, f_tr, f_br, color, thickness)
    cv2.line(frame, f_br, f_bl, color, thickness)
    cv2.line(frame, f_bl, f_tl, color, thickness)

    # 5. Draw the BACK face (4 lines)
    cv2.line(frame, b_tl, b_tr, color, thickness)
    cv2.line(frame, b_tr, b_br, color, thickness)
    cv2.line(frame, b_br, b_bl, color, thickness)
    cv2.line(frame, b_bl, b_tl, color, thickness)

    # 6. Draw the CONNECTING edges (4 lines)
    cv2.line(frame, f_tl, b_tl, color, thickness)
    cv2.line(frame, f_tr, b_tr, color, thickness)
    cv2.line(frame, f_br, b_br, color, thickness)
    cv2.line(frame, f_bl, b_bl, color, thickness)


def draw_rotated_cube(
    frame: np.ndarray,
    cx: int,
    cy: int,
    size: int,
    angle_x: float,
    angle_y: float,
    color: tuple[int, int, int] = (0, 255, 255),
) -> None:
    projected: list[tuple[int, int]] = []
    for vertex in CUBE_VERTICES:
        rx, ry, rz = math_functions.rotate_3d_point(vertex, angle_x, angle_y)
        scale = 4.0 / (4.0 - rz)
        px = cx + int(rx * size * scale)
        py = cy + int(ry * size * scale)
        projected.append((px, py))

    for start_idx, end_idx in CUBE_EDGES:
        cv2.line(frame, projected[start_idx], projected[end_idx], color, 2)


def finger_point(
    index_fin: float,
    mid_fin: float,
    ring_fin: float,
    pinky_fin: float,
    thumb: float,
) -> bool:
    return (
        index_fin > FINGER_DISTANCE_THRESHOLD
        and mid_fin < FINGER_DISTANCE_THRESHOLD
        and ring_fin < FINGER_DISTANCE_THRESHOLD
        and pinky_fin < FINGER_DISTANCE_THRESHOLD
        and thumb < THUMB_DISTANCE_THRESHOLD
    )


def fist(
    index_fin: float, mid_fin: float, ring_fin: float, pinky_fin: float
) -> bool:
    return (
        index_fin < FINGER_DISTANCE_THRESHOLD
        and mid_fin < FINGER_DISTANCE_THRESHOLD
        and ring_fin < FINGER_DISTANCE_THRESHOLD
        and pinky_fin < FINGER_DISTANCE_THRESHOLD
    )


def two_fingers(
    index_fin: float, mid_fin: float, ring_fin: float, pinky_fin: float
) -> bool:
    return (
        index_fin > FINGER_DISTANCE_THRESHOLD
        and mid_fin > FINGER_DISTANCE_THRESHOLD
        and ring_fin < FINGER_DISTANCE_THRESHOLD
        and pinky_fin < FINGER_DISTANCE_THRESHOLD
    )


def is_pinching(pixel_points: list[tuple[int, int]]) -> bool:
    index_thumb_distance = math_functions.get_euclidean_distance(
        pixel_points[8], pixel_points[4]
    )
    return index_thumb_distance < PINCH_DISTANCE_THRESHOLD


def is_zoom_in(pixel_points: list[tuple[int, int]]) -> bool:
    index_thumb_distance = math_functions.get_euclidean_distance(
        pixel_points[8], pixel_points[4]
    )
    return index_thumb_distance < PINCH_DISTANCE_THRESHOLD


def get_pinch_zoom_distance(
    pixel_points: list[tuple[int, int]],
) -> float | None:
    mid_fin = math_functions.get_euclidean_distance(
        pixel_points[12], pixel_points[1]
    )
    ring_fin = math_functions.get_euclidean_distance(
        pixel_points[16], pixel_points[1]
    )
    pinky_fin = math_functions.get_euclidean_distance(
        pixel_points[20], pixel_points[1]
    )
    thumb = math_functions.get_euclidean_distance(
        pixel_points[4], pixel_points[0]
    )

    if (
        mid_fin < FINGER_DISTANCE_THRESHOLD
        and ring_fin < FINGER_DISTANCE_THRESHOLD
        and pinky_fin < FINGER_DISTANCE_THRESHOLD
        and thumb > THUMB_DISTANCE_THRESHOLD
    ):
        return math_functions.get_euclidean_distance(
            pixel_points[8], pixel_points[4]
        )

    return None


def map_gestures(pixel_points: list[tuple[int, int]]) -> Gesture:
    index_fin = math_functions.get_euclidean_distance(
        pixel_points[8], pixel_points[1]
    )
    mid_fin = math_functions.get_euclidean_distance(
        pixel_points[12], pixel_points[1]
    )
    ring_fin = math_functions.get_euclidean_distance(
        pixel_points[16], pixel_points[1]
    )
    pinky_fin = math_functions.get_euclidean_distance(
        pixel_points[20], pixel_points[1]
    )
    thumb = math_functions.get_euclidean_distance(
        pixel_points[4], pixel_points[0]
    )

    if finger_point(index_fin, mid_fin, ring_fin, pinky_fin, thumb):
        return Gesture.SPAWN_ITEM
    if fist(index_fin, mid_fin, ring_fin, pinky_fin):
        return Gesture.DELETE_ITEM
    if (
        two_fingers(index_fin, mid_fin, ring_fin, pinky_fin)
        and thumb > THUMB_DISTANCE_THRESHOLD
    ):
        return Gesture.ROTATE_ITEM
    if (
        two_fingers(index_fin, mid_fin, ring_fin, pinky_fin)
        and thumb < THUMB_DISTANCE_THRESHOLD
    ):
        return Gesture.MOVE_ITEM
    if get_pinch_zoom_distance(pixel_points) is not None:
        return Gesture.RESIZE_ITEM
    return Gesture.NONE
