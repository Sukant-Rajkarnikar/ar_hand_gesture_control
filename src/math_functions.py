import math


def get_euclidean_distance(p1: tuple[int, int], p2: tuple[int, int]) -> float:
    return math.dist(p1, p2)


def get_angle(
    p1: tuple[int, int], p2: tuple[int, int], p3: tuple[int, int]
) -> float:
    delta_y1 = p1[1] - p2[1]
    delta_x1 = p1[0] - p2[0]
    delta_y2 = p3[1] - p2[1]
    delta_x2 = p3[0] - p2[0]

    angle1 = math.degrees(math.atan2(delta_y1, delta_x1))
    angle2 = math.degrees(math.atan2(delta_y2, delta_x2))

    angle = abs(angle2 - angle1)

    if angle > 180.0:
        angle = 360.0 - angle

    return angle
