"""Per-device peak load and budget reduction prioritization."""

from collections import defaultdict

def analyze(data):
    minutes=data["minutes"]
    if minutes<=0: raise ValueError("Sampling duration must be positive")
    devices=defaultdict(list)
    for reading in data["samples"]:
        watts=reading["watts"]
        if watts<0: raise ValueError("Negative load")
        devices[reading["device"]].append(watts)
    rows=[]
    for name,values in devices.items():
        kwh=sum(values)*minutes/60000
        rows.append({"device":name,"kwh":round(kwh,5),"max_watts":max(values),"mean_watts":sum(values)/len(values)})
    rows.sort(key=lambda r:-r["kwh"])
    total=sum(x["kwh"] for x in rows)
    excess=max(0,total-data["budget_kwh"])
    return {"devices":rows,"total_kwh":round(total,5),"budget_excess_kwh":round(excess,5),
            "reduction_priority":[x["device"] for x in rows] if excess else []}
