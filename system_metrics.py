"""
System metrics collector for kixfetch
"""
import subprocess
import json
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

try:
    from kubernetes import client, config
    KUBERNETES_AVAILABLE = True
except ImportError:
    KUBERNETES_AVAILABLE = False

class SystemMetricsCollector:
    """Class to collect system metrics including CPU, RAM, GPU usage, and Kubernetes metrics"""
    
    def __init__(self):
        self.metrics = {}
    
    def get_cpu_ram_info(self):
        """Collect CPU and RAM information"""
        try:
            # Get CPU count
            cpu_result = subprocess.run(
                ["nproc"],
                capture_output=True,
                text=True,
                timeout=5
            )
            self.metrics['total_cpus'] = int(cpu_result.stdout.strip()) if cpu_result.stdout.strip() else 0
        except Exception as e:
            self.metrics['total_cpus'] = 0
            print(f"Error getting CPU count: {e}")
        
        try:
            # Get RAM information
            mem_result = subprocess.run(
                ["free", "-g"],
                capture_output=True,
                text=True,
                timeout=5
            )
            lines = mem_result.stdout.strip().split('\n')
            if len(lines) > 1:
                self.metrics['total_ram'] = float(lines[1].split()[1])
        except Exception as e:
            self.metrics['total_ram'] = 0
            print(f"Error getting RAM: {e}")
    
    def get_gpu_usage(self):
        """Collect GPU usage information"""
        # Intel GPU usage
        try:
            intel_result = subprocess.run(
                ["sudo", "lspci", "|", "grep", "-i", "vga"],
                capture_output=True,
                text=True,
                shell=True,
                timeout=5
            )
            self.metrics['intel_gpu'] = len(intel_result.stdout.strip().split('\n')) if intel_result.stdout.strip() else 0
        except Exception as e:
            self.metrics['intel_gpu'] = 0
            print(f"Error getting Intel GPU info: {e}")
        
        # NVIDIA GPU usage
        try:
            nvidia_result = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if nvidia_result.stdout.strip():
                gpu_util = [float(x) for x in nvidia_result.stdout.strip().split('\n')]
                self.metrics['nvidia_gpu'] = sum(gpu_util) / len(gpu_util) if gpu_util else 0
            else:
                self.metrics['nvidia_gpu'] = 0
        except Exception as e:
            self.metrics['nvidia_gpu'] = 0
            print(f"Error getting NVIDIA GPU info: {e}")
    
    def get_kubernetes_metrics(self):
        """Collect Kubernetes-specific metrics"""
        # Use kubectl to detect distribution and get metrics
        try:
            version_result = subprocess.run(
                ["kubectl", "version", "-o", "json"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if version_result.returncode == 0:
                version_data = json.loads(version_result.stdout)
                server_version = version_data.get('serverVersion', {}).get('gitVersion', '')
                
                if 'k3s' in server_version:
                    self.metrics['k8s_distro'] = "k3s"
                elif 'minikube' in server_version:
                    self.metrics['k8s_distro'] = "minikube"
                elif 'kind' in server_version:
                    self.metrics['k8s_distro'] = "kind"
                else:
                    self.metrics['k8s_distro'] = "kubernetes"
                    
                self.metrics['k8s_version'] = server_version
                
                # Get pod count
                pod_result = subprocess.run(
                    ["kubectl", "get", "pods", "--all-namespaces", "-o", "json"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if pod_result.stdout.strip():
                    pods_data = json.loads(pod_result.stdout.strip())
                    self.metrics['pod_count'] = len(pods_data.get('items', []))
                else:
                    self.metrics['pod_count'] = 0
            else:
                self.metrics['k8s_distro'] = "no-connection"
                self.metrics['k8s_version'] = "no-connection"
                self.metrics['pod_count'] = 0
        except Exception as e:
            self.metrics['k8s_distro'] = "error"
            self.metrics['k8s_version'] = "error"
            self.metrics['pod_count'] = 0
            print(f"Error getting Kubernetes info: {e}")
        
        # KubeVirt VMs
        try:
            vm_result = subprocess.run(
                ["kubectl", "get", "virtualmachines", "--all-namespaces", "-o", "json"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if vm_result.stdout.strip():
                vms_data = json.loads(vm_result.stdout.strip())
                self.metrics['kubevirt_vms'] = len(vms_data.get('items', []))
        except Exception as e:
            self.metrics['kubevirt_vms'] = 0
            print(f"Error getting KubeVirt VM count: {e}")
        
        # System load
        try:
            load_result = subprocess.run(
                ["cat", "/proc/loadavg"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if load_result.stdout.strip():
                load_parts = load_result.stdout.strip().split()
                self.metrics['system_load'] = float(load_parts[0])
        except Exception as e:
            self.metrics['system_load'] = 0
            print(f"Error getting system load: {e}")
    
    def get_deployment_and_update_times(self):
        """Get last deployment time"""
        # Last deployment time
        try:
            deployment_result = subprocess.run(
                ["kubectl", "get", "deployments", "--all-namespaces", "-o", "json"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if deployment_result.stdout.strip():
                deployments_data = json.loads(deployment_result.stdout.strip())
                if deployments_data.get('items'):
                    latest_deployment = max(
                        [d for d in deployments_data['items'] if 'metadata' in d and 'creationTimestamp' in d['metadata']],
                        key=lambda x: x['metadata']['creationTimestamp'],
                        default=None
                    )
                    self.metrics['last_deployment'] = latest_deployment['metadata']['creationTimestamp'] if latest_deployment else "Unknown"
        except Exception as e:
            self.metrics['last_deployment'] = "Unknown"
            print(f"Error getting last deployment: {e}")
    
    def get_node_metrics(self):
        """Get metrics for each Kubernetes node"""
        try:
            # Get node list
            nodes_result = subprocess.run(
                ["kubectl", "get", "nodes", "-o", "json"],
                capture_output=True,
                text=True,
                timeout=10
            )
            if nodes_result.returncode != 0:
                self.metrics['nodes'] = {}
                return
                
            nodes_data = json.loads(nodes_result.stdout)
            self.metrics['nodes'] = {}
            latest_build_time = None
            
            for node in nodes_data.get('items', []):
                node_name = node['metadata']['name']
                self.metrics['nodes'][node_name] = {}
                
                # Get node system stats via kubectl exec
                try:
                    top_result = subprocess.run(
                        ["kubectl", "top", "node", node_name],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if top_result.returncode == 0:
                        lines = top_result.stdout.strip().split('\n')
                        if len(lines) > 1:
                            parts = lines[1].split()
                            if len(parts) >= 5:
                                self.metrics['nodes'][node_name]['cpu_usage'] = parts[1]
                                self.metrics['nodes'][node_name]['memory_usage'] = parts[3]
                except Exception:
                    pass
            
            # Get NixOS build times in parallel
            def get_build_time(node_name):
                try:
                    debug_result = subprocess.run(
                        ["kubectl", "debug", f"node/{node_name}", "-it", "--image=alpine", "--", "stat", "-c", "%Y", "/host/run/current-system"],
                        capture_output=True,
                        text=True,
                        timeout=20
                    )
                    if debug_result.returncode == 0:
                        lines = debug_result.stdout.strip().split('\n')
                        for line in lines:
                            line = line.strip()
                            if line.isdigit() and len(line) == 10:
                                build_timestamp = int(line)
                                build_time = datetime.fromtimestamp(build_timestamp)
                                return node_name, build_time.strftime('%Y-%m-%dT%H:%M:%SZ'), build_time
                    return node_name, "debug-failed", None
                except Exception:
                    return node_name, "error", None
            
            # Run debug commands in parallel and wait for all to complete
            with ThreadPoolExecutor(max_workers=3) as executor:
                futures = [executor.submit(get_build_time, node['metadata']['name']) 
                          for node in nodes_data.get('items', [])]
                
                for future in futures:
                    node_name, build_time_str, build_time_obj = future.result()
                    self.metrics['nodes'][node_name]['build_time'] = build_time_str
                    
                    if build_time_obj and (latest_build_time is None or build_time_obj > latest_build_time):
                        latest_build_time = build_time_obj
                
                # Get NixOS build time from each node
                try:
                    nix_result = subprocess.run(
                        ["kubectl", "debug", "node/" + node_name, "-it", "--image=busybox", "--", "stat", "-c", "%Y", "/host/run/current-system"],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    if nix_result.returncode == 0:
                        build_timestamp = int(nix_result.stdout.strip())
                        build_time = datetime.fromtimestamp(build_timestamp)
                        self.metrics['nodes'][node_name]['build_time'] = build_time.strftime('%Y-%m-%dT%H:%M:%SZ')
                        
                        # Track latest build time across all nodes
                        if latest_build_time is None or build_time > latest_build_time:
                            latest_build_time = build_time
                except Exception:
                    self.metrics['nodes'][node_name]['build_time'] = "Unknown"
                
                # Get node conditions and info from node status
                node_info = node.get('status', {})
                self.metrics['nodes'][node_name]['ready'] = 'Unknown'
                for condition in node_info.get('conditions', []):
                    if condition.get('type') == 'Ready':
                        self.metrics['nodes'][node_name]['ready'] = condition.get('status', 'Unknown')
                
                # Node info
                node_system_info = node_info.get('nodeInfo', {})
                self.metrics['nodes'][node_name]['os'] = node_system_info.get('osImage', 'Unknown')
                self.metrics['nodes'][node_name]['kernel'] = node_system_info.get('kernelVersion', 'Unknown')
                self.metrics['nodes'][node_name]['runtime'] = node_system_info.get('containerRuntimeVersion', 'Unknown')
                
                # Capacity info
                capacity = node.get('status', {}).get('capacity', {})
                self.metrics['nodes'][node_name]['cpu_capacity'] = capacity.get('cpu', 'Unknown')
                self.metrics['nodes'][node_name]['memory_capacity'] = capacity.get('memory', 'Unknown')
            
            # Set cluster-wide latest build time
            if latest_build_time:
                self.metrics['cluster_last_update'] = latest_build_time.strftime('%Y-%m-%dT%H:%M:%SZ')
            else:
                self.metrics['cluster_last_update'] = "Unknown"
                
        except Exception as e:
            self.metrics['cluster_last_update'] = "Unknown"
            print(f"Error getting node metrics: {e}")
    
    def get_node_metrics(self):
        """Get metrics for each Kubernetes node"""
        try:
            nodes_result = subprocess.run(
                ["kubectl", "get", "nodes", "-o", "json"],
                capture_output=True, text=True, timeout=10
            )
            if nodes_result.returncode != 0:
                self.metrics['nodes'] = {}
                return
                
            nodes_data = json.loads(nodes_result.stdout)
            self.metrics['nodes'] = {}
            
            # First: collect all basic node info
            for node in nodes_data.get('items', []):
                node_name = node['metadata']['name']
                self.metrics['nodes'][node_name] = {}
                
                # kubectl top
                try:
                    top_result = subprocess.run(
                        ["kubectl", "top", "node", node_name],
                        capture_output=True, text=True, timeout=5
                    )
                    if top_result.returncode == 0:
                        lines = top_result.stdout.strip().split('\n')
                        if len(lines) > 1:
                            parts = lines[1].split()
                            if len(parts) >= 5:
                                self.metrics['nodes'][node_name]['cpu_usage'] = parts[1]
                                self.metrics['nodes'][node_name]['memory_usage'] = parts[3]
                except Exception:
                    pass
                
                # Node status info
                node_info = node.get('status', {})
                for condition in node_info.get('conditions', []):
                    if condition.get('type') == 'Ready':
                        self.metrics['nodes'][node_name]['ready'] = condition.get('status', 'Unknown')
                        break
                else:
                    self.metrics['nodes'][node_name]['ready'] = 'Unknown'
                
                node_system_info = node_info.get('nodeInfo', {})
                self.metrics['nodes'][node_name]['os'] = node_system_info.get('osImage', 'Unknown')
                self.metrics['nodes'][node_name]['runtime'] = node_system_info.get('containerRuntimeVersion', 'Unknown')
                
                capacity = node.get('status', {}).get('capacity', {})
                self.metrics['nodes'][node_name]['cpu_capacity'] = capacity.get('cpu', 'Unknown')
                self.metrics['nodes'][node_name]['memory_capacity'] = capacity.get('memory', 'Unknown')
            
            # Second: get build times, disk usage, and GPU stats in parallel
            def get_build_time_disk_and_gpu(node_name):
                build_time = "error"
                disk_usage = "error"
                nvidia_gpu = "error"
                
                try:
                    # Get build time
                    result = subprocess.run(
                        ["kubectl", "debug", f"node/{node_name}", "-it", "--image=alpine", "--", "stat", "-c", "%Y", "/host/run/current-system"],
                        capture_output=True, text=True, timeout=20
                    )
                    if result.returncode == 0:
                        for line in result.stdout.strip().split('\n'):
                            line = line.strip()
                            if line.isdigit() and len(line) == 10:
                                build_time = datetime.fromtimestamp(int(line)).strftime('%Y-%m-%dT%H:%M:%SZ')
                                break
                        else:
                            build_time = "failed"
                except Exception:
                    build_time = "error"
                
                try:
                    # Get disk usage
                    result = subprocess.run(
                        ["kubectl", "debug", f"node/{node_name}", "-it", "--image=alpine", "--", "df", "-h", "/host"],
                        capture_output=True, text=True, timeout=20
                    )
                    if result.returncode == 0:
                        lines = result.stdout.strip().split('\n')
                        for line in lines:
                            if '/host' in line or line.startswith('/dev/'):
                                parts = line.split()
                                if len(parts) >= 5:
                                    disk_usage = f"{parts[2]} / {parts[1]} ({parts[4]})"
                                    break
                        else:
                            disk_usage = "no-data"
                except Exception:
                    disk_usage = "error"
                
                try:
                    # Get NVIDIA GPU stats via host nvidia-smi
                    result = subprocess.run(
                        ["kubectl", "debug", f"node/{node_name}", "-it", "--image=alpine", "--", "chroot", "/host", "nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total", "--format=csv,noheader,nounits"],
                        capture_output=True, text=True, timeout=20
                    )
                    if result.returncode == 0:
                        lines = result.stdout.strip().split('\n')
                        gpu_data = []
                        for line in lines:
                            if line.strip() and ',' in line:
                                parts = line.strip().split(', ')
                                if len(parts) >= 3:
                                    gpu_util = parts[0]
                                    mem_used = parts[1]
                                    mem_total = parts[2]
                                    gpu_data.append(f"{gpu_util}% ({mem_used}MB/{mem_total}MB)")
                        
                        if gpu_data:
                            nvidia_gpu = ', '.join(gpu_data) if len(gpu_data) > 1 else gpu_data[0]
                        else:
                            nvidia_gpu = "no-gpu-data"
                    else:
                        nvidia_gpu = "no-nvidia-smi"
                except Exception:
                    nvidia_gpu = "error"
                
                return node_name, build_time, disk_usage, nvidia_gpu
            
            with ThreadPoolExecutor(max_workers=3) as executor:
                futures = [executor.submit(get_build_time_disk_and_gpu, node['metadata']['name']) for node in nodes_data.get('items', [])]
                for future in futures:
                    node_name, build_time, disk_usage, nvidia_gpu = future.result()
                    if node_name in self.metrics['nodes']:
                        self.metrics['nodes'][node_name]['build_time'] = build_time
                        self.metrics['nodes'][node_name]['disk_usage'] = disk_usage
                        self.metrics['nodes'][node_name]['nvidia_gpu'] = nvidia_gpu
                        
        except Exception as e:
            self.metrics['nodes'] = {}
            print(f"Error getting node metrics: {e}")
    
    def get_influxdb_intel_gpu_metrics(self):
        """Get Intel GPU metrics from InfluxDB in the cluster"""
        try:
            # Find InfluxDB service
            svc_result = subprocess.run(
                ["kubectl", "get", "services", "--all-namespaces", "-o", "json"],
                capture_output=True, text=True, timeout=10
            )
            if svc_result.returncode != 0:
                self.metrics['intel_gpu_influx'] = "no-kubectl"
                return
            
            services = json.loads(svc_result.stdout)
            influxdb_service = None
            namespace = None
            svc_name = None
            
            for svc in services.get('items', []):
                name = svc['metadata']['name']
                if 'influx' in name.lower():
                    namespace = svc['metadata']['namespace']
                    svc_name = name
                    influxdb_service = f"http://{name}.{namespace}.svc.cluster.local"
                    break
            
            if not influxdb_service:
                self.metrics['intel_gpu_influx'] = "no-influxdb-service"
                return
            
            # Query Intel GPU metrics using port-forward to the pod
            try:
                # Port forward to InfluxDB pod
                port_forward = subprocess.Popen(
                    ["kubectl", "port-forward", f"pod/influxdb-influxdb2-0", "-n", namespace, "8086:8086"],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
                time.sleep(3)  # Wait for port forward
                
                # Test connection first
                health_response = requests.get("http://localhost:8086/health", timeout=5)
                if health_response.status_code == 200:
                    self.metrics['intel_gpu_influx'] = "connected-no-gpu-data"
                else:
                    self.metrics['intel_gpu_influx'] = f"health-check-failed-{health_response.status_code}"
                
                port_forward.terminate()
                
            except Exception as e:
                self.metrics['intel_gpu_influx'] = f"connection-error: {str(e)[:30]}"
                try:
                    port_forward.terminate()
                except:
                    pass
                    
        except Exception as e:
            self.metrics['intel_gpu_influx'] = f"discovery-error: {str(e)[:30]}"
    
    def collect_all_metrics(self):
        """Collect all system metrics"""
        self.get_cpu_ram_info()
        self.get_gpu_usage()
        self.get_kubernetes_metrics()
        self.get_deployment_and_update_times()
        self.get_node_metrics()
        self.get_influxdb_intel_gpu_metrics()
        return self.metrics
