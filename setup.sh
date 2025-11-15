#!/bin/bash
# SENTINEL System Setup Script
# Automates installation and configuration

set -e

echo "=========================================="
echo "  SENTINEL System Setup"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.10"

if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"; then
    echo -e "${RED}Error: Python 3.10+ is required. Found: $PYTHON_VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python $PYTHON_VERSION${NC}"

# Check for CUDA/GPU
echo ""
echo "Checking for NVIDIA GPU..."
if command -v nvidia-smi &> /dev/null; then
    nvidia-smi --query-gpu=name --format=csv,noheader
    echo -e "${GREEN}✓ NVIDIA GPU detected${NC}"
else
    echo -e "${YELLOW}⚠ NVIDIA GPU not detected. CPU-only mode will be used.${NC}"
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt

echo -e "${GREEN}✓ Dependencies installed${NC}"

# Create necessary directories
echo ""
echo "Creating directory structure..."
mkdir -p sentinel/{logs,models,scenarios,sounds}
mkdir -p sentinel/tests/{unit,integration,performance}
mkdir -p sentinel/configs/{calibration,models}
echo -e "${GREEN}✓ Directories created${NC}"

# Download models (placeholder)
echo ""
echo "Model download..."
echo -e "${YELLOW}Note: Model files need to be downloaded separately${NC}"
echo "Run: python sentinel/scripts/download_models.py (when available)"

# Test installation
echo ""
echo "Testing installation..."
if python3 -c "import sentinel; print('SENTINEL version:', sentinel.__version__)"; then
    echo -e "${GREEN}✓ Installation test passed${NC}"
else
    echo -e "${RED}✗ Installation test failed${NC}"
    exit 1
fi

echo ""
echo "=========================================="
echo -e "${GREEN}Setup completed successfully!${NC}"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Download model weights: python sentinel/scripts/download_models.py"
echo "3. Calibrate cameras: python sentinel/scripts/calibrate.py --cameras 3"
echo "4. Run the system: python main.py --config sentinel/configs/default.yaml"
echo ""
echo "For more information, see README.md"
echo ""
