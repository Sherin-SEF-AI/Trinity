"""
Performance metrics and evaluation utilities for SENTINEL.

Provides functions for calculating IoU, FPS, and other metrics.
"""

import numpy as np
import time
from typing import Tuple, List
from collections import deque


def calculate_iou(
    box1: Tuple[float, float, float, float],
    box2: Tuple[float, float, float, float]
) -> float:
    """
    Calculate Intersection over Union for 2D boxes.

    Args:
        box1: (x1, y1, x2, y2)
        box2: (x1, y1, x2, y2)

    Returns:
        IoU value (0-1)
    """
    x1_1, y1_1, x2_1, y2_1 = box1
    x1_2, y1_2, x2_2, y2_2 = box2

    # Calculate intersection
    x1_i = max(x1_1, x1_2)
    y1_i = max(y1_1, y1_2)
    x2_i = min(x2_1, x2_2)
    y2_i = min(y2_1, y2_2)

    if x2_i < x1_i or y2_i < y1_i:
        return 0.0

    intersection = (x2_i - x1_i) * (y2_i - y1_i)

    # Calculate union
    area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
    area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
    union = area1 + area2 - intersection

    if union == 0:
        return 0.0

    return intersection / union


def calculate_iou_3d(
    box1: Tuple[float, float, float, float, float, float, float],
    box2: Tuple[float, float, float, float, float, float, float]
) -> float:
    """
    Calculate IoU for 3D bounding boxes.

    Args:
        box1: (x, y, z, w, h, l, θ)
        box2: (x, y, z, w, h, l, θ)

    Returns:
        IoU value (0-1)
    """
    # Simplified 3D IoU using BEV projection
    x1, y1, z1, w1, h1, l1, theta1 = box1
    x2, y2, z2, w2, h2, l2, theta2 = box2

    # For simplicity, calculate IoU on XY plane (BEV)
    # In production, use proper 3D IoU with rotation

    # Convert to axis-aligned boxes (approximation)
    half_w1, half_l1 = w1 / 2, l1 / 2
    half_w2, half_l2 = w2 / 2, l2 / 2

    # BEV boxes
    bev_box1 = (x1 - half_w1, y1 - half_l1, x1 + half_w1, y1 + half_l1)
    bev_box2 = (x2 - half_w2, y2 - half_l2, x2 + half_w2, y2 + half_l2)

    bev_iou = calculate_iou(bev_box1, bev_box2)

    # Height overlap
    z1_min, z1_max = z1 - h1 / 2, z1 + h1 / 2
    z2_min, z2_max = z2 - h2 / 2, z2 + h2 / 2

    z_overlap = max(0, min(z1_max, z2_max) - max(z1_min, z2_min))
    z_union = (z1_max - z1_min) + (z2_max - z2_min) - z_overlap

    if z_union == 0:
        return 0.0

    # Combine BEV and height
    iou_3d = bev_iou * (z_overlap / z_union)

    return iou_3d


def calculate_fps(timestamps: List[float]) -> float:
    """
    Calculate FPS from timestamps.

    Args:
        timestamps: List of timestamps

    Returns:
        FPS value
    """
    if len(timestamps) < 2:
        return 0.0

    time_diff = timestamps[-1] - timestamps[0]
    if time_diff == 0:
        return 0.0

    return (len(timestamps) - 1) / time_diff


class MovingAverage:
    """Compute moving average of values."""

    def __init__(self, window_size: int = 30):
        """
        Initialize moving average.

        Args:
            window_size: Number of values to average
        """
        self.window_size = window_size
        self.values = deque(maxlen=window_size)

    def update(self, value: float) -> float:
        """
        Add new value and return current average.

        Args:
            value: New value to add

        Returns:
            Current moving average
        """
        self.values.append(value)
        return self.get()

    def get(self) -> float:
        """
        Get current moving average.

        Returns:
            Moving average
        """
        if not self.values:
            return 0.0
        return sum(self.values) / len(self.values)

    def reset(self) -> None:
        """Reset the moving average."""
        self.values.clear()


