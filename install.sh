#!/bin/bash
set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                                                          ║${NC}"
echo -e "${BLUE}║   🚀 MyLLM Installer                                    ║${NC}"
echo -e "${BLUE}║   Personal AI Assistant - Client/Server Architecture     ║${NC}"
echo -e "${BLUE}║                                                          ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

INSTALL_DIR="${MYLLM_DIR:-$HOME/.myllm}"
REPO_URL="https://github.com/dima099990/myllm.git"

check_dependencies() {
    echo -e "${YELLOW}[*] Checking dependencies...${NC}"

    if ! command -v git &> /dev/null; then
        echo -e "${RED}[!] git is required. Install it first.${NC}"
        exit 1
    fi

    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}[!] python3 is required. Install it first.${NC}"
        exit 1
    fi

    PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    echo -e "${GREEN}[✓] Python ${PYTHON_VERSION}${NC}"
    echo -e "${GREEN}[✓] Git${NC}"
}

install_myllm() {
    echo ""
    echo -e "${YELLOW}[*] Installing MyLLM to ${INSTALL_DIR}...${NC}"

    if [ -d "$INSTALL_DIR" ]; then
        echo -e "${YELLOW}[*] Updating existing installation...${NC}"
        cd "$INSTALL_DIR"
        git pull origin main
    else
        git clone "$REPO_URL" "$INSTALL_DIR"
        cd "$INSTALL_DIR"
    fi

    echo -e "${YELLOW}[*] Installing Python dependencies...${NC}"
    python3 -m pip install --break-system-packages -q -r requirements.txt 2>/dev/null || \
    python3 -m pip install -q -r requirements.txt 2>/dev/null || \
    pip3 install --break-system-packages -q -r requirements.txt 2>/dev/null || \
    pip3 install -q -r requirements.txt

    echo -e "${GREEN}[✓] Dependencies installed${NC}"
}

setup_commands() {
    echo ""
    echo -e "${YELLOW}[*] Setting up commands...${NC}"

    BIN_DIR="$HOME/.local/bin"
    mkdir -p "$BIN_DIR"

    cat > "$BIN_DIR/myllm" << 'EOF'
#!/bin/bash
exec python3 "${HOME}/.myllm/cli/main.py" "$@"
EOF
    chmod +x "$BIN_DIR/myllm"

    cat > "$BIN_DIR/myllm-server" << 'EOF'
#!/bin/bash
exec python3 "${HOME}/.myllm/server/app.py" "$@"
EOF
    chmod +x "$BIN_DIR/myllm-server"

    echo -e "${GREEN}[✓] Commands installed: myllm, myllm-server${NC}"

    if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
        echo ""
        echo -e "${YELLOW}[!] Add to your PATH:${NC}"
        echo -e "    ${GREEN}export PATH=\"\$HOME/.local/bin:\$PATH\"${NC}"
        echo ""
        echo -e "    Or add to ~/.bashrc / ~/.zshrc:"
        echo -e "    ${GREEN}echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc${NC}"
    fi
}

print_usage() {
    echo ""
    echo -e "${BLUE}╔══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║                                                          ║${NC}"
    echo -e "${BLUE}║   ✅ Installation Complete!                              ║${NC}"
    echo -e "${BLUE}║                                                          ║${NC}"
    echo -e "${BLUE}╚══════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${GREEN}Quick Start:${NC}"
    echo ""
    echo -e "  ${YELLOW}# Start server (on your PC):${NC}"
    echo -e "  myllm-server"
    echo ""
    echo -e "  ${YELLOW}# Connect from another device:${NC}"
    echo -e "  myllm connect http://<SERVER_IP>:8000"
    echo ""
    echo -e "  ${YELLOW}# Start chatting:${NC}"
    echo -e "  myllm chat"
    echo ""
    echo -e "${GREEN}Commands:${NC}"
    echo -e "  myllm connect <url>      Connect to server"
    echo -e "  myllm chat [message]     Start chat"
    echo -e "  myllm files              Browse files"
    echo -e "  myllm read <file>        Read file"
    echo -e "  myllm git status         Git status"
    echo -e "  myllm run <cmd>          Execute command"
    echo ""
    echo -e "${GREEN}Docs:${NC} https://github.com/dima099990/myllm"
    echo ""
}

main() {
    check_dependencies
    install_myllm
    setup_commands
    print_usage
}

main "$@"
