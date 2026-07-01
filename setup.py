from setuptools import setup, find_packages

setup(
    name="myllm",
    version="1.0.0",
    description="Personal AI coding assistant - Client/Server architecture",
    author="MyLLM",
    packages=find_packages(),
    install_requires=[
        "torch>=2.0.0",
        "numpy>=1.24.0",
        "rich>=13.0.0",
        "duckduckgo-search>=4.0.0",
        "fastapi>=0.100.0",
        "uvicorn>=0.23.0",
        "websockets>=11.0.0",
        "requests>=2.28.0",
    ],
    entry_points={
        "console_scripts": [
            "myllm-server=server.app:start_server",
            "myllm=cli.main:main",
        ],
    },
    python_requires=">=3.9",
)
