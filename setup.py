from setuptools import setup, find_packages

setup(
    name="kixfetch",
    version="0.1.0",
    description="System metrics collector with Kubernetes support",
    author="celesrenata",
    py_modules=["main", "system_metrics", "cluster", "monitoring", "visualization"],
    install_requires=[
        "blessings",
        "requests",
        "kubernetes",
        "prometheus-client",
        "influxdb",
    ],
    entry_points={
        "console_scripts": [
            "kixfetch=main:main",
        ],
    },
    python_requires=">=3.6",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
