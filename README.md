# SENTINEL - Smart Environment & Driver Intelligence System

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

## Overview

SENTINEL is a contextual safety intelligence platform for vehicles that combines 360° Bird's Eye View (BEV) perception, multi-camera sensor fusion, and driver monitoring to create a holistic safety system. Unlike traditional ADAS that treats external hazards and driver state separately, SENTINEL correlates environmental threats with driver awareness to provide intelligent, context-aware safety interventions.

## Key Features

- **360° Bird's Eye View Generation**: Unified top-down perspective from multiple cameras
- **Real-time Semantic Segmentation**: 9-class segmentation of driving environment
- **Multi-View Object Detection**: 3D object detection and tracking across camera views
- **Driver Monitoring System**: Gaze estimation, drowsiness detection, and distraction classification
- **Contextual Intelligence**: Correlates environmental hazards with driver attention state
- **Smart Alert System**: Context-aware, multi-modal alerts that adapt to driver state
- **Real-time Dashboard**: Web-based visualization with live metrics and playback

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     SENTINEL SYSTEM                          │
│                                                               │
│  Cameras → Camera Mgmt → [BEV Generation + DMS]             │
│                    ↓            ↓                            │
│              Perception   Driver State                       │
│                    ↓            ↓                            │
│            Contextual Intelligence Engine                    │
│                         ↓                                    │
│                Alert & Action System                         │
│                         ↓                                    │
│            [Dashboard + Recording]                           │
└──────────────────────────────────────────────────────────────┘
```

## Hardware Requirements

### Minimum
- CPU: Intel i5-10400 or AMD Ryzen 5 3600 (6 cores)
- GPU: NVIDIA GTX 1660 Ti (6GB VRAM)
- RAM: 16GB DDR4
- Storage: 256GB SSD + 1TB HDD
- Cameras: 3x USB 3.0 webcams (720p @ 30fps)

### Recommended
- CPU: Intel i7-12700K or AMD Ryzen 7 5800X (8+ cores)
- GPU: NVIDIA RTX 3060 (12GB VRAM)
- RAM: 32GB DDR4
- Storage: 512GB NVMe SSD + 2TB HDD
- Cameras: 3x USB 3.0 webcams (1080p @ 30fps)

## Installation

### 1. Clone Repository
```bash
git clone https://github.com/Sherin-SEF-AI/Trinity.git
cd Trinity
```

### 2. Create Environment
```bash
conda create -n sentinel python=3.10
conda activate sentinel
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Download Models
```bash
python sentinel/scripts/download_models.py
```

### 5. Calibrate Cameras
```bash
python sentinel/scripts/calibrate.py --cameras 3
```

### 6. Run System
```bash
python main.py --config sentinel/configs/default.yaml
```

## Configuration

The system is configured via YAML files in `sentinel/configs/`. Key configuration files:

- `default.yaml`: Main system configuration
- `calibration/*.yaml`: Camera calibration parameters
- `models/*.yaml`: Model-specific configurations

## Module Overview

### 1. Camera Management
- Multi-camera synchronization
- Hardware timestamp alignment
- Auto-reconnection handling

### 2. BEV Generation
- Perspective transformation
- Multi-view stitching
- Dynamic calibration

### 3. Semantic Segmentation
- 9-class BEV segmentation
- Temporal smoothing
- Model hot-swapping

### 4. Multi-View Detection
- 3D bounding box estimation
- Multi-view fusion
- Object tracking (DeepSORT)

### 5. Driver Monitoring System
- Gaze estimation (<5° error)
- Drowsiness detection (PERCLOS)
- Distraction classification

### 6. Contextual Intelligence
- Scene graph generation
- Risk assessment
- Trajectory prediction

### 7. Alert System
- Multi-modal alerts (visual/audio/haptic)
- Adaptive escalation
- Alert suppression

### 8. Data Recording
- Automatic scenario capture
- Frame-by-frame annotation
- Standardized export format

### 9. Visualization Dashboard
- Real-time monitoring
- Performance metrics
- Scenario playback

## Performance Targets

- **Latency**: <100ms end-to-end
- **Throughput**: ≥30 FPS
- **BEV Segmentation**: mIoU ≥75%
- **Gaze Estimation**: <5° error
- **Risk Prediction**: ≥85% accuracy
- **False Alert Rate**: <5%

## Testing

### Run Unit Tests
```bash
pytest sentinel/tests/unit -v
```

### Run Integration Tests
```bash
pytest sentinel/tests/integration -v
```

### Run Performance Tests
```bash
pytest sentinel/tests/performance -v
```

### Coverage Report
```bash
pytest --cov=sentinel --cov-report=html
```

## Docker Deployment

```bash
docker build -t sentinel:latest .
docker run --gpus all -p 8000:8000 sentinel:latest
```

## API Documentation

Once running, access the API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
Trinity/
├── sentinel/               # Core system package
│   ├── core/              # Core infrastructure
│   ├── modules/           # System modules
│   │   ├── camera/       # Camera management
│   │   ├── bev/          # BEV generation
│   │   ├── segmentation/ # Semantic segmentation
│   │   ├── detection/    # Object detection
│   │   ├── dms/          # Driver monitoring
│   │   ├── intelligence/ # Contextual intelligence
│   │   ├── alerts/       # Alert system
│   │   ├── recording/    # Data recording
│   │   └── visualization/# Dashboard
│   ├── utils/            # Shared utilities
│   ├── configs/          # Configuration files
│   ├── models/           # Trained models
│   ├── scripts/          # Utility scripts
│   └── tests/            # Test suites
├── frontend/             # Web dashboard
├── docs/                 # Documentation
├── main.py              # Main entry point
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Contributing

Please read CONTRIBUTING.md for details on our code of conduct and the process for submitting pull requests.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Citation

If you use SENTINEL in your research, please cite:

```bibtex
@software{sentinel2024,
  title={SENTINEL: Smart Environment & Driver Intelligence System},
  author={Sherin-SEF-AI},
  year={2024},
  url={https://github.com/Sherin-SEF-AI/Trinity}
}
```

## Acknowledgments

- Based on state-of-the-art research in autonomous driving and driver monitoring
- Leverages open-source models from Ultralytics, MediaPipe, and others
- Inspired by safety-critical automotive systems

## Contact

For questions and support, please open an issue on GitHub or contact the maintainers.

---

**⚠️ Safety Notice**: This system is for research and development purposes. Do not rely on it as the sole safety system in a vehicle. Always maintain full attention while driving.
