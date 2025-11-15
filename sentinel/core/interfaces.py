"""
Abstract base interfaces for SENTINEL modules.

Defines contracts that all modules must implement.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import numpy as np

from sentinel.core.data_models import (
    CameraBundle,
    BEVOutput,
    SegmentationOutput,
    DetectionOutput,
    DMSOutput,
    RiskOutput,
    AlertOutput,
    Scenario
)


class ICameraManager(ABC):
    """Interface for camera management module."""

    @abstractmethod
    def start(self) -> None:
        """Start camera capture."""
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop camera capture."""
        pass

    @abstractmethod
    def get_frame_bundle(self) -> Optional[CameraBundle]:
        """
        Get synchronized frame bundle from all cameras.

        Returns:
            CameraBundle with synchronized frames or None if not available
        """
        pass

    @abstractmethod
    def is_healthy(self) -> bool:
        """
        Check if camera system is operating correctly.

        Returns:
            True if all cameras are operational
        """
        pass

    @abstractmethod
    def get_camera_info(self, camera_id: int) -> Dict:
        """
        Get information about a specific camera.

        Args:
            camera_id: Camera identifier

        Returns:
            Dictionary with camera information
        """
        pass


class IBEVGenerator(ABC):
    """Interface for Bird's Eye View generation module."""

    @abstractmethod
    def generate(self, frames: List[np.ndarray]) -> BEVOutput:
        """
        Generate BEV from external camera frames.

        Args:
            frames: List of camera frames [front_left, front_right]

        Returns:
            BEVOutput with stitched top-down view
        """
        pass

    @abstractmethod
    def load_calibration(self, calibration_files: List[str]) -> None:
        """
        Load camera calibration parameters.

        Args:
            calibration_files: Paths to calibration YAML files
        """
        pass

    @abstractmethod
    def update_homography(self, camera_id: int, homography: np.ndarray) -> None:
        """
        Update homography matrix for a camera.

        Args:
            camera_id: Camera identifier
            homography: 3x3 homography matrix
        """
        pass


class ISemanticSegmentor(ABC):
    """Interface for semantic segmentation module."""

    @abstractmethod
    def segment(self, bev_image: np.ndarray) -> SegmentationOutput:
        """
        Perform semantic segmentation on BEV image.

        Args:
            bev_image: BEV image (640, 640, 3)

        Returns:
            SegmentationOutput with class map and confidences
        """
        pass

    @abstractmethod
    def load_model(self, model_path: str) -> None:
        """
        Load segmentation model.

        Args:
            model_path: Path to model weights
        """
        pass

    @abstractmethod
    def set_inference_params(self, **kwargs) -> None:
        """
        Set inference parameters.

        Args:
            **kwargs: Inference parameters (device, precision, etc.)
        """
        pass


class IObjectDetector(ABC):
    """Interface for multi-view object detection module."""

    @abstractmethod
    def detect(self, frames: Dict[int, np.ndarray]) -> DetectionOutput:
        """
        Detect objects in multi-view camera frames.

        Args:
            frames: Dictionary of camera_id -> frame

        Returns:
            DetectionOutput with 2D and 3D detections
        """
        pass

    @abstractmethod
    def load_model(self, model_path: str) -> None:
        """
        Load detection model.

        Args:
            model_path: Path to model weights
        """
        pass

    @abstractmethod
    def update_tracker(self, detections_3d: List) -> List:
        """
        Update object tracker with new detections.

        Args:
            detections_3d: List of 3D detections

        Returns:
            Updated detections with track IDs
        """
        pass


