"""
Data models and structures for SENTINEL system.

Defines all data types used for inter-module communication.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
import numpy as np
from datetime import datetime


# ======================== Enums ========================

class AlertUrgency(Enum):
    """Alert urgency levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlertModality(Enum):
    """Alert output modalities."""
    VISUAL = "visual"
    VISUAL_FLASH = "visual_flash"
    VISUAL_HUD = "visual_hud"
    VISUAL_SUBTLE = "visual_subtle"
    AUDIO_BEEP = "audio_beep"
    AUDIO_ALARM = "audio_alarm"
    HAPTIC_PULSE = "haptic_pulse"


class DistractionType(Enum):
    """Types of driver distraction."""
    NONE = "none"
    ATTENTION_ROAD = "attention_road"
    PHONE_USAGE = "phone"
    TALKING_PASSENGER = "passenger"
    ADJUSTING_CONTROLS = "controls"
    EYES_CLOSED = "eyes_closed"


class AttentionZone(Enum):
    """Spatial attention zones around vehicle."""
    FRONT = "front"
    FRONT_LEFT = "front_left"
    LEFT = "left"
    REAR_LEFT = "rear_left"
    REAR = "rear"
    REAR_RIGHT = "rear_right"
    RIGHT = "right"
    FRONT_RIGHT = "front_right"


class ObjectClass(Enum):
    """Detected object classes."""
    VEHICLE = "vehicle"
    PEDESTRIAN = "pedestrian"
    CYCLIST = "cyclist"
    TRAFFIC_SIGN = "traffic_sign"
    TRAFFIC_LIGHT = "traffic_light"
    OBSTACLE = "obstacle"


class SegmentationClass(Enum):
    """BEV segmentation classes."""
    BACKGROUND = 0
    ROAD = 1
    LANE_MARKING = 2
    VEHICLE = 3
    PEDESTRIAN = 4
    CYCLIST = 5
    OBSTACLE = 6
    PARKING_SPACE = 7
    CURB = 8


# ======================== Camera Data ========================

@dataclass
class CameraBundle:
    """Bundle of synchronized camera frames."""
    timestamp: float
    interior: np.ndarray  # Shape: (H, W, 3)
    front_left: np.ndarray  # Shape: (H, W, 3)
    front_right: np.ndarray  # Shape: (H, W, 3)
    frame_id: int = 0


# ======================== BEV Data ========================

@dataclass
class BEVOutput:
    """Bird's Eye View generation output."""
    timestamp: float
    image: np.ndarray  # Shape: (640, 640, 3)
    mask: np.ndarray  # Shape: (640, 640), bool - valid regions


# ======================== Segmentation Data ========================

@dataclass
class SegmentationOutput:
    """Semantic segmentation output."""
    timestamp: float
    class_map: np.ndarray  # Shape: (640, 640), dtype=int8
    confidence: np.ndarray  # Shape: (640, 640), dtype=float32


# ======================== Detection Data ========================

@dataclass
class Detection2D:
    """2D bounding box detection in image space."""
    bbox: Tuple[float, float, float, float]  # (x1, y1, x2, y2)
    class_name: str
    confidence: float
    camera_id: int


@dataclass
class Detection3D:
    """3D object detection in vehicle coordinate frame."""
    bbox_3d: Tuple[float, float, float, float, float, float, float]  # (x, y, z, w, h, l, θ)
    class_name: str
    confidence: float
    velocity: Tuple[float, float, float]  # (vx, vy, vz)
    track_id: int
    position: Tuple[float, float, float]  # Center position (x, y, z)


@dataclass
class DetectionOutput:
    """Multi-view detection output."""
    timestamp: float
    detections_2d: Dict[int, List[Detection2D]]  # camera_id -> detections
    detections_3d: List[Detection3D]


# ======================== Driver Monitoring Data ========================

@dataclass
class HeadPose:
    """Head pose estimation."""
    roll: float  # degrees
    pitch: float  # degrees
    yaw: float  # degrees


@dataclass
class GazeEstimation:
    """Gaze direction estimation."""
    pitch: float  # degrees
    yaw: float  # degrees
    attention_zone: AttentionZone


@dataclass
class EyeState:
    """Eye state metrics."""
    left_ear: float  # Eye Aspect Ratio
    right_ear: float
    perclos: float  # Percentage Eye Closure (0-1)


@dataclass
class DrowsinessState:
    """Drowsiness detection state."""
    score: float  # 0-1
    yawn_detected: bool
    micro_sleep: bool
    head_nod: bool


@dataclass
class DistractionState:
    """Distraction detection state."""
    type: DistractionType
    confidence: float
    duration: float  # seconds


@dataclass
class DriverState:
    """Complete driver monitoring state."""
    timestamp: float
    face_detected: bool
    landmarks: Optional[np.ndarray]  # Shape: (68, 2) or (478, 2)
    head_pose: Optional[HeadPose]
    gaze: Optional[GazeEstimation]
    eye_state: Optional[EyeState]
    drowsiness: Optional[DrowsinessState]
    distraction: Optional[DistractionState]
    readiness_score: float  # 0-100


@dataclass
class DMSOutput:
    """Driver Monitoring System output."""
    timestamp: float
    driver_state: DriverState


# ======================== Risk Assessment Data ========================

