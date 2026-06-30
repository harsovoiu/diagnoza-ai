# Quick Scan Script
# Reads VIN, scans DTCs, runs prediction
print("=== AI Diag Quick Scan ===\n")
vin = read_vin()
print(f"VIN: {vin}")
result = scan()
dtcs = [d["code"] for d in result.get("dtcs", [])]
print(f"DTCs found: {len(dtcs)}")
if dtcs:
    print(f"Codes: {', '.join(dtcs)}")
    prediction = predict(dtcs)
    print(f"Prediction: {prediction}")
else:
    print("No DTCs - all systems nominal")
print("\n=== Scan complete ===")
