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


def is_point_in_bounds(
    point: tuple[int, int], center: tuple[int, int], half_size: int
) -> bool:
    return (
        abs(point[0] - center[0]) <= half_size
        and abs(point[1] - center[1]) <= half_size
    )


def rotate_3d_point(
    point: tuple[float, float, float], angle_x: float, angle_y: float
) -> tuple[float, float, float]:
    x, y, z = point

    cos_y = math.cos(angle_y)
    sin_y = math.sin(angle_y)
    x_rot = x * cos_y + z * sin_y
    z_rot = -x * sin_y + z * cos_y

    cos_x = math.cos(angle_x)
    sin_x = math.sin(angle_x)
    y_rot = y * cos_x - z_rot * sin_x
    z_final = y * sin_x + z_rot * cos_x

    return (x_rot, y_rot, z_final)
