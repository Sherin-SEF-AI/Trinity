"""
Image processing utilities for SENTINEL.

Provides functions for image manipulation, enhancement, and blending.
"""

import numpy as np
import cv2
from typing import Tuple, Optional


def resize_keep_aspect(
    image: np.ndarray,
    target_size: Tuple[int, int],
    pad_color: Tuple[int, int, int] = (0, 0, 0)
) -> Tuple[np.ndarray, float, Tuple[int, int]]:
    """
    Resize image while maintaining aspect ratio with padding.

    Args:
        image: Input image
        target_size: Target (width, height)
        pad_color: Color for padding

    Returns:
        Tuple of (resized_image, scale_factor, padding_offset)
    """
    h, w = image.shape[:2]
    target_w, target_h = target_size

    # Calculate scale factor
    scale = min(target_w / w, target_h / h)

    # Calculate new dimensions
    new_w = int(w * scale)
    new_h = int(h * scale)

    # Resize
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    # Create padded image
    padded = np.full((target_h, target_w, 3), pad_color, dtype=np.uint8)

    # Calculate padding offset (center the image)
    offset_x = (target_w - new_w) // 2
    offset_y = (target_h - new_h) // 2

    # Place resized image in padded canvas
    padded[offset_y:offset_y + new_h, offset_x:offset_x + new_w] = resized

    return padded, scale, (offset_x, offset_y)


def apply_clahe(
    image: np.ndarray,
    clip_limit: float = 2.0,
    tile_size: Tuple[int, int] = (8, 8)
) -> np.ndarray:
    """
    Apply Contrast Limited Adaptive Histogram Equalization.

    Args:
        image: Input image (grayscale or color)
        clip_limit: Threshold for contrast limiting
        tile_size: Size of grid for histogram equalization

    Returns:
        Enhanced image
    """
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_size)

    if len(image.shape) == 2:
        # Grayscale
        return clahe.apply(image)
    else:
        # Color - apply to luminance channel
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def blend_images(
    image1: np.ndarray,
    image2: np.ndarray,
    alpha: float = 0.5,
    method: str = "linear"
) -> np.ndarray:
    """
    Blend two images using specified method.

    Args:
        image1: First image
        image2: Second image
        alpha: Blending factor (0-1)
        method: Blending method ("linear", "average", "max")

    Returns:
        Blended image
    """
    if image1.shape != image2.shape:
        raise ValueError("Images must have the same shape")

    if method == "linear":
        return cv2.addWeighted(image1, alpha, image2, 1 - alpha, 0)
    elif method == "average":
        return ((image1.astype(np.float32) + image2.astype(np.float32)) / 2).astype(np.uint8)
    elif method == "max":
        return np.maximum(image1, image2)
    else:
        raise ValueError(f"Unknown blending method: {method}")


def create_overlay(
    image: np.ndarray,
    overlay: np.ndarray,
    alpha: float = 0.5,
    color_map: Optional[np.ndarray] = None
) -> np.ndarray:
    """
    Create overlay visualization on image.

    Args:
        image: Base image
        overlay: Overlay data (can be single channel)
        alpha: Overlay transparency
        color_map: Optional color map for overlay

    Returns:
        Image with overlay
    """
    result = image.copy()

    if overlay.ndim == 2:
        if color_map is not None:
            overlay_colored = cv2.applyColorMap(overlay, color_map)
        else:
            overlay_colored = cv2.cvtColor(overlay, cv2.COLOR_GRAY2BGR)
    else:
        overlay_colored = overlay

    # Ensure same size
    if overlay_colored.shape[:2] != image.shape[:2]:
        overlay_colored = cv2.resize(
            overlay_colored,
            (image.shape[1], image.shape[0]),
            interpolation=cv2.INTER_NEAREST
        )

    # Blend
    result = cv2.addWeighted(result, 1 - alpha, overlay_colored, alpha, 0)

    return result