class LatencyTracker:
    """Track latency for different modules."""

    def __init__(self):
        """Initialize latency tracker."""
        self.latencies = {}
        self.start_times = {}

    def start(self, module_name: str) -> None:
        """
        Start timing for a module.

        Args:
            module_name: Name of the module
        """
        self.start_times[module_name] = time.time()

    def stop(self, module_name: str) -> float:
        """
        Stop timing and record latency.

        Args:
            module_name: Name of the module

        Returns:
            Latency in milliseconds
        """
        if module_name not in self.start_times:
            return 0.0

        latency_ms = (time.time() - self.start_times[module_name]) * 1000

        if module_name not in self.latencies:
            self.latencies[module_name] = MovingAverage()

        self.latencies[module_name].update(latency_ms)

        return latency_ms

    def get_average(self, module_name: str) -> float:
        """
        Get average latency for a module.

        Args:
            module_name: Name of the module

        Returns:
            Average latency in milliseconds
        """
        if module_name not in self.latencies:
            return 0.0

        return self.latencies[module_name].get()

    def get_all_averages(self) -> dict:
        """
        Get average latencies for all modules.

        Returns:
            Dictionary of module_name -> average_latency
        """
        return {
            name: tracker.get()
            for name, tracker in self.latencies.items()
        }


class FPSCounter:
    """Count frames per second."""

    def __init__(self, window_size: int = 30):
        """
        Initialize FPS counter.

        Args:
            window_size: Number of frames to average
        """
        self.timestamps = deque(maxlen=window_size)

    def tick(self) -> float:
        """
        Register a new frame and return current FPS.

        Returns:
            Current FPS
        """
        self.timestamps.append(time.time())

        if len(self.timestamps) < 2:
            return 0.0

        time_span = self.timestamps[-1] - self.timestamps[0]
        if time_span == 0:
            return 0.0

        return (len(self.timestamps) - 1) / time_span

    def reset(self) -> None:
        """Reset the FPS counter."""
        self.timestamps.clear()


def calculate_mAP(
    predictions: List[dict],
    ground_truths: List[dict],
    iou_threshold: float = 0.5
) -> float:
    """
    Calculate mean Average Precision.

    Args:
        predictions: List of predictions with 'bbox', 'class', 'confidence'
        ground_truths: List of ground truths with 'bbox', 'class'
        iou_threshold: IoU threshold for matching

    Returns:
        mAP value
    """
    # Sort predictions by confidence
    predictions = sorted(predictions, key=lambda x: x['confidence'], reverse=True)

    tp = 0
    fp = 0
    matched_gt = set()

    for pred in predictions:
        best_iou = 0
        best_gt_idx = -1

        for gt_idx, gt in enumerate(ground_truths):
            if gt_idx in matched_gt:
                continue

            if pred['class'] != gt['class']:
                continue

            iou = calculate_iou(pred['bbox'], gt['bbox'])

            if iou > best_iou:
                best_iou = iou
                best_gt_idx = gt_idx

        if best_iou >= iou_threshold:
            tp += 1
            matched_gt.add(best_gt_idx)
        else:
            fp += 1

    fn = len(ground_truths) - len(matched_gt)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0

    # Simplified mAP (single IoU threshold)
    return precision


def calculate_miou(
    pred_mask: np.ndarray,
    gt_mask: np.ndarray,
    num_classes: int
) -> float:
    """
    Calculate mean Intersection over Union for segmentation.

    Args:
        pred_mask: Predicted segmentation mask
        gt_mask: Ground truth segmentation mask
        num_classes: Number of classes

    Returns:
        mIoU value
    """
    ious = []

    for cls in range(num_classes):
        pred_cls = (pred_mask == cls)
        gt_cls = (gt_mask == cls)

        intersection = np.logical_and(pred_cls, gt_cls).sum()
        union = np.logical_or(pred_cls, gt_cls).sum()

        if union == 0:
            continue

        iou = intersection / union
        ious.append(iou)

    return np.mean(ious) if ious else 0.0
