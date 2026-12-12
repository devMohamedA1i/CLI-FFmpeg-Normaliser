import subprocess

import pytest

from cli_ffmpeg_normaliser import (
    build_normalize_command,
    normalize_file,
    parse_loudnorm_output,
    scan_file,
)
from cli_ffmpeg_normaliser.cli import build_parser, main

SAMPLE = (
    "[Parsed_loudnorm_0] {\n"
    ' "input_i" : "-23.01",\n'
    ' "input_tp" : "-1.20",\n'
    ' "input_lra" : "7.00",\n'
    ' "input_thresh" : "-33.00",\n'
    ' "target_offset" : "9.00"\n}'
)


def test_parse():
    m = parse_loudnorm_output(SAMPLE)
    assert m.input_i == -23.01
    assert "measured_I=-23.01" in m.loudnorm_value()


def test_parse_failure():
    with pytest.raises(ValueError):
        parse_loudnorm_output("no json")


def test_commands():
    scan = build_normalize_command("in.wav", "out.wav", target_lufs=-14, target_tp=-1)
    joined = " ".join(scan)
    assert "loudnorm=I=-14:TP=-1" in joined
    assert "pcm_s16le" in scan


def test_scan_and_normalize_fake_runner():
    commands = []

    def fake(cmd, **kw):
        commands.append(cmd)
        stderr = SAMPLE if "loudnorm=print_format=json" in " ".join(cmd) else ""
        return subprocess.CompletedProcess(cmd, 0, stderr, "")

    measurement = scan_file("in.wav", runner=fake)
    assert measurement.target_offset == 9.0
    result = normalize_file("in.wav", "out.wav", runner=fake)
    assert result["measurement"]["input_tp"] == -1.2
    assert len(commands) >= 3


def test_cli_dry_run(capsys):
    assert main(["normalize", "in.wav", "out.wav", "--dry-run", "--json"]) == 0
    assert "ffmpeg" in capsys.readouterr().out


def test_cli_parser():
    args = build_parser().parse_args(["scan", "x.wav"])
    assert args.command == "scan"
