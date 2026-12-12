"""EBU R128 loudness normalisation through ffmpeg loudnorm."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass

LOUDNORM_JSON = re.compile(r"\{[^}]*\"input_i\"[^}]*\}", re.S)


@dataclass(frozen=True, slots=True)
class LoudnessMeasurement:
    input_i: float
    input_tp: float
    input_lra: float
    input_thresh: float
    target_offset: float

    def to_dict(self):
        return {
            "input_i": self.input_i,
            "input_tp": self.input_tp,
            "input_lra": self.input_lra,
            "input_thresh": self.input_thresh,
            "target_offset": self.target_offset,
        }

    def loudnorm_value(self, target_lufs=-14.0, target_tp=-1.0, target_lra=11.0):
        measured = (
            f"I={self.input_i}:TP={self.input_tp}:LRA={self.input_lra}:"
            f"thresh={self.input_thresh}:offset={self.target_offset}"
        )
        return (
            f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:"
            f"measured_{measured}:linear=true"
        )


def parse_loudnorm_output(text):
    match = LOUDNORM_JSON.search(text or "")
    if not match:
        raise ValueError("loudnorm JSON not found in ffmpeg output")
    data = json.loads(match.group(0))
    return LoudnessMeasurement(
        input_i=float(data["input_i"]),
        input_tp=float(data["input_tp"]),
        input_lra=float(data["input_lra"]),
        input_thresh=float(data["input_thresh"]),
        target_offset=float(data["target_offset"]),
    )


def build_scan_command(input_path):
    return [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(input_path),
        "-vn",
        "-af",
        "loudnorm=print_format=json",
        "-f",
        "null",
        "-",
    ]


def build_normalize_command(
    input_path,
    output_path,
    target_lufs=-14.0,
    target_tp=-1.0,
    target_lra=11.0,
    measurement=None,
    dynamic=False,
):
    if measurement is not None and not dynamic:
        loudnorm = measurement.loudnorm_value(target_lufs, target_tp, target_lra)
    else:
        loudnorm = f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}"
    return [
        "ffmpeg",
        "-y",
        "-i",
        str(input_path),
        "-vn",
        "-af",
        loudnorm,
        "-ar",
        "48000",
        "-c:a",
        "pcm_s16le",
        str(output_path),
    ]


def scan_file(input_path, runner=subprocess.run):
    result = runner(build_scan_command(input_path), capture_output=True, text=True, check=False)
    if result.returncode != 0 and "input_i" not in (result.stderr or ""):
        raise RuntimeError(result.stderr or "ffmpeg loudnorm scan failed")
    return parse_loudnorm_output(result.stderr or result.stdout or "")


def normalize_file(
    input_path, output_path, target_lufs=-14.0, target_tp=-1.0, dynamic=False, runner=subprocess.run
):
    measurement = None if dynamic else scan_file(input_path, runner=runner)
    command = build_normalize_command(
        input_path, output_path, target_lufs, target_tp, measurement=measurement, dynamic=dynamic
    )
    result = runner(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr or "ffmpeg normalize failed")
    return {"measurement": measurement.to_dict() if measurement else None, "command": command}
