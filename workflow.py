"""Compute per-device energy consumption and peak power from a batch of timestamped samples, compare actual usage with a budget, and identify the largest consumers."""
from collections import defaultdict
from app import consumption

def run(data):
    rows = data['samples']
    total = consumption(rows, data['minutes'])
    groups = defaultdict(list)
    for r in rows:
        groups[r['device']].append(float(r['watts']))
    devices = sorted([{'device': k, 'peak_watts': max(v), 'samples': len(v), 'kwh': total['by_device_kwh'][k]} for k, v in groups.items()], key=lambda x: (-x['kwh'], x['device']))
    return {'energy': total, 'devices': devices, 'budget_exceeded': total['total_kwh'] > data['budget_kwh'], 'budget_variance': round(total['total_kwh'] - data['budget_kwh'], 4)}
