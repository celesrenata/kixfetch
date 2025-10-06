"""
ASCII art visualization engine for kixfetch
"""
import blessings
import time
from datetime import datetime

class ASCIIVisualizer:
    """Class to create ASCII art visualizations of system metrics"""
    
    def __init__(self):
        self.term = blessings.Terminal()
    
    def render_cluster_status(self, metrics):
        """Render ASCII art visualization of cluster status"""
        # Clear the terminal
        print(self.term.clear())
        
        # Header
        print(self.term.bold("kixfetch") + self.term.normal())
        print(self.term.dim(f" {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ") + self.term.normal()
        
        # Cluster information
        print("\n" + self.term.blue() + "Cluster Information:" + self.term.normal())
        print(f"  Distro: {metrics.get('cluster_distro', 'Unknown')}")
        print(f"  Version: {metrics.get('cluster_version', 'Unknown')}")
        print(f"  Node Count: {metrics.get('node_count', 0)}")
        
        # System metrics
        print("\n" + self.term.green() + "System Metrics:" + self.term.normal())
        print(f"  Total CPUs: {metrics.get('total_cpus', 0)}")
        print(f"  Total RAM: {metrics.get('total_ram', 0):.2f}GB")
        print(f"  System Load: {metrics.get('system_load', 0):.2f}")
        print(f"  Unhealthy Pods: {metrics.get('unhealthy_pods', 0)}")
        
        # Kubernetes metrics
        print("\n" + self.term.cyan() + "Kubernetes Metrics:" + self.term.normal())
        print(f"  Pod Count: {metrics.get('pod_count', 0)}/{metrics.get('total_pods', 330)}")
        print(f"  Namespace Count: {metrics.get('namespace_count', 0)}")
        print(f"  Service Count: {metrics.get('service_count', 0)}")
        print(f"  Container Runtime: {metrics.get('container_runtime', 'Unknown')}")
        print(f"  Storage: {metrics.get('storage', 'Unknown')}")
        print(f"  GitOps Tool: {metrics.get('gitops_tool', 'Unknown')}")
        print(f"  Container Networking: {metrics.get('container_networking', 'Unknown')}")
        print(f"  Cluster Age: {metrics.get('cluster_age', 'Unknown')}")
        
        # GPU usage
        print("\n" + self.term.magenta() + "GPU Usage:" + self.term.normal())
        print(f"  Intel GPUs: {metrics.get('intel_gpu', 0)}")
        print(f"  NVIDIA GPUs: {metrics.get('nvidia_gpu', 0):.1f}%")
        
        # KubeVirt VMs
        print("\n" + self.term.yellow() + "KubeVirt VMs:" + self.term.normal())
        print(f"  Running VMs: {metrics.get('kubevirt_vms', 0)}")
        
        # Last deployment and updates
        print("\n" + self.term.red() + "Last Updates:" + self.term.normal())
        print(f"  Last Deployment: {metrics.get('last_deployment', 'Unknown')}")
        print(f"  Last Update: {metrics.get('last_update', 'Unknown')}")
        
        # ASCII art visualization
        print("\n" + self.term.bold() + "ASCII Art Visualization:" + self.term.normal())
        print(f"  CPU Usage: {'█' * int(metrics.get('system_load', 0) * 10)}{'░' * (10 - int(metrics.get('system_load', 0) * 10))}")
        print(f"  RAM Usage: {'█' * int(metrics.get('total_ram', 0) * 10)}{'░' * (10 - int(metrics.get('total_ram', 0) * 10))}")
        print(f"  GPU Usage: {'█' * int(metrics.get('nvidia_gpu', 0) * 10)}{'░' * (10 - int(metrics.get('nvidia_gpu', 0) * 10))}")
        
        # Update the display every 5 seconds
        time.sleep(5)
        
        # Clear the terminal
        print(self.term.clear())
        
        # Print the updated metrics
        self.render_cluster_status(metrics)
    
    def render_ascii_art(self, metrics):
        """Render ASCII art visualization"""
        # Clear the terminal
        print(self.term.clear())
        
        # Header
        print(self.term.bold() + "kixfetch" + self.term.normal())
        print(self.term.dim() + f" {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} " + self.term.normal())
        
        # Cluster information
        print("\n" + self.term.blue() + "Cluster Information:" + self.term.normal())
        print(f"  Distro: {metrics.get('cluster_distro', 'Unknown')}")
        print(f"  Version: {metrics.get('cluster_version', 'Unknown')}")
        print(f"  Node Count: {metrics.get('node_count', 0)}")
        
        # System metrics
        print("\n" + self.term.green() + "System Metrics:" + self.term.normal())
        print(f"  Total CPUs: {metrics.get('total_cpus', 0)}")
        print(f"  Total RAM: {metrics.get('total_ram', 0):.2f}GB")
        print(f"  System Load: {metrics.get('system_load', 0):.2f}")
        print(f"  Unhealthy Pods: {metrics.get('unhealthy_pods', 0)}")
        
        # Kubernetes metrics
        print("\n" + self.term.cyan() + "Kubernetes Metrics:" + self.term.normal())
        print(f"  Pod Count: {metrics.get('pod_count', 0)}/{metrics.get('total_pods', 330)}")
        print(f"  Namespace Count: {metrics.get('namespace_count', 0)}")
        print(f"  Service Count: {metrics.get('service_count', 0)}")
        print(f"  Container Runtime: {metrics.get('container_runtime', 'Unknown')}")
        print(f"  Storage: {metrics.get('storage', 'Unknown')}")
        print(f"  GitOps Tool: {metrics.get('gitops_tool', 'Unknown')}")
        print(f"  Container Networking: {metrics.get('container_networking', 'Unknown')}")
        print(f"  Cluster Age: {metrics.get('cluster_age', 'Unknown')}")
        
        # GPU usage
        print("\n" + self.term.magenta() + "GPU Usage:" + self.term.normal())
        print(f"  Intel GPUs: {metrics.get('intel_gpu', 0)}")
        print(f"  NVIDIA GPUs: {metrics.get('nvidia_gpu', 0):.1f}%")
        
        # KubeVirt VMs
        print("\n" + self.term.yellow() + "KubeVirt VMs:" + self.term.normal())
        print(f"  Running VMs: {metrics.get('kubevirt_vms', 0)}")
        
        # Last deployment and updates
        print("\n" + self.term.red() + "Last Updates:" + self.term.normal())
        print(f"  Last Deployment: {metrics.get('last_deployment', 'Unknown')}")
        print(f"  Last Update: {metrics.get('last_update', 'Unknown')}")
        
        # ASCII art visualization
        print("\n" + self.term.bold() + "ASCII Art Visualization:" + self.term.normal())
        print(f"  CPU Usage: {'█' * int(metrics.get('system_load', 0) * 10)}{'░' * (10 - int(metrics.get('system_load', 0) * 10))}")
        print(f"  RAM Usage: {'█' * int(metrics.get('total_ram', 0) * 10)}{'░' * (10 - int(metrics.get('total_ram', 0) * 10))}")
        print(f"  GPU Usage: {'█' * int(metrics.get('nvidia_gpu', 0) * 10)}{'░' * (10 - int(metrics.get('nvidia_gpu', 0) * 10))}")
        
        # Update the display every 5 seconds
        time.sleep(5)
        
        # Clear the terminal
        print(self.term.clear())
        
        # Print the updated metrics

        self.render_ascii_art(metrics)
