from metering_model import consumption
rows = [{'device': 'heater', 'watts': 1000}, {'device': 'heater', 'watts': 1000}, {'device': 'lamp', 'watts': 100}]
assert consumption(rows, 30) == {'by_device_kwh': {'heater': 1.0, 'lamp': 0.05}, 'total_kwh': 1.05}
assert consumption([], 15)['total_kwh'] == 0
print('2 checks passed')
