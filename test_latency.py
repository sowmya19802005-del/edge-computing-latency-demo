import requests, time

servers = {
    "Edge Server": "http://127.0.0.1:5000/process",
    "Cloud Server": "http://127.0.0.1:8000/process"
}

for name, url in servers.items():
    t1 = time.time()
    response = requests.get(url)
    total_time = (time.time() - t1) * 1000
    print(f"{name} Response: {response.json()} | Total RTT: {round(total_time, 2)} ms")
