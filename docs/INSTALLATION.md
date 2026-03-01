# Installation Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- ChromeDriver or appropriate WebDriver for your browser
- Virtual environment manager (recommended)

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/ai-test-automation.git
cd ai-test-automation
```

### 2. Create Virtual Environment

```bash
# Using venv
python -m venv venv

# Or using conda
conda create -n ai-test-automation python=3.10
conda activate ai-test-automation
```

Activate the virtual environment:

```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up WebDriver

The framework uses `webdriver-manager` for automatic driver management. However, you can also:

#### Option A: Use webdriver-manager (Recommended)
```bash
# Automatically downloads the correct chromedriver
pip install webdriver-manager
```

#### Option B: Manual Setup
1. Download ChromeDriver from: https://chromedriver.chromium.org/
2. Add to PATH or specify path in configuration

### 5. Verify Installation

```bash
python -c "from src import AITestDriver; print('Installation successful!')"
```

## Configuration

### 1. Environment Setup

Create a `.env` file in the project root:

```
ENVIRONMENT=dev
BROWSER=chrome
HEADLESS=false
BASE_URL=http://localhost:3000
```

### 2. Configure Settings

Edit `config/settings.yaml` for global settings:

```yaml
browser: chrome
headless: false
timeout: 10
screenshot_dir: ./screenshots
```

### 3. Configure Environments

Edit `config/environments.yaml` for environment-specific settings:

```yaml
dev:
  base_url: "http://localhost:3000"
  username: "dev_user"
  password: "dev_password"
```

## Running the Tests

### Run all tests
```bash
pytest tests/
```

### Run specific test file
```bash
pytest tests/test_self_healing.py -v
```

### Run with coverage
```bash
pip install pytest-cov
pytest tests/ --cov=src --cov-report=html
```

## Troubleshooting

### WebDriver Issues
```bash
# Clear webdriver cache
rm -rf ~/.wdm/  # macOS/Linux
rmdir %USERPROFILE%\.wdm /s  # Windows
```

### Import Errors
```bash
# Reinstall package in development mode
pip install -e .
```

### Dependency Conflicts
```bash
# Create fresh environment
python -m venv venv --clear
pip install -r requirements.txt
```

## Development Setup

### Install Development Dependencies

```bash
pip install pytest pytest-xdist pytest-cov flake8 black
```

### Code Style

```bash
# Format code
black src/ tests/

# Check linting
flake8 src/ tests/
```

## Docker Setup (Optional)

Build and run the framework in Docker:

```bash
docker build -t ai-test-automation .
docker run -it ai-test-automation pytest tests/
```

## Next Steps

1. Check [QUICKSTART.md](QUICKSTART.md) for quick examples
2. Read [API.md](API.md) for detailed API documentation
3. Explore example tests in `tests/` directory
