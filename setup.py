from pathlib import Path

from setuptools import setup

BASE_DIR = Path(__file__).resolve().parent
README = (BASE_DIR / "README.md").read_text(encoding="utf-8")

setup(
    name="joblet",
    version="0.1.0",
    py_modules=["joblet"],
    include_package_data=True,
    install_requires=[
        "Click",
        "PyYAML",
        "rich",
        "python-dotenv",
    ],
    entry_points={
        "console_scripts": [
            "joblet=joblet:cli",
        ],
    },
    author="Manus",
    author_email="manus@example.com",
    description="A lightweight, cross-platform task runner built in Python.",
    long_description=README,
    long_description_content_type="text/markdown",
    url="https://github.com/madnansultandotme/joblet",
    project_urls={
        "Documentation": "https://github.com/madnansultandotme/joblet",
        "Bug Tracker": "https://github.com/madnansultandotme/joblet/issues",
    },
    license="MIT",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Build Tools",
    ],
    keywords="task runner automation cli",
    python_requires=">=3.8",
)


