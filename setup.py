#!/usr/bin/env python3
"""
Setup script for AI Agricultural Drone System
"""

from setuptools import setup, find_packages

setup(
    name="drone-agri-project",
    version="1.0.0",
    description="AI-Powered Drone for Precision Agriculture",
    author="Drone Agriculture Team",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.21.0",
        "flask>=2.0.0",
        "Pillow>=8.0.0",
    ],
    extras_require={
        "full": [
            "opencv-python>=4.5.0",
            "tensorflow>=2.8.0",
            "matplotlib>=3.4.0",
            "plotly>=5.0.0",
            "dronekit>=2.9.2",
            "scikit-learn>=1.0.0",
            "pandas>=1.3.0",
        ],
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=2.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "drone-agri=main:run_complete_demo",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Image Processing",
    ],
)
