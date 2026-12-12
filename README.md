# cli-ffmpeg-normaliser

Batch audio loudness normaliser targeting EBU R128 (-14 LUFS) with true-peak protection using ffmpeg's `loudnorm` filter.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Podcasts and videos mastered at different levels overwhelm listeners. One-pass volume boosts clip peaks and miss loudness targets. This tool measures first, then applies measured two-pass loudnorm by default.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

ffmpeg must be available on `PATH`.

2. Measure a file:

```bash
cli-ffmpeg-normaliser scan episode.wav --json
```

3. Normalise it:

```bash
cli-ffmpeg-normaliser normalize episode.wav episode-normalised.wav --target-lufs -14 --true-peak -1
```

## Architecture

`scan_file` runs `loudnorm=print_format=json` and parses the measurement block. Normalisation feeds `measured_I/TP/LRA/thresh/offset` back into a second loudnorm pass at 48 kHz. `--dynamic` uses a single-pass fallback; `--dry-run` prints the command.

## Usage

```python
from cli_ffmpeg_normaliser import parse_loudnorm_output

measurement = parse_loudnorm_output(ffmpeg_stderr)
print(measurement.loudnorm_value(target_lufs=-14))
```

CLI commands: `scan INPUT [--json]` and `normalize INPUT OUTPUT [--target-lufs N] [--true-peak N] [--dynamic] [--dry-run] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
