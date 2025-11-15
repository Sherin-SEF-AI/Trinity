#!/usr/bin/env python3
"""
SENTINEL - Smart Environment & Driver Intelligence System
Main entry point for the system.

Usage:
    python main.py --config sentinel/configs/default.yaml
    python main.py --config sentinel/configs/default.yaml --mock  # Use mock cameras
    python main.py --help
"""

import argparse
import signal
import sys
from pathlib import Path

# Add sentinel to path
sys.path.insert(0, str(Path(__file__).parent))

from sentinel.core.config import init_config, get_config
from sentinel.core.logger import setup_logging, get_logger
from sentinel import __version__


class SentinelSystem:
    """Main SENTINEL system coordinator."""

    def __init__(self, config_path: str):
        """
        Initialize SENTINEL system.

        Args:
            config_path: Path to configuration file
        """
        # Initialize configuration
        self.config = init_config(config_path)

        # Setup logging
        setup_logging(
            log_dir=self.config.get("system.log_dir", "sentinel/logs"),
            log_level=self.config.get("system.log_level", "INFO"),
            console_output=self.config.get("system.enable_console_logging", True),
            file_output=self.config.get("system.enable_file_logging", True)
        )

        self.logger = get_logger(__name__)
        self.logger.info(f"SENTINEL v{__version__} initializing...")

        # Module instances
        self.camera_manager = None
        self.bev_generator = None
        self.segmentor = None
        self.detector = None
        self.dms = None
        self.intelligence = None
        self.alert_system = None
        self.recorder = None
        self.visualizer = None

        # System state
        self.running = False

    def initialize_modules(self):
        """Initialize all system modules."""
        self.logger.info("Initializing modules...")

        try:
            # TODO: Initialize modules when implementations are ready
            # self.camera_manager = CameraManager(self.config)
            # self.bev_generator = BEVGenerator(self.config)
            # self.segmentor = SemanticSegmentor(self.config)
            # self.detector = ObjectDetector(self.config)
            # self.dms = DriverMonitoringSystem(self.config)
            # self.intelligence = ContextualIntelligence(self.config)
            # self.alert_system = AlertSystem(self.config)
            # self.recorder = ScenarioRecorder(self.config)
            # self.visualizer = Visualization(self.config)

            self.logger.info("All modules initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize modules: {e}")
            raise

    def start(self):
        """Start the SENTINEL system."""
        self.logger.info("Starting SENTINEL system...")

        try:
            # Initialize all modules
            self.initialize_modules()

            # Start modules that need startup
            # if self.camera_manager:
            #     self.camera_manager.start()
            # if self.visualizer:
            #     self.visualizer.start()

            self.running = True
            self.logger.info("SENTINEL system started successfully")

            # Main processing loop
            self.run_main_loop()

        except KeyboardInterrupt:
            self.logger.info("Received interrupt signal, shutting down...")
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}", exc_info=True)
        finally:
            self.stop()

    def run_main_loop(self):
        """Main processing loop."""
        self.logger.info("Entering main processing loop...")

        frame_count = 0

        while self.running:
            try:
                # TODO: Implement main processing pipeline
                # 1. Get synchronized camera frames
                # frame_bundle = self.camera_manager.get_frame_bundle()

                # 2. Generate BEV
                # bev_output = self.bev_generator.generate([frame_bundle.front_left, frame_bundle.front_right])

                # 3. Semantic segmentation
                # seg_output = self.segmentor.segment(bev_output.image)

                # 4. Object detection
                # det_output = self.detector.detect({1: frame_bundle.front_left, 2: frame_bundle.front_right})

                # 5. Driver monitoring
                # dms_output = self.dms.analyze(frame_bundle.interior)

                # 6. Contextual intelligence & risk assessment
                # risk_output = self.intelligence.assess(det_output, dms_output, seg_output)

                # 7. Alert generation
                # alert_output = self.alert_system.process(risk_output, dms_output)

                # 8. Recording (if triggered)
                # if self.recorder and self.should_record(risk_output, alert_output):
                #     self.recorder.save_frame(...)

                # 9. Visualization update
                # if self.visualizer:
                #     self.visualizer.update_data({...})

                frame_count += 1

                # Placeholder for development
                import time
                time.sleep(0.033)  # ~30 FPS

                if frame_count % 100 == 0:
                    self.logger.info(f"Processed {frame_count} frames")

            except KeyboardInterrupt:
                raise
            except Exception as e:
                self.logger.error(f"Error processing frame {frame_count}: {e}", exc_info=True)
                continue

    def stop(self):
        """Stop the SENTINEL system."""
        self.logger.info("Stopping SENTINEL system...")

        self.running = False

        try:
            # Stop modules in reverse order
            # if self.visualizer:
            #     self.visualizer.stop()
            # if self.camera_manager:
            #     self.camera_manager.stop()

            self.logger.info("SENTINEL system stopped")

        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}", exc_info=True)

    def should_record(self, risk_output, alert_output) -> bool:
        """
        Determine if current scenario should be recorded.

        Args:
            risk_output: Risk assessment output
            alert_output: Alert output

        Returns:
            True if recording should be triggered
        """
        # TODO: Implement recording trigger logic
        return False


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="SENTINEL - Smart Environment & Driver Intelligence System",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        "--config",
        type=str,
        default="sentinel/configs/default.yaml",
        help="Path to configuration file (default: sentinel/configs/default.yaml)"
    )

    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use mock cameras for testing"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"SENTINEL v{__version__}"
    )

    parser.add_argument(
        "--log-level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Override log level from config"
    )

    return parser.parse_args()


def setup_signal_handlers(system: SentinelSystem):
    """Setup signal handlers for graceful shutdown."""

    def signal_handler(sig, frame):
        system.logger.info(f"Received signal {sig}")
        system.running = False

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)


def main():
    """Main entry point."""
    # Parse arguments
    args = parse_arguments()

    # Check if config file exists
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: Configuration file not found: {args.config}")
        print("Please create a configuration file or use the default path.")
        sys.exit(1)

    try:
        # Create SENTINEL system
        system = SentinelSystem(str(config_path))

        # Override config with command line args
        if args.mock:
            system.config.set("testing.mock_cameras", True)

        if args.log_level:
            system.config.set("system.log_level", args.log_level)

        # Setup signal handlers
        setup_signal_handlers(system)

        # Start system
        system.start()

    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
