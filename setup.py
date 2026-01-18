from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="musicgen",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-powered music generation system using SunoAPI and Gemini",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/musicgen",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: MacOS :: MacOS X",
        "Operating System :: POSIX :: Linux",
    ],
    python_requires=">=3.10",
    install_requires=[
        "pydantic>=2.0.0",
        "pydantic-settings>=2.0.0",
        "python-dotenv>=1.0.0",
        "click>=8.1.0",
        "colorama>=0.4.6",
        "tqdm>=4.66.0",
        "fastapi>=0.104.0",
        "uvicorn[standard]>=0.24.0",
        "streamlit>=1.28.0",
        "httpx>=0.25.0",
        "aiohttp>=3.9.0",
        "aiofiles>=23.2.0",
        "google-generativeai>=0.3.0",
        "Pillow>=10.0.0",
        "oemer>=0.1.8",
        "onnxruntime>=1.16.0",
        "pdf2image>=1.16.3",
        "music21>=9.1.0",
        "midi2audio>=0.1.1",
        "python-json-logger>=2.0.7",
    ],
    entry_points={
        "console_scripts": [
            "musicgen=musicgen.cli.main:cli",
        ],
    },
    include_package_data=True,
    package_data={
        "musicgen": ["resources/soundfonts/*.sf2"],
    },
)
