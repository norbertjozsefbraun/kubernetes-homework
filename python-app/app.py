import os
import socket
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from flask import Flask, jsonify, request

APP_VERSION = "2.0"
MESSAGE = "Hello from Python v2.0 - deployed with a rolling update!"
MAX_COMPUTE_SECONDS = 15

app = Flask(__name__)


@app.get("/api/message")
def message():
    return jsonify(message=MESSAGE, application="Kubernetes homework")


@app.get("/api/info")
def info():
    return jsonify(hostname=socket.gethostname(), version=APP_VERSION)


@app.get("/api/compute")
def compute():
    seconds = request.args.get("seconds", default=MAX_COMPUTE_SECONDS, type=float)
    start = time.perf_counter()
    primes = count_primes(min(seconds, MAX_COMPUTE_SECONDS))
    return jsonify(
        hostname=socket.gethostname(),
        execution_time=round(time.perf_counter() - start, 2),
        calculation="prime numbers",
        result=primes,
    )


@app.get("/health")
def health():
    return jsonify(status="ok")


def is_prime(n):
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def count_primes(seconds):
    end = time.perf_counter() + seconds
    count = 0
    n = 2
    while time.perf_counter() < end:
        if is_prime(n):
            count += 1
        n += 1
    return count


def send_request(url, duration):
    try:
        response = requests.get(url, params={"seconds": duration}, timeout=duration + 30)
        response.raise_for_status()
        print(f"status={response.status_code} response={response.json()}")
    except requests.RequestException as error:
        print(f"request failed: {error}")


def run_load_generator():
    backend_url = os.environ["BACKEND_URL"]
    interval = float(os.environ["REQUEST_INTERVAL"])
    duration = float(os.environ["COMPUTE_DURATION"])
    concurrency = int(os.environ["CONCURRENT_REQUESTS"])
    print(f"ACTIVE CONFIG: BACKEND_URL={backend_url} REQUEST_INTERVAL={interval} "
          f"COMPUTE_DURATION={duration} CONCURRENT_REQUESTS={concurrency}")

    while True:
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            for _ in range(concurrency):
                pool.submit(send_request, f"{backend_url}/api/compute", duration)
        time.sleep(interval)


if __name__ == "__main__":
    if os.environ.get("APP_MODE") == "load-generator":
        run_load_generator()
    else:
        app.run(host="0.0.0.0", port=5000)
