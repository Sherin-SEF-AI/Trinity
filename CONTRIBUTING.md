# Contributing to SENTINEL

Thank you for your interest in contributing to SENTINEL! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Setup](#development-setup)
4. [Coding Standards](#coding-standards)
5. [Testing Guidelines](#testing-guidelines)
6. [Commit Guidelines](#commit-guidelines)
7. [Pull Request Process](#pull-request-process)
8. [Module Implementation Guide](#module-implementation-guide)

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other contributors

## Getting Started

1. **Fork the Repository**
   ```bash
   # Fork via GitHub UI, then clone your fork
   git clone https://github.com/YOUR_USERNAME/Trinity.git
   cd Trinity
   ```

2. **Set Up Development Environment**
   ```bash
   # Run setup script
   ./setup.sh

   # Activate virtual environment
   source venv/bin/activate
   ```

3. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/bug-description
   ```

## Development Setup

### Prerequisites

- Python 3.10+
- NVIDIA GPU with CUDA 11.8+ (recommended)
- 16GB+ RAM
- Ubuntu 20.04/22.04 or Windows 11

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install black flake8 mypy pytest-cov

# Verify installation
python -c "import sentinel; print(sentinel.__version__)"
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test category
pytest -m unit
pytest -m integration
pytest -m performance

# Run with coverage
pytest --cov=sentinel --cov-report=html
```

## Coding Standards

### Python Style Guide

We follow PEP 8 with some modifications:

- **Line Length:** 100 characters (not 79)
- **Imports:** Group in order: standard library, third-party, local
- **Type Hints:** Required for all function signatures
- **Docstrings:** Google style docstrings required

### Code Formatting

```bash
# Format code with black
black sentinel/

# Check linting
flake8 sentinel/

# Type checking
mypy sentinel/
```

### Example Function

```python
def calculate_risk_score(
    hazard: Hazard,
    driver_state: DriverState,
    awareness_penalty: float = 2.0
) -> float:
    """
    Calculate contextual risk score for a hazard.

    Args:
        hazard: Identified hazard object
        driver_state: Current driver state
        awareness_penalty: Penalty multiplier if driver not aware

    Returns:
        Risk score between 0 and 1

    Raises:
        ValueError: If hazard or driver_state is invalid
    """
    if hazard.base_risk < 0 or hazard.base_risk > 1:
        raise ValueError("Base risk must be between 0 and 1")

    # Implementation
    aware = driver_state.gaze.attention_zone == hazard.zone
    penalty = 1.0 if aware else awareness_penalty

    return min(hazard.base_risk * penalty, 1.0)
```

## Testing Guidelines

### Test Structure

```python
# sentinel/tests/unit/test_module.py
import pytest
from sentinel.modules.module import Module

class TestModule:
    """Test suite for Module."""

    def setup_method(self):
        """Set up test fixtures."""
        self.module = Module()

    def test_basic_functionality(self):
        """Test basic module functionality."""
        result = self.module.process(input_data)
        assert result is not None

    def test_edge_case(self):
        """Test edge case handling."""
        with pytest.raises(ValueError):
            self.module.process(invalid_data)

    @pytest.mark.performance
    def test_performance(self):
        """Test performance requirements."""
        import time
        start = time.time()
        self.module.process(test_data)
        latency = (time.time() - start) * 1000
        assert latency < 20.0  # ms
```

### Test Coverage

- **Minimum Coverage:** 70% overall
- **Critical Modules:** 90%+ coverage required
  - Core infrastructure
  - Risk assessment
  - Alert generation

### Test Categories

Use pytest markers:

```python
@pytest.mark.unit          # Fast, isolated tests
@pytest.mark.integration   # Multi-module tests
@pytest.mark.performance   # Performance benchmarks
@pytest.mark.gpu          # Requires GPU
@pytest.mark.slow         # Long-running tests
```

## Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks
- `perf`: Performance improvements

### Examples

```
feat(dms): Add gaze estimation using L2CS-Net

Implements gaze estimation module using L2CS-Net model.
Includes calibration support and attention zone mapping.

Closes #123
```

```
fix(bev): Correct homography transformation for right camera

The homography matrix had incorrect signs in the rotation
component, causing distorted BEV output for right camera.

Fixes #456
```

## Pull Request Process

### Before Submitting

1. **Update from main**
   ```bash
   git fetch origin
   git rebase origin/main
   ```

2. **Run tests**
   ```bash
   pytest
   black sentinel/
   flake8 sentinel/
   ```

3. **Update documentation**
   - Update README if needed
   - Add docstrings to new functions
   - Update SETUP_STATUS.md if completing modules

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] All tests passing
- [ ] Performance benchmarks run

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No new warnings generated

## Related Issues
Closes #XXX
```

### Review Process

1. At least one maintainer approval required
2. All tests must pass
3. Code coverage must not decrease
4. No merge conflicts

## Module Implementation Guide

### Implementing a New Module

1. **Review the Interface**
   ```python
   # See sentinel/core/interfaces.py
   from sentinel.core.interfaces import IModuleName
   ```

2. **Create Module Structure**
   ```
   sentinel/modules/module_name/
   ├── __init__.py
   ├── module.py          # Main implementation
   ├── models.py          # Model wrappers
   ├── utils.py           # Module-specific utilities
   └── config.py          # Configuration handling
   ```

3. **Implement Interface**
   ```python
   from sentinel.core.interfaces import IModuleName
   from sentinel.core.logger import get_logger

   class ModuleName(IModuleName):
       """Implementation of ModuleName."""

       def __init__(self, config):
           self.config = config
           self.logger = get_logger(__name__)
           self._initialize()

       def _initialize(self):
           """Initialize module resources."""
           self.logger.info("Initializing ModuleName...")
           # Load models, set up resources, etc.

       def required_method(self, input_data):
           """Implement required interface method."""
           # Implementation
   ```

4. **Add Tests**
   ```python
   # sentinel/tests/unit/test_module_name.py
   import pytest
   from sentinel.modules.module_name import ModuleName

   class TestModuleName:
       def test_initialization(self):
           module = ModuleName(config)
           assert module is not None
   ```

5. **Update Configuration**
   ```yaml
   # sentinel/configs/default.yaml
   module_name:
     enabled: true
     parameter1: value1
   ```

6. **Update Main Loop**
   ```python
   # main.py
   from sentinel.modules.module_name import ModuleName

   # In initialize_modules():
   self.module_name = ModuleName(self.config)
   ```

### Performance Optimization

- Use `@profile` decorator for profiling
- Minimize memory allocations in hot paths
- Leverage GPU when possible
- Use appropriate data types (fp16 vs fp32)
- Cache frequently accessed data

### Debugging Tips

```python
# Enable debug logging
import logging
logging.getLogger('sentinel').setLevel(logging.DEBUG)

# Save intermediate outputs
self.config.set('advanced.save_intermediate_outputs', True)

# Enable profiling
self.config.set('advanced.enable_profiling', True)
```

## Questions or Issues?

- **Questions:** Open a GitHub Discussion
- **Bugs:** Open a GitHub Issue
- **Security:** Email maintainers directly

Thank you for contributing to SENTINEL! 🚀
