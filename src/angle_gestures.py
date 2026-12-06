from src import math_functions
from src.config import (
    FINGER_CURLED_THRESHOLD,
    FINGER_EXTENDED_THRESHOLD,
    Gesture,
    RESIZE_INDEX_ANGLE_THRESHOLD,
    THUMB_ANGLE_THRESHOLD,
)


def map_gestures(pixel_points: list[tuple[int, int]]) -> Gesture:
    index_fin = math_functions.get_angle(
        pixel_points[8], pixel_points[5], pixel_points[0]
    )
    mid_fin = math_functions.get_angle(
        pixel_points[12], pixel_points[9], pixel_points[0]
    )
    ring_fin = math_functions.get_angle(
        pixel_points[16], pixel_points[13], pixel_points[0]
    )
    pinky_fin = math_functions.get_angle(
        pixel_points[20], pixel_points[17], pixel_points[0]
    )
    thumb = math_functions.get_angle(
        pixel_points[4], pixel_points[2], pixel_points[0]
    )

    if (
        index_fin > FINGER_EXTENDED_THRESHOLD
        and mid_fin < FINGER_CURLED_THRESHOLD
        and ring_fin < FINGER_CURLED_THRESHOLD
        and pinky_fin < FINGER_CURLED_THRESHOLD
        and thumb < THUMB_ANGLE_THRESHOLD
    ):
        return Gesture.SPAWN_ITEM
    if (
        index_fin < FINGER_CURLED_THRESHOLD
        and mid_fin < FINGER_CURLED_THRESHOLD
        and ring_fin < FINGER_CURLED_THRESHOLD
        and pinky_fin < FINGER_CURLED_THRESHOLD
        and thumb < THUMB_ANGLE_THRESHOLD
    ):
        return Gesture.DELETE_ITEM
    if (
        index_fin > FINGER_EXTENDED_THRESHOLD
        and mid_fin > FINGER_EXTENDED_THRESHOLD
        and ring_fin < FINGER_CURLED_THRESHOLD
        and pinky_fin < FINGER_CURLED_THRESHOLD
        and thumb < THUMB_ANGLE_THRESHOLD
    ):
        return Gesture.MOVE_ITEM
    if (
        index_fin > FINGER_EXTENDED_THRESHOLD
        and mid_fin > FINGER_EXTENDED_THRESHOLD
        and ring_fin < FINGER_CURLED_THRESHOLD
        and pinky_fin < FINGER_CURLED_THRESHOLD
        and thumb > THUMB_ANGLE_THRESHOLD
    ):
        return Gesture.ROTATE_ITEM
    if (
        index_fin > RESIZE_INDEX_ANGLE_THRESHOLD
        and mid_fin < FINGER_CURLED_THRESHOLD
        and ring_fin < FINGER_CURLED_THRESHOLD
        and pinky_fin < FINGER_CURLED_THRESHOLD
        and thumb > THUMB_ANGLE_THRESHOLD
    ):
        return Gesture.RESIZE_ITEM
    return Gesture.NONE


def get_pinch_zoom_angle(pixel_points: list[tuple[int, int]]) -> float:
    return math_functions.get_angle(
        pixel_points[8], pixel_points[0], pixel_points[4]
    )
