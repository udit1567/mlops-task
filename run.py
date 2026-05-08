import argparse
import yaml
import pandas as pd
import numpy as np
import json
import logging
import time
import sys
import os

def setup_logging(log_file):
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.FileHandler(log_file), logging.StreamHandler(sys.stdout)]
    )

def write_metrics(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
    # Printed to stdout as per Docker requirement
    print(json.dumps(data, indent=2))

def main():
    start_time = time.time()
    
    # Argument Parsing
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)
    args = parser.parse_args()

    setup_logging(args.log_file)
    logging.info("Job started")

    # Initial metrics state for error reporting
    metrics = {"version": "unknown", "status": "error"}

    try:
        # Load & Validate Config
        if not os.path.exists(args.config):
            raise FileNotFoundError(f"Config file {args.config} not found")
        
        with open(args.config, 'r') as f:
            try:
                config = yaml.safe_load(f)
            except yaml.YAMLError:
                raise ValueError("Invalid YAML format in config file")
        
        if not isinstance(config, dict):
            raise ValueError("Config structure is invalid (expected a dictionary)")

        for key in ['seed', 'window', 'version']:
            if key not in config:
                raise ValueError(f"Missing config field: {key}")
        
        metrics["version"] = config['version']
        metrics["seed"] = config['seed']
        np.random.seed(config['seed'])
        logging.info(f"Config loaded and validated: {config}")

        # Load & Validate Dataset
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input file {args.input} not found")
        
        if os.path.getsize(args.input) == 0:
            raise ValueError("Input file is empty")

        # Robust CSV Loading
        df = pd.read_csv(args.input, quotechar='"', skipinitialspace=True)
        
        # headers were wrapped in one giant quoted string, split them
        if len(df.columns) == 1:
            col_name = df.columns[0].replace('"', '')
            if ',' in col_name:
                cols = col_name.split(',')
                df = df[df.columns[0]].str.replace('"', '').str.split(',', expand=True)
                df.columns = cols

        # Standardize column names
        df.columns = [c.strip().lower() for c in df.columns]
        
        if "close" not in df.columns:
            raise ValueError(f"Missing required column: close. Found: {list(df.columns)}")
        
        # Ensure 'close' is numeric
        df["close"] = pd.to_numeric(df["close"], errors='coerce')
        if df["close"].isnull().any():
            raise ValueError("Column 'close' contains no valid numeric data")

        logging.info(f"Loaded and validated {len(df)} rows")

        # Rolling Mean
        # Logic: Using window from config, NaN for the first window-1 rows
        df["rolling_mean"] = df["close"].rolling(window=config['window']).mean()
        logging.info(f"Computed rolling mean (window={config['window']})")

        # Signal Generation
        # Logic: signal = 1 if close > rolling_mean else 0
        # We skip the initial NaN rows to ensure a clean signal_rate
        df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)
        
        valid_signals = df["signal"].iloc[config["window"]-1:]
        signal_rate = float(valid_signals.mean())
        logging.info("Generated binary signals")

        # Final Metrics & Success Output
        end_time = time.time()
        metrics.update({
            "rows_processed": len(df),
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": int((end_time - start_time) * 1000),
            "status": "success"
        })
        
        logging.info(f"Job completed successfully. Status: {metrics['status']}")
        write_metrics(args.output, metrics)
        sys.exit(0)

    except Exception as e:
        error_msg = str(e)
        logging.error(f"Job failed: {error_msg}")
        metrics["error_message"] = error_msg
        write_metrics(args.output, metrics)
        sys.exit(1)

if __name__ == "__main__":
    main()