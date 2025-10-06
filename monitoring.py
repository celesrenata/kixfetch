"""
Monitoring integration for kixfetch
"""
import prometheus_client
from influxdb import InfluxDBClient
import time
import json

class MonitoringIntegration:
    """Class to integrate with Prometheus and InfluxDB"""
    
    def __init__(self):
        self.prometheus_client = None
        self.influxdb_client = None
        self.metrics = {}
    
    def connect_to_prometheus(self, url="http://localhost:9090"):
        """Connect to Prometheus"""
        try:
            self.prometheus_client = prometheus_client.Client(url=url)
            print(f"Connected to Prometheus at {url}")
            return True
        except Exception as e:
            print(f"Failed to connect to Prometheus: {e}")
            return False
    
    def connect_to_influxdb(self, url="http://localhost:8086", username="admin", password="password", database="kixfetch"):
        """Connect to InfluxDB"""
        try:
            self.influxdb_client = InfluxDBClient(
                url=url,
                username=username,
                password=password,
                database=database
            )
            print(f"Connected to InfluxDB at {url}")
            return True
        except Exception as e:
            print(f"Failed to connect to InfluxDB: {e}")
            return False
    
    def collect_prometheus_metrics(self, metric_names=None):
        """Collect metrics from Prometheus"""
        if not self.prometheus_client:
            print("No Prometheus client connected")
            return
        
        try:
            # Default metrics if none specified
            if not metric_names:
                metric_names = [
                    "node_cpu_seconds_total",
                    "node_memory_MemTotalBytes",
                    "node_network_receive_bytes_total"
                ]
            
            # Collect metrics
            for metric_name in metric_names:
                try:
                    result = self.prometheus_client.query(f"rate({metric_name}[5m])")
                    if result:
                        # Store in metrics dictionary
                        self.metrics[metric_name] = result[0]['value'][1]
                        print(f"Collected {metric_name}: {result[0]['value'][1]}")
                except Exception as e:
                    print(f"Error collecting {metric_name}: {e}")
        except Exception as e:
            print(f"Error collecting Prometheus metrics: {e}")
    
    def collect_influxdb_metrics(self, query=None):
        """Collect metrics from InfluxDB"""
        if not self.influxdb_client:
            print("No InfluxDB client connected")
            return
        
        try:
            # Default query if none specified
            if not query:
                query = "SELECT mean(\"usage_percent\") FROM \"gpu_usage\" WHERE \"gpu\" = 'nvidia' AND time > now() - 5m GROUP BY \"gpu\""
            
            # Execute query
            result = self.influxdb_client.query(query)
            if result:
                # Store in metrics dictionary
                for point in result.get_points():
                    metric_name = point.get('gpu')
                    if metric_name:
                        self.metrics[metric_name] = point.get('mean')
                        print(f"Collected {metric_name}: {point.get('mean')}")
        except Exception as e:
            print(f"Error collecting InfluxDB metrics: {e}")
    
    def push_metrics_to_prometheus(self, metrics):
        """Push metrics to Prometheus"""
        if not self.prometheus_client:
            print("No Prometheus client connected")
            return
        
        try:
            # Push metrics to Prometheus
            for metric_name, value in metrics.items():
                # Create a counter metric
                counter = prometheus_client.Counter(metric_name)
                counter.inc(value)
                print(f"Pushed {metric_name}: {value}")
        except Exception as e:
            print(f"Error pushing metrics to Prometheus: {e}")
    
    def push_metrics_to_influxdb(self, metrics):
        """Push metrics to InfluxDB"""
        if not self.influxdb_client:
            print("No InfluxDB client connected")
            return
        
        try:
            # Create points
            points = []
            for metric_name, value in metrics.items():
                point = {
                    "measurement": "kixfetch",
                    "tags": {"metric": metric_name},
                    "time": time.time(),
                    "fields": {"value": value}
                }
                points.append(point)
            
            # Write points to InfluxDB
            self.influxdb_client.write_points(points)
            print(f"Pushed {len(points)} metrics to InfluxDB")
        except Exception as e:
            print(f"Error pushing metrics to InfluxDB: {e}")
    
    def collect_and_push_metrics(self, metrics):
        """Collect metrics from various sources and push to monitoring backends"""
        # Collect metrics from various sources
        self.collect_prometheus_metrics()
        self.collect_influxdb_metrics()
        
        # Push metrics to monitoring backends
        self.push_metrics_to_prometheus(metrics)
        self.push_metrics_to_influxdb(metrics)
