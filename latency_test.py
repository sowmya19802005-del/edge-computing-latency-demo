import requests, time, csv, statistics
import matplotlib.pyplot as plt
import os

os.makedirs("results", exist_ok=True)

edge_url = "http://127.0.0.1:5000/process"
cloud_url = "http://127.0.0.1:8000/process"

def test_latency(url, runs=100):
    results = []
    for _ in range(runs):
        start = time.time()
        requests.get(url)
        results.append((time.time() - start) * 1000)
    return results

print("Running 100 tests...")

edge = test_latency(edge_url)
cloud = test_latency(cloud_url)

# Save CSV
with open("results/latency_data.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Run", "Edge (ms)", "Cloud (ms)"])
    for i in range(100):
        w.writerow([i+1, edge[i], cloud[i]])

# Line graph
plt.plot(edge, label="Edge")
plt.plot(cloud, label="Cloud")
plt.legend()
plt.xlabel("Run")
plt.ylabel("Latency (ms)")
plt.title("Latency Over 100 Runs")
plt.savefig("results/latency_line.png")
plt.close()

# Bar graph
plt.bar(["Edge Avg", "Cloud Avg"],
        [statistics.mean(edge), statistics.mean(cloud)])
plt.ylabel("Latency (ms)")
plt.title("Average Latency Comparison")
plt.savefig("results/latency_avg.png")
plt.close()

print("Results saved inside /results/")
