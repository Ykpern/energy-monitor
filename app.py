import argparse
import csv
import json
from collections import defaultdict

def consumption(rows, minutes):
    if minutes <= 0:
        raise ValueError('Positive sampling interval required')
    totals = defaultdict(float)
    for row in rows:
        power = float(row['watts'])
        if power < 0:
            raise ValueError('Power must be nonnegative')
        totals[row['device']] += power / 1000 * minutes / 60
    return {'by_device_kwh': {k: round(v, 4) for k, v in sorted(totals.items())}, 'total_kwh': round(sum(totals.values()), 4)}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('csv')
    p.add_argument('--minutes', type=float, default=15)
    a = p.parse_args()
    with open(a.csv, newline='') as f:
        print(json.dumps(consumption(csv.DictReader(f), a.minutes), indent=2))
