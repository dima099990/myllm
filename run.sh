#!/bin/bash

echo "╔══════════════════════════════════════════════╗"
echo "║  MyLLM - Quick Start                        ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

cd "$(dirname "$0")"

case "$1" in
    server)
        echo "Starting MyLLM Server..."
        python3 server/app.py ${@:2}
        ;;
    client)
        python3 cli/main.py "${@:2}"
        ;;
    install)
        echo "Installing MyLLM..."
        pip3 install --break-system-packages -r requirements.txt
        echo ""
        echo "Installation complete!"
        echo ""
        echo "To start server: ./run.sh server"
        echo "To use client:   ./run.sh client chat"
        ;;
    *)
        echo "Usage:"
        echo "  ./run.sh server [port]     - Start server"
        echo "  ./run.sh client <cmd>      - Use client"
        echo "  ./run.sh install           - Install dependencies"
        echo ""
        echo "Examples:"
        echo "  ./run.sh server 8000"
        echo "  ./run.sh client connect http://localhost:8000"
        echo "  ./run.sh client chat"
        echo "  ./run.sh client files"
        echo "  ./run.sh client git status"
        ;;
esac
