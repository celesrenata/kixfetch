# kixfetch

A system metrics collector that displays system information including CPU, RAM, GPU usage, and Kubernetes cluster metrics in a terminal-friendly format.

## Features

- System metrics collection (CPU, RAM, GPU)
- Kubernetes cluster information
- Real-time monitoring capabilities
- ASCII art visualization
- Prometheus and InfluxDB integration

## Installation

```bash
pip install -r requirements.txt
```

Or install in development mode:

```bash
pip install -e .
```

## Usage

Run the metrics collector:

```bash
python main.py
```

Or if installed via setup.py:

```bash
kixfetch
```

## Requirements

- Python 3.6+
- Optional: Kubernetes cluster access for K8s metrics
- Optional: GPU drivers for GPU metrics

## Dependencies

- `blessings` - Terminal formatting
- `requests` - HTTP requests
- `kubernetes` - Kubernetes API client
- `prometheus-client` - Prometheus metrics
- `influxdb` - InfluxDB integration

## License

MIT License
