#!/usr/bin/env python3
"""Measure visible input-marker-to-screen latency from a high-speed video."""

import argparse
import csv
import json
import math
import statistics
import subprocess
import sys


def region(value):
    """Parse x,y,width,height in source pixels; reject negative or empty rectangles."""
    try:
        x, y, width, height = map(int, value.split(","))
        if min(x, y) >= 0 and min(width, height) > 0:
            return x, y, width, height
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("expected x,y,width,height in source pixels")


def video_samples(video, source, screen):
    """Return camera frame timestamps in seconds and two mean 8-bit luminances per frame."""
    metadata = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames",
        "-show_streams", "-show_entries",
        "frame=best_effort_timestamp_time:stream=width,height", "-of", "json", video,
    ])
    info = json.loads(metadata)
    stream, = info["streams"]
    times = [float(frame["best_effort_timestamp_time"]) for frame in info["frames"]]
    if len(times) < 2 or any(not math.isfinite(t) for t in times) or any(
        b <= a for a, b in zip(times, times[1:])
    ):
        raise ValueError("video needs increasing frame timestamps")

    filters = []
    for label, (x, y, width, height) in zip(("src", "screen"), (source, screen)):
        if x + width > stream["width"] or y + height > stream["height"]:
            raise ValueError(f"{label} region extends outside the video")
        filters.append(f"[{label}]crop={width}:{height}:{x}:{y}:exact=1,"
                       f"scale=1:1:flags=area,format=gray[{label}px]")
    graph = ";".join([
        "[0:v:0]format=gray,split[src][screen]", *filters, "[srcpx][screenpx]hstack[out]",
    ])
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-noautorotate", "-i", video,
        "-filter_complex", graph, "-map", "[out]", "-fps_mode", "passthrough",
        "-f", "rawvideo", "-c:v", "rawvideo", "-pix_fmt", "gray", "pipe:1",
    ])
    if len(raw) != 2 * len(times):
        raise ValueError("decoded frames and camera timestamps do not match")
    return times, raw


def measure(times, pixels, source_threshold, screen_threshold, window):
    """Pair dark-to-light transitions within window seconds; report misses and extra flashes."""
    limits = (source_threshold, screen_threshold)
    if any(value >= limit for value, limit in zip(pixels[:2], limits)):
        raise ValueError("begin recording with both regions dark")
    rows = []
    pending = None
    misses = extras = 0
    previous = (False, False)
    for index, now in enumerate(times):
        levels = tuple(pixels[2 * index + offset] >= limit for offset, limit in enumerate(limits))
        source, screen = (high and not was_high for high, was_high in zip(levels, previous))
        if pending is not None and now - pending > window:
            misses += 1
            pending = None
        if source:
            if pending is not None:
                raise ValueError("overlapping trials; space source pulses farther apart")
            pending = now
        if screen:
            if pending is None:
                extras += 1
            else:
                rows.append((pending - times[0], now - times[0], (now - pending) * 1000))
                pending = None
        previous = levels
    return rows, misses + (pending is not None), extras


def main():
    """Analyze two video regions, emit per-trial CSV to stdout and a summary to stderr."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("--source", required=True, type=region, metavar="X,Y,W,H")
    parser.add_argument("--screen", required=True, type=region, metavar="X,Y,W,H")
    parser.add_argument("--source-threshold", default=128, type=int)
    parser.add_argument("--screen-threshold", default=128, type=int)
    parser.add_argument("--window-ms", default=250, type=float)
    args = parser.parse_args()
    if not all(1 <= threshold <= 255 for threshold in (args.source_threshold, args.screen_threshold)):
        parser.error("thresholds must be 1–255")
    if not math.isfinite(args.window_ms) or args.window_ms <= 0:
        parser.error("window must be positive and finite")
    sx, sy, sw, sh = args.source
    tx, ty, tw, th = args.screen
    if max(sx, tx) < min(sx + sw, tx + tw) and max(sy, ty) < min(sy + sh, ty + th):
        parser.error("source and screen regions must be separate")
    try:
        times, pixels = video_samples(args.video, args.source, args.screen)
        rows, misses, extras = measure(
            times, pixels, args.source_threshold, args.screen_threshold, args.window_ms / 1000,
        )
    except (OSError, subprocess.CalledProcessError, KeyError, ValueError) as error:
        parser.exit(1, f"Latency analysis failed: {error}\n")

    writer = csv.writer(sys.stdout)
    writer.writerow(("source_s", "screen_s", "latency_ms"))
    writer.writerows(tuple(f"{value:.3f}" for value in row) for row in rows)
    period = statistics.median(b - a for a, b in zip(times, times[1:])) * 1000
    print(f"{len(rows)} matched, {misses} missed, {extras} extra; median frame interval {period:.2f} ms",
          file=sys.stderr)
    if rows:
        values = sorted(row[2] for row in rows)
        p95 = values[math.ceil(len(values) * 0.95) - 1]
        print(f"Latency (ms): median {statistics.median(values):.2f}, p95 {p95:.2f}, max {values[-1]:.2f}",
              file=sys.stderr)
    return int(not rows or misses > 0 or extras > 0)


if __name__ == "__main__":
    sys.exit(main())