@dataclass
class Hazard:
    """Identified hazard in the environment."""
    object_id: int
    type: str
    position: Tuple[float, float, float]
    velocity: Tuple[float, float, float]
    trajectory: List[Tuple[float, float, float]]  # Predicted path
    ttc: float  # Time to collision
    zone: AttentionZone
    base_risk: float  # 0-1


@dataclass
class Risk:
    """Contextual risk assessment."""
    hazard: Hazard
    contextual_score: float  # 0-1
    driver_aware: bool
    urgency: AlertUrgency
    intervention_needed: bool


@dataclass
class AttentionMap:
    """Driver attention mapping."""
    attended_zones: List[AttentionZone]
    gaze_vector: Tuple[float, float, float]
    confidence: float


@dataclass
class SceneGraph:
    """Spatial scene representation."""
    objects: List[Detection3D]
    relationships: Dict[int, List[int]]  # object_id -> related object_ids
    timestamp: float


@dataclass
class RiskAssessment:
    """Complete risk assessment output."""
    timestamp: float
    scene_graph: SceneGraph
    hazards: List[Hazard]
    attention_map: AttentionMap
    top_risks: List[Risk]


@dataclass
class RiskOutput:
    """Risk assessment module output."""
    timestamp: float
    assessment: RiskAssessment


# ======================== Alert Data ========================

@dataclass
class Alert:
    """Generated alert."""
    timestamp: float
    urgency: AlertUrgency
    modalities: List[AlertModality]
    message: str
    hazard_id: int
    dismissed: bool = False


@dataclass
class AlertOutput:
    """Alert system output."""
    timestamp: float
    alerts: List[Alert]


# ======================== Recording Data ========================

@dataclass
class ScenarioMetadata:
    """Metadata for recorded scenario."""
    timestamp: datetime
    duration: float
    trigger: str
    location: Optional[str] = None
    scenario_id: str = ""


@dataclass
class Scenario:
    """Complete recorded scenario."""
    metadata: ScenarioMetadata
    frames: Dict[str, List[np.ndarray]]  # camera_name -> frames
    annotations: Dict[str, any]  # detections, risks, alerts, etc.


# ======================== Performance Metrics ========================

@dataclass
class PerformanceMetrics:
    """System performance metrics."""
    timestamp: float
    fps: float
    latency_ms: Dict[str, float]  # module_name -> latency
    cpu_usage: float
    gpu_usage: float
    gpu_memory_mb: float
    ram_usage_mb: float


# ======================== Calibration Data ========================

@dataclass
class CameraIntrinsics:
    """Camera intrinsic parameters."""
    fx: float
    fy: float
    cx: float
    cy: float
    distortion: List[float]  # [k1, k2, p1, p2, k3]


@dataclass
class CameraExtrinsics:
    """Camera extrinsic parameters."""
    translation: Tuple[float, float, float]  # meters
    rotation: Tuple[float, float, float]  # radians (roll, pitch, yaw)


@dataclass
class CameraCalibration:
    """Complete camera calibration."""
    camera_id: int
    camera_name: str
    intrinsics: CameraIntrinsics
    extrinsics: CameraExtrinsics
    homography: Optional[np.ndarray] = None  # 3x3 matrix for BEV
    resolution: Tuple[int, int] = (1280, 720)


# ======================== Helper Functions ========================

def attention_zone_from_angles(yaw: float, pitch: float) -> AttentionZone:
    """
    Determine attention zone from gaze angles.

    Args:
        yaw: Yaw angle in degrees (left negative, right positive)
        pitch: Pitch angle in degrees (down negative, up positive)

    Returns:
        Corresponding attention zone
    """
    # Normalize yaw to [-180, 180]
    yaw = ((yaw + 180) % 360) - 180

    if -30 <= yaw <= 30:
        return AttentionZone.FRONT
    elif 30 < yaw <= 75:
        return AttentionZone.FRONT_RIGHT
    elif 75 < yaw <= 105:
        return AttentionZone.RIGHT
    elif 105 < yaw <= 150:
        return AttentionZone.REAR_RIGHT
    elif yaw > 150 or yaw < -150:
        return AttentionZone.REAR
    elif -150 <= yaw < -105:
        return AttentionZone.REAR_LEFT
    elif -105 <= yaw < -75:
        return AttentionZone.LEFT
    else:  # -75 <= yaw < -30
        return AttentionZone.FRONT_LEFT


def calculate_ttc(
    position: Tuple[float, float, float],
    velocity: Tuple[float, float, float],
    vehicle_velocity: Tuple[float, float, float] = (0, 0, 0),
    safety_margin: float = 1.5
) -> float:
    """
    Calculate Time To Collision.

    Args:
        position: Object position (x, y, z)
        velocity: Object velocity (vx, vy, vz)
        vehicle_velocity: Ego vehicle velocity (vx, vy, vz)
        safety_margin: Safety margin in meters

    Returns:
        TTC in seconds (inf if no collision)
    """
    # Relative velocity
    rel_vel = np.array(velocity) - np.array(vehicle_velocity)
    pos = np.array(position)

    # Distance
    distance = np.linalg.norm(pos) - safety_margin

    if distance <= 0:
        return 0.0

    # Closing speed (negative if approaching)
    closing_speed = -np.dot(pos, rel_vel) / np.linalg.norm(pos)

    if closing_speed <= 0:
        return float('inf')

    return distance / closing_speed
