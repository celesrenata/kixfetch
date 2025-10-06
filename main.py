import time
import sys
import datetime
try:
    import blessings
    term = blessings.Terminal()
except ImportError:
    class MockTerminal:
        def clear(self): return ""
        def bold(self, text=""): return text
        def normal(self): return ""
        def dim(self): return ""
        def blue(self): return ""
        def green(self): return ""
        def cyan(self): return ""
        def magenta(self): return ""
        def yellow(self): return ""
        def red(self): return ""
    term = MockTerminal()

from system_metrics import SystemMetricsCollector

def visualize_metrics(metrics):
    """Create ASCII art visualization of system metrics"""
    print(term.clear())
    print(term.bold + "kixfetch" + term.normal)
    print(term.dim + f" {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} " + term.normal)
    
    print("\n" + term.cyan + "Kubernetes:" + term.normal)
    print(f"  Distribution: {metrics.get('k8s_distro', 'none')}")
    print(f"  Version: {metrics.get('k8s_version', 'none')}")
    print(f"  Pods: {metrics.get('pod_count', 0)}")
    print(f"  VMs: {metrics.get('kubevirt_vms', 0)}")
    
    # Node metrics
    nodes = metrics.get('nodes', {})
    if nodes:
        print(f"\n" + term.yellow + "Nodes:" + term.normal)
        total_cpu_usage = 0
        total_cpu_capacity = 0
        total_memory_usage = 0
        total_memory_capacity = 0
        total_disk_usage = 0
        total_disk_capacity = 0
        
        for node_name, node_data in nodes.items():
            # Get Intel GPU from InfluxDB if available
            intel_gpu_influx = metrics.get('intel_gpu_influx', {})
            intel_gpu_usage = "N/A"
            if isinstance(intel_gpu_influx, dict) and node_name in intel_gpu_influx:
                intel_gpu_usage = intel_gpu_influx[node_name]
            elif isinstance(intel_gpu_influx, str):
                intel_gpu_usage = intel_gpu_influx
            
            print(f"  {node_name}:")
            print(f"    Status: {node_data.get('ready', 'Unknown')}")
            print(f"    CPU: {node_data.get('cpu_usage', 'N/A')} / {node_data.get('cpu_capacity', 'N/A')}")
            # Convert memory to GB for display
            mem_usage_gb = "N/A"
            mem_capacity_gb = "N/A"
            
            if node_data.get('memory_usage', '').replace('Mi', '').isdigit():
                mem_usage_gb = f"{int(node_data.get('memory_usage', '0').replace('Mi', '')) / 1024:.1f}GB"
            
            if node_data.get('memory_capacity', '').replace('Ki', '').isdigit():
                mem_capacity_gb = f"{int(node_data.get('memory_capacity', '0').replace('Ki', '')) / 1024 / 1024:.1f}GB"
            
            print(f"    Memory: {mem_usage_gb} / {mem_capacity_gb}")
            print(f"    Disk: {node_data.get('disk_usage', 'N/A')}")
            print(f"    Intel GPU: {intel_gpu_usage}")
            print(f"    NVIDIA GPU: {node_data.get('nvidia_gpu', 'N/A')}")
            print(f"    OS: {node_data.get('os', 'Unknown')}")
            print(f"    Runtime: {node_data.get('runtime', 'Unknown')}")
            print(f"    Build Time: {node_data.get('build_time', 'Unknown')}")
            
            # Aggregate cluster totals
            try:
                cpu_usage = node_data.get('cpu_usage', '0m').replace('m', '')
                total_cpu_usage += int(cpu_usage) if cpu_usage.isdigit() else 0
                total_cpu_capacity += int(node_data.get('cpu_capacity', '0'))
                
                mem_usage = node_data.get('memory_usage', '0Mi').replace('Mi', '')
                total_memory_usage += int(mem_usage) if mem_usage.isdigit() else 0
                
                mem_capacity = node_data.get('memory_capacity', '0Ki').replace('Ki', '')
                total_memory_capacity += int(mem_capacity) // 1024 if mem_capacity.isdigit() else 0
                
                # Parse disk usage (format: "1.5T / 3.5T (43%)")
                disk_info = node_data.get('disk_usage', '')
                if '/' in disk_info and 'T' in disk_info:
                    parts = disk_info.split(' / ')
                    if len(parts) == 2:
                        used = parts[0].strip()
                        capacity_part = parts[1].split(' ')[0].strip()
                        
                        # Convert to GB
                        if used.endswith('T'):
                            total_disk_usage += float(used[:-1]) * 1024
                        elif used.endswith('G'):
                            total_disk_usage += float(used[:-1])
                            
                        if capacity_part.endswith('T'):
                            total_disk_capacity += float(capacity_part[:-1]) * 1024
                        elif capacity_part.endswith('G'):
                            total_disk_capacity += float(capacity_part[:-1])
            except:
                pass
        
        print(f"\n" + term.green + "Cluster Totals:" + term.normal)
        print(f"  Total CPU: {total_cpu_usage}m / {total_cpu_capacity} cores")
        print(f"  Total Memory: {total_memory_usage // 1024:.1f}GB / {total_memory_capacity // 1024:.1f}GB")
        print(f"  Total Disk: {total_disk_usage:.1f}GB / {total_disk_capacity:.1f}GB")
    
    print("\n" + term.red + "Last Updates:" + term.normal)
    print(f"  Last Deployment: {metrics.get('last_deployment', 'Unknown')}")

def main():
    """Main entry point"""
    collector = SystemMetricsCollector()
    
    try:
        metrics = collector.collect_all_metrics()
        visualize_metrics(metrics)
    except KeyboardInterrupt:
        print(term.clear() + term.normal())
        sys.exit(0)

if __name__ == "__main__":
    main()
