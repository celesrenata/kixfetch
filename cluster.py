"""
Cluster information collector for kixfetch
"""
import subprocess
import json

class ClusterInfoCollector:
    """Class to collect Kubernetes cluster information"""
    
    def __init__(self):
        self.cluster_info = {}
    
    def get_cluster_info(self):
        """Fetch Kubernetes cluster information"""
        try:
            result = subprocess.run(
                ["kubectl", "cluster-info", "--output=json"],
                capture_output=True,
                text=True,
                check=True
            )
            self.cluster_info = json.loads(result.stdout)
            return self.cluster_info
        except Exception as e:
            print(f"Error fetching cluster info: {e}")
            return None
    
    def get_node_info(self):
        """Get information about cluster nodes"""
        try:
            result = subprocess.run(
                ["kubectl", "get", "nodes", "--output=json"],
                capture_output=True,
                text=True,
                check=True
            )
            nodes_info = json.loads(result.stdout)
            return nodes_info
        except Exception as e:
            print(f"Error getting node info: {e}")
            return None
    
    def get_pod_info(self):
        """Get information about pods"""
        try:
            result = subprocess.run(
                ["kubectl", "get", "pods", "--all-namespaces", "--output=json"],
                capture_output=True,
                text=True,
                check=True
            )
            pods_info = json.loads(result.stdout)
            return pods_info
        except Exception as e:
            print(f"Error getting pod info: {e}")
            return None
    
    def get_deployment_info(self):
        """Get information about deployments"""
        try:
            result = subprocess.run(
                ["kubectl", "get", "deployments", "--all-namespaces", "--output=json"],
                capture_output=True,
                text=True,
                check=True
            )
            deployments_info = json.loads(result.stdout)
            return deployments_info
        except Exception as e:
            print(f"Error getting deployment info: {e}")
            return None
