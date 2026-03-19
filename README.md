# MLOps Batch Job Task

## Overview

This project implements a minimal MLOps-style batch pipeline that:

* Loads configuration from YAML
* Reads OHLCV dataset
* Computes rolling mean on close prices
* Generates binary trading signal
* Writes structured metrics JSON
* Produces detailed logs
* Runs locally and inside Docker

## Local Run

Install dependencies:

pip install -r requirements.txt

Run pipeline:

python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Docker Run

Build image:

docker build -t mlops-task .

Run container:

docker run --rm mlops-task

## Sample Output

{
"version": "v1",
"rows_processed": 10000,
"metric": "signal_rate",
"value": 0.503,
"latency_ms": 49,
"seed": 42,
"status": "success"
}
