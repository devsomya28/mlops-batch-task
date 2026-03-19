import argparse
import pandas as pd
import numpy as np
import yaml
import logging
import json
import time
import sys
import os

parser = argparse.ArgumentParser()

parser.add_argument("--input", required=True)
parser.add_argument("--config", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--log-file", required=True)

args = parser.parse_args()

logging.basicConfig(
    filename=args.log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

start_time = time.time()

try:

    logging.info("JOB STARTED")

    # -------- LOAD CONFIG --------
    if not os.path.exists(args.config):
        raise Exception("Config file not found")

    with open(args.config) as f:
        config = yaml.safe_load(f)

    seed = config["seed"]
    window = config["window"]
    version = config["version"]

    np.random.seed(seed)

    logging.info(f"CONFIG LOADED seed={seed} window={window} version={version}")

    # -------- LOAD DATA --------
    if not os.path.exists(args.input):
        raise Exception("Input CSV not found")

    df = pd.read_csv(args.input)

    if df.empty:
        raise Exception("CSV file empty")

    if "close" not in df.columns:
        raise Exception("Column close missing")

    logging.info(f"ROWS LOADED {len(df)}")

    # -------- ROLLING MEAN --------
    logging.info("Computing rolling mean")

    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    # -------- SIGNAL --------
    logging.info("Generating signal")

    df["signal"] = np.where(df["close"] > df["rolling_mean"], 1, 0)

    signal_rate = df["signal"].mean()
    rows_processed = len(df)

    latency_ms = int((time.time() - start_time) * 1000)

    metrics = {
        "version": version,
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(float(signal_rate), 4),
        "latency_ms": latency_ms,
        "seed": seed,
        "status": "success"
    }

    with open(args.output, "w") as f:
        json.dump(metrics, f, indent=2)

    logging.info(f"METRICS {metrics}")
    logging.info("JOB SUCCESS")

    print(json.dumps(metrics, indent=2))

    sys.exit(0)

except Exception as e:

    logging.error(str(e))

    error = {
        "version": "v1",
        "status": "error",
        "error_message": str(e)
    }

    with open(args.output, "w") as f:
        json.dump(error, f, indent=2)

    print(error)

    sys.exit(1)