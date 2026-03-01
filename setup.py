from setuptools import setup, find_packages

setup(
    name="ai-test-automation",
    version="1.0.0",
    description="AI-Powered Test Automation Framework with Self-Healing Capabilities",
    author="AI Test Automation Team",
    author_email="team@aitestautomation.com",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "selenium>=4.0.0",
        "opencv-python>=4.5.0",
        "tensorflow>=2.9.0",
        "torch>=1.10.0",
        "numpy>=1.21.0",
        "pandas>=1.3.0",
        "scikit-learn>=1.0.0",
        "pillow>=8.3.0",
        "requests>=2.26.0",
        "pytest>=7.0.0",
        "pytest-xdist>=2.5.0",
        "pyyaml>=5.4.0",
    ],
    entry_points={
        "console_scripts": [
            "ai-test-automation=src.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Testing",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
)
