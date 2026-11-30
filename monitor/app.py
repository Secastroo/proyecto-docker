import platform
import socket
import time

import psutil
from flask import Flask, jsonify, render_template

app = Flask(__name__)
psutil.cpu_percent(interval=None)  # primera lectura de calibración


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/stats")
def stats():
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    disk = psutil.disk_usage("/")
    net = psutil.net_io_counters()
    return jsonify({
        "hostname": socket.gethostname(),
        "os": platform.platform(),
        "uptime_s": int(time.time() - psutil.boot_time()),
        "cpu": {
            "percent": psutil.cpu_percent(interval=None),
            "per_core": psutil.cpu_percent(interval=None, percpu=True),
            "cores": psutil.cpu_count(),
            "load_avg": [round(x, 2) for x in psutil.getloadavg()],
        },
        "memory": {"total": mem.total, "used": mem.used, "percent": mem.percent},
        "swap": {"total": swap.total, "used": swap.used, "percent": swap.percent},
        "disk": {"total": disk.total, "used": disk.used, "percent": disk.percent},
        "network": {"sent": net.bytes_sent, "recv": net.bytes_recv},
        "timestamp": time.time(),
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
