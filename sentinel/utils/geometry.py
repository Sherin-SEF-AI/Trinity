"""
Geometric transformation utilities for SENTINEL.

Handles coordinate transformations, camera projections, and 3D geometry.
"""

import numpy as np
from typing import Tuple, List


def rotation_matrix_from_euler(
    roll: float,
    pitch: float,
    yaw: float,
    order: str = 'xyz'
) -> np.ndarray:
    """
    Create rotation matrix from Euler angles.

    Args:
        roll: Roll angle in radians
        pitch: Pitch angle in radians
        yaw: Yaw angle in radians
        order: Rotation order (default 'xyz')

    Returns:
        3x3 rotation matrix
    """
    # Rotation matrices around each axis
    Rx = np.array([
        [1, 0, 0],
        [0, np.cos(roll), -np.sin(roll)],
        [0, np.sin(roll), np.cos(roll)]
    ])

    Ry = np.array([
        [np.cos(pitch), 0, np.sin(pitch)],
        [0, 1, 0],
        [-np.sin(pitch), 0, np.cos(pitch)]
    ])

    Rz = np.array([
        [np.cos(yaw), -np.sin(yaw), 0],
        [np.sin(yaw), np.cos(yaw), 0],
        [0, 0, 1]
    ])

    if order == 'xyz':
        R = Rz @ Ry @ Rx
    elif order == 'zyx':
        R = Rx @ Ry @ Rz
    else:
        raise ValueError(f"Unsupported rotation order: {order}")

    return R


def euler_from_rotation_matrix(R: np.ndarray) -> Tuple[float, float, float]:
    """
    Extract Euler angles from rotation matrix.

    Args:
        R: 3x3 rotation matrix

    Returns:
        Tuple of (roll, pitch, yaw) in radians
    """
    # Check for gimbal lock
    if abs(R[2, 0]) != 1:
        pitch = -np.arcsin(R[2, 0])
        roll = np.arctan2(R[2, 1] / np.cos(pitch), R[2, 2] / np.cos(pitch))
        yaw = np.arctan2(R[1, 0] / np.cos(pitch), R[0, 0] / np.cos(pitch))
    else:
        yaw = 0
        if R[2, 0] == -1:
            pitch = np.pi / 2
            roll = yaw + np.arctan2(R[0, 1], R[0, 2])
        else:
            pitch = -np.pi / 2
            roll = -yaw + np.arctan2(-R[0, 1], -R[0, 2])

    return roll, pitch, yaw


def transform_points(
    points: np.ndarray,
    rotation: np.ndarray,
    translation: np.ndarray
) -> np.ndarray:
    """
    Transform points using rotation and translation.

    Args:
        points: Nx3 array of points
        rotation: 3x3 rotation matrix
        translation: 3x1 translation vector

    Returns:
        Nx3 array of transformed points
    """
    if points.ndim == 1:
        points = points.reshape(1, -1)

    transformed = (rotation @ points.T).T + translation
    return transformed


def project_3d_to_2d(
    points_3d: np.ndarray,
    intrinsics: dict
) -> np.ndarray:
    """
    Project 3D points to 2D image plane.

    Args:
        points_3d: Nx3 array of 3D points
        intrinsics: Camera intrinsic parameters (fx, fy, cx, cy)

    Returns:
        Nx2 array of 2D image coordinates
    """
    fx = intrinsics['fx']
    fy = intrinsics['fy']
    cx = intrinsics['cx']
    cy = intrinsics['cy']

    # Avoid division by zero
    z = points_3d[:, 2]
    z = np.where(z == 0, 1e-6, z)

    x_2d = (points_3d[:, 0] * fx / z) + cx
    y_2d = (points_3d[:, 1] * fy / z) + cy

    return np.column_stack([x_2d, y_2d])