class IDMS(ABC):
    """Interface for Driver Monitoring System module."""

    @abstractmethod
    def analyze(self, frame: np.ndarray) -> DMSOutput:
        """
        Analyze driver state from interior camera frame.

        Args:
            frame: Interior camera frame (H, W, 3)

        Returns:
            DMSOutput with complete driver state
        """
        pass

    @abstractmethod
    def load_models(self, model_configs: Dict[str, str]) -> None:
        """
        Load DMS models.

        Args:
            model_configs: Dictionary of model_name -> path
        """
        pass

    @abstractmethod
    def calibrate_gaze(self, calibration_points: List) -> None:
        """
        Calibrate gaze estimation for specific driver.

        Args:
            calibration_points: List of calibration points
        """
        pass


class IContextualIntelligence(ABC):
    """Interface for contextual intelligence engine."""

    @abstractmethod
    def assess(
        self,
        detections: DetectionOutput,
        driver_state: DMSOutput,
        bev_seg: SegmentationOutput
    ) -> RiskOutput:
        """
        Assess contextual risks.

        Args:
            detections: Object detections
            driver_state: Driver monitoring output
            bev_seg: BEV segmentation output

        Returns:
            RiskOutput with risk assessment
        """
        pass

    @abstractmethod
    def predict_trajectory(
        self,
        detection: any,
        horizon: float = 3.0
    ) -> List:
        """
        Predict object trajectory.

        Args:
            detection: Object detection
            horizon: Prediction horizon in seconds

        Returns:
            List of predicted positions
        """
        pass

    @abstractmethod
    def build_scene_graph(
        self,
        detections: List,
        segmentation: np.ndarray
    ) -> any:
        """
        Build spatial scene graph.

        Args:
            detections: List of detections
            segmentation: Segmentation map

        Returns:
            SceneGraph object
        """
        pass


class IAlertSystem(ABC):
    """Interface for alert and action system."""

    @abstractmethod
    def process(self, risks: RiskOutput, driver: DMSOutput) -> AlertOutput:
        """
        Process risks and generate alerts.

        Args:
            risks: Risk assessment
            driver: Driver state

        Returns:
            AlertOutput with generated alerts
        """
        pass

    @abstractmethod
    def dispatch_alert(self, alert: any) -> None:
        """
        Dispatch alert through configured modalities.

        Args:
            alert: Alert to dispatch
        """
        pass

    @abstractmethod
    def suppress_alert(self, hazard_id: int, duration: float) -> None:
        """
        Suppress alerts for a specific hazard.

        Args:
            hazard_id: Hazard object ID
            duration: Suppression duration in seconds
        """
        pass


class IScenarioRecorder(ABC):
    """Interface for scenario recording module."""

    @abstractmethod
    def start_recording(self, trigger: str) -> str:
        """
        Start recording a scenario.

        Args:
            trigger: Trigger reason for recording

        Returns:
            Scenario ID
        """
        pass

    @abstractmethod
    def stop_recording(self, scenario_id: str) -> None:
        """
        Stop recording a scenario.

        Args:
            scenario_id: Scenario identifier
        """
        pass

    @abstractmethod
    def save_frame(self, scenario_id: str, frame_data: Dict) -> None:
        """
        Save frame data to scenario.

        Args:
            scenario_id: Scenario identifier
            frame_data: Frame data dictionary
        """
        pass

    @abstractmethod
    def export_scenario(self, scenario_id: str, format: str = "json") -> str:
        """
        Export scenario to file.

        Args:
            scenario_id: Scenario identifier
            format: Export format

        Returns:
            Path to exported file
        """
        pass


class IVisualization(ABC):
    """Interface for visualization module."""

    @abstractmethod
    def start(self, host: str = "localhost", port: int = 8000) -> None:
        """
        Start visualization server.

        Args:
            host: Server host
            port: Server port
        """
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop visualization server."""
        pass

    @abstractmethod
    def update_data(self, data: Dict) -> None:
        """
        Update visualization with new data.

        Args:
            data: Data dictionary to visualize
        """
        pass

    @abstractmethod
    def get_metrics(self) -> Dict:
        """
        Get current performance metrics.

        Returns:
            Dictionary of metrics
        """
        pass
