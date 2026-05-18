#!/usr/bin/env python3
"""
ClipVault Setup Configuration
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="clipvault",
    version="1.0.0",
    author="ClipVault Team",
    author_email="clipvault@example.com",
    description="📋 Lightweight Terminal Clipboard History Intelligent Manager",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/clipvault",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Utilities",
        "Topic :: Desktop Environment",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pyperclip>=1.8.0",
    ],
    extras_require={
        "tui": ["rich>=13.0.0"],
        "dev": ["pytest>=7.0.0", "pytest-cov>=4.0.0"],
    },
    entry_points={
        "console_scripts": [
            "clipvault=clipvault.cli:main",
        ],
    },
    keywords="clipboard history manager terminal cli tui",
    project_urls={
        "Bug Reports": "https://github.com/gitstq/clipvault/issues",
        "Source": "https://github.com/gitstq/clipvault",
    },
)
