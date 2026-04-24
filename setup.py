"""
Setup configuration for guardprint package.
Compatible with both modern pyproject.toml and legacy setuptools.
"""

from setuptools import setup, find_packages
import os

# Read long description from README
here = os.path.abspath(os.path.dirname(__file__))
try:
    with open(os.path.join(here, "README.md"), "r", encoding="utf-8") as f:
        long_description = f.read()
except FileNotFoundError:
    long_description = "Smart Debug Print & Variable Inspector for Python"

# Read version from __init__.py
version = "1.0.0"
try:
    init_path = os.path.join(here, "guardprint", "__init__.py")
    with open(init_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("__version__"):
                version = line.split('"')[1]
                break
except FileNotFoundError:
    pass

setup(
    name="guardprint",
    version=version,
    author="Soumyapriya Goswami",
    author_email="soumyapriya.goswami.it2023@kgec.ac.in",
    maintainer="Soumyapriya Goswami",
    maintainer_email="soumyapriya.goswami.it2023@kgec.ac.in",
    description="Smart Debug Print & Variable Inspector - Drop-in replacement for print() with automatic context and change tracking",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/soumyapriyagoswami/guardprint.git",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/guardprint/issues",
        "Documentation": "https://guardprint.readthedocs.io",
        "Source Code": "https://github.com/yourusername/guardprint",
        "Changelog": "https://github.com/yourusername/guardprint/blob/main/CHANGELOG.md",
    },
    packages=find_packages(exclude=["tests", "tests.*", "examples", "docs"]),
    include_package_data=True,
    python_requires=">=3.6",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Debuggers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Monitoring",
    ],
    keywords=[
        "debug",
        "print",
        "debugging",
        "output",
        "inspect",
        "variable",
        "context",
        "pretty-print",
        "change-tracking",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "isort>=5.0",
            "flake8>=6.0",
            "mypy>=1.0",
        ],
        "docs": [
            "sphinx>=5.0",
            "sphinx-rtd-theme>=1.0",
        ],
    },
    zip_safe=False,
    entry_points={
        "console_scripts": [
            # Optional: Add CLI tool if needed
            # "guardprint=guardprint.cli:main",
        ],
    },
)