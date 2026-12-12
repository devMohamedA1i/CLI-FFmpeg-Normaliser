"""FFmpeg loudness normalisation helpers."""

from .core import (
    LoudnessMeasurement,
    build_normalize_command,
    build_scan_command,
    normalize_file,
    parse_loudnorm_output,
    scan_file,
)

__version__ = "0.1.0"
__all__ = [
    "LoudnessMeasurement",
    "build_normalize_command",
    "build_scan_command",
    "normalize_file",
    "parse_loudnorm_output",
    "scan_file",
]
