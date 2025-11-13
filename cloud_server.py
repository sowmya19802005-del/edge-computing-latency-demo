from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route('/process')
def process():
    start = time.time()
    time.sleep(0.25)   # cloud = slower
    latency = (time.time() - start) * 1000
    return jsonify({"server": "cloud", "latency_ms": round(latency, 2)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
