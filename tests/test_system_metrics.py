import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import patch, MagicMock
from system_metrics import SystemMetricsCollector

class TestSystemMetrics(unittest.TestCase):
    
    def setUp(self):
        self.collector = SystemMetricsCollector()
    
    @patch('system_metrics.subprocess.run')
    def test_get_cpu_ram_info(self, mock_run):
        mock_run.return_value.stdout = "4"
        mock_run.return_value.returncode = 0
        
        self.collector.get_cpu_ram_info()
        self.assertEqual(self.collector.metrics['total_cpus'], 4)
    
    @patch('system_metrics.subprocess.run')
    def test_get_gpu_usage(self, mock_run):
        mock_run.return_value.stdout = "75"
        mock_run.return_value.returncode = 0
        
        self.collector.get_gpu_usage()
        self.assertEqual(self.collector.metrics['nvidia_gpu'], 75)
    
    @patch('system_metrics.subprocess.run')
    def test_get_kubernetes_metrics(self, mock_run):
        mock_run.return_value.stdout = '{"items": [{"metadata": {"name": "pod1"}}]}'
        mock_run.return_value.returncode = 0
        
        self.collector.get_kubernetes_metrics()
        self.assertEqual(self.collector.metrics['pod_count'], 1)

if __name__ == '__main__':
    unittest.main()