def undistort_points(
    points: np.ndarray,
    intrinsics: dict,
    distortion: List[float]
) -> np.ndarray:
    """
    Undistort points using camera distortion model.

    Args:
        points: Nx2 array of distorted image points
        intrinsics: Camera intrinsic parameters
        distortion: Distortion coefficients [k1, k2, p1, p2, k3]

    Returns:
        Nx2 array of undistorted points
    """
    import cv2

    fx = intrinsics['fx']
    fy = intrinsics['fy']
    cx = intrinsics['cx']
    cy = intrinsics['cy']

    camera_matrix = np.array([
        [fx, 0, cx],
        [0, fy, cy],
        [0, 0, 1]
    ])

    dist_coeffs = np.array(distortion)

    # Reshape for cv2
    points_reshaped = points.reshape(-1, 1, 2).astype(np.float32)

    # Undistort
    undistorted = cv2.undistortPoints(
        points_reshaped,
        camera_matrix,
        dist_coeffs,
        P=camera_matrix
    )

    return undistorted.reshape(-1, 2)


def apply_homography(
    points: np.ndarray,
    homography: np.ndarray
) -> np.ndarray:
    """
    Apply homography transformation to points.

    Args:
        points: Nx2 array of points
        homography: 3x3 homography matrix

    Returns:
        Nx2 array of transformed points
    """
    # Convert to homogeneous coordinates
    ones = np.ones((points.shape[0], 1))
    points_h = np.hstack([points, ones])

    # Apply homography
    transformed_h = (homography @ points_h.T).T

    # Convert back to Cartesian coordinates
    transformed = transformed_h[:, :2] / transformed_h[:, 2:3]

    return transformed


def calculate_distance_3d(
    point1: Tuple[float, float, float],
    point2: Tuple[float, float, float]
) -> float:
    """
    Calculate Euclidean distance between two 3D points.

    Args:
        point1: First point (x, y, z)
        point2: Second point (x, y, z)

    Returns:
        Distance in same units as input
    """
    p1 = np.array(point1)
    p2 = np.array(point2)
    return np.linalg.norm(p1 - p2)


def point_in_polygon(
    point: Tuple[float, float],
    polygon: np.ndarray
) -> bool:
    """
    Check if a point is inside a polygon using ray casting.

    Args:
        point: Point (x, y)
        polygon: Nx2 array of polygon vertices

    Returns:
        True if point is inside polygon
    """
    x, y = point
    n = len(polygon)
    inside = False

    p1x, p1y = polygon[0]
    for i in range(1, n + 1):
        p2x, p2y = polygon[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y

    return inside


def bbox_3d_to_corners(
    bbox: Tuple[float, float, float, float, float, float, float]
) -> np.ndarray:
    """
    Convert 3D bounding box to 8 corner points.

    Args:
        bbox: (x, y, z, w, h, l, θ) - center, dimensions, yaw angle

    Returns:
        8x3 array of corner points
    """
    x, y, z, w, h, l, theta = bbox

    # Create corners in object frame
    corners = np.array([
        [-w/2, -l/2, -h/2],
        [w/2, -l/2, -h/2],
        [w/2, l/2, -h/2],
        [-w/2, l/2, -h/2],
        [-w/2, -l/2, h/2],
        [w/2, -l/2, h/2],
        [w/2, l/2, h/2],
        [-w/2, l/2, h/2]
    ])

    # Rotation around Z-axis
    R = np.array([
        [np.cos(theta), -np.sin(theta), 0],
        [np.sin(theta), np.cos(theta), 0],
        [0, 0, 1]
    ])

    # Transform corners
    corners_rotated = (R @ corners.T).T
    corners_world = corners_rotated + np.array([x, y, z])

    return corners_world


def line_line_intersection_2d(
    line1: Tuple[Tuple[float, float], Tuple[float, float]],
    line2: Tuple[Tuple[float, float], Tuple[float, float]]
) -> Tuple[float, float]:
    """
    Find intersection point of two 2D lines.

    Args:
        line1: ((x1, y1), (x2, y2))
        line2: ((x3, y3), (x4, y4))

    Returns:
        Intersection point (x, y) or None if parallel
    """
    (x1, y1), (x2, y2) = line1
    (x3, y3), (x4, y4) = line2

    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)

    if abs(denom) < 1e-10:
        return None  # Lines are parallel

    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    x = x1 + t * (x2 - x1)
    y = y1 + t * (y2 - y1)

    return (x, y)
