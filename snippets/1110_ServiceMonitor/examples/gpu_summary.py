#!/usr/bin/env python3
"""Format a monitor GPU snapshot without treating missing counters as zero."""
import json
import math
import sys


def counter(value, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not math.isfinite(value) or value < 0:
        return None
    if maximum is not None and value > maximum:
        return None
    return value


def display(value, unit, maximum=None):
    value = counter(value, maximum)
    return '—' if value is None else f'{value:g}{unit}'


def summarize(gpu):
    used = counter(gpu.get('memory_used'))
    total = counter(gpu.get('memory_total'))
    memory = '—'
    if used is not None and total is not None and total > 0 and used <= total:
        memory = f'{used / 1024**3:.1f} / {total / 1024**3:.1f} GiB'
    return {
        'name': gpu.get('name', 'GPU'),
        'load': display(gpu.get('utilization_percent'), '%', 100),
        'memory': memory,
        'temperature': display(gpu.get('temperature_c'), ' °C'),
        'power': display(gpu.get('power_watts'), ' W'),
    }


if __name__ == '__main__':
    snapshot = json.load(sys.stdin)
    json.dump([summarize(gpu) for gpu in snapshot.get('gpus', [])],
              sys.stdout, ensure_ascii=False, indent=2, allow_nan=False)
    print()