def draw_bounding_box(
    image: np.ndarray,
    bbox: Tuple[int, int, int, int],
    label: str = "",
    color: Tuple[int, int, int] = (0, 255, 0),
    thickness: int = 2
) -> np.ndarray:
    """
    Draw bounding box on image.

    Args:
        image: Input image
        bbox: Bounding box (x1, y1, x2, y2)
        label: Optional label text
        color: Box color (B, G, R)
        thickness: Line thickness

    Returns:
        Image with bounding box
    """
    result = image.copy()
    x1, y1, x2, y2 = map(int, bbox)

    # Draw rectangle
    cv2.rectangle(result, (x1, y1), (x2, y2), color, thickness)

    # Draw label if provided
    if label:
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        font_thickness = 1

        # Get text size
        (text_width, text_height), baseline = cv2.getTextSize(
            label, font, font_scale, font_thickness
        )

        # Draw background rectangle for text
        cv2.rectangle(
            result,
            (x1, y1 - text_height - baseline - 5),
            (x1 + text_width, y1),
            color,
            -1
        )

        # Draw text
        cv2.putText(
            result,
            label,
            (x1, y1 - baseline - 2),
            font,
            font_scale,
            (255, 255, 255),
            font_thickness
        )

    return result


def create_heatmap(
    data: np.ndarray,
    colormap: int = cv2.COLORMAP_JET,
    normalize: bool = True
) -> np.ndarray:
    """
    Create heatmap visualization from data.

    Args:
        data: 2D array of values
        colormap: OpenCV colormap constant
        normalize: Whether to normalize data to [0, 255]

    Returns:
        Heatmap image (BGR)
    """
    if normalize:
        # Normalize to 0-255
        data_norm = ((data - data.min()) / (data.max() - data.min() + 1e-8) * 255).astype(np.uint8)
    else:
        data_norm = data.astype(np.uint8)

    heatmap = cv2.applyColorMap(data_norm, colormap)
    return heatmap


def multiband_blend(
    images: list,
    masks: list,
    num_bands: int = 5
) -> np.ndarray:
    """
    Multi-band blending using Laplacian pyramids.

    Args:
        images: List of images to blend
        masks: List of binary masks for each image
        num_bands: Number of pyramid levels

    Returns:
        Blended image
    """
    if len(images) != len(masks):
        raise ValueError("Number of images and masks must match")

    # Build Laplacian pyramids for images
    laplacian_pyramids = []
    for img in images:
        gaussian_pyramid = [img.astype(np.float32)]
        for i in range(num_bands - 1):
            img = cv2.pyrDown(gaussian_pyramid[-1])
            gaussian_pyramid.append(img)

        laplacian_pyramid = []
        for i in range(num_bands - 1):
            size = (gaussian_pyramid[i].shape[1], gaussian_pyramid[i].shape[0])
            expanded = cv2.pyrUp(gaussian_pyramid[i + 1], dstsize=size)
            laplacian = gaussian_pyramid[i] - expanded
            laplacian_pyramid.append(laplacian)
        laplacian_pyramid.append(gaussian_pyramid[-1])

        laplacian_pyramids.append(laplacian_pyramid)

    # Build Gaussian pyramids for masks
    mask_pyramids = []
    for mask in masks:
        mask_float = mask.astype(np.float32) / 255.0
        if len(mask_float.shape) == 2:
            mask_float = cv2.cvtColor(mask_float, cv2.COLOR_GRAY2BGR)

        gaussian_pyramid = [mask_float]
        for i in range(num_bands - 1):
            mask_float = cv2.pyrDown(gaussian_pyramid[-1])
            gaussian_pyramid.append(mask_float)

        mask_pyramids.append(gaussian_pyramid)

    # Blend pyramids
    blended_pyramid = []
    for level in range(num_bands):
        blended_level = np.zeros_like(laplacian_pyramids[0][level])
        for i in range(len(images)):
            blended_level += laplacian_pyramids[i][level] * mask_pyramids[i][level]
        blended_pyramid.append(blended_level)

    # Reconstruct image
    result = blended_pyramid[-1]
    for i in range(num_bands - 2, -1, -1):
        size = (blended_pyramid[i].shape[1], blended_pyramid[i].shape[0])
        result = cv2.pyrUp(result, dstsize=size)
        result += blended_pyramid[i]

    return np.clip(result, 0, 255).astype(np.uint8)


def apply_perspective_transform(
    image: np.ndarray,
    src_points: np.ndarray,
    dst_points: np.ndarray,
    output_size: Tuple[int, int]
) -> np.ndarray:
    """
    Apply perspective transformation to image.

    Args:
        image: Input image
        src_points: Source points (4x2 array)
        dst_points: Destination points (4x2 array)
        output_size: Output image size (width, height)

    Returns:
        Transformed image
    """
    M = cv2.getPerspectiveTransform(
        src_points.astype(np.float32),
        dst_points.astype(np.float32)
    )

    warped = cv2.warpPerspective(
        image,
        M,
        output_size,
        flags=cv2.INTER_LINEAR
    )

    return warped
