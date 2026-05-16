#!/bin/bash
# MT5CLI Bot - Ubuntu/Wine Installation Script (Wine & MT5 pre-installed)

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}MT5CLI Discord Bot - Ubuntu/Wine Setup${NC}"
echo "========================================"

# Get current user
CURRENT_USER=$(whoami)
HOME_DIR=$(eval echo ~$CURRENT_USER)

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo -e "${RED}Don't run this script as root. Run as your normal user.${NC}"
    exit 1
fi

# Wine prefix
export WINEPREFIX="$HOME_DIR/.wine"
export WINEARCH=win64

# Paths
WINE_PYTHON="$WINEPREFIX/drive_c/users/gmm/AppData/Local/Programs/Python/Python311/python.exe"
MT5_PATH="$WINEPREFIX/drive_c/Program Files/MetaTrader 5/terminal64.exe"

# 1. Check Python in Wine
echo -e "\n${YELLOW}[1/3] Checking Python in Wine...${NC}"
if [ -f "$WINE_PYTHON" ]; then
    echo "Python found: $WINE_PYTHON"
else
    echo -e "${RED}Python not found at: $WINE_PYTHON${NC}"
    echo "Please install Python 3.11 in Wine or modify WINE_PYTHON path in this script"
    exit 1
fi

# 2. Install Python packages in Wine
echo -e "\n${YELLOW}[2/3] Installing Python packages in Wine...${NC}"
wine "$WINE_PYTHON" -m pip install --upgrade pip
wine "$WINE_PYTHON" -m pip install MetaTrader5 discord.py python-dotenv

# 3. Setup systemd services
echo -e "\n${YELLOW}[3/3] Setting up systemd services...${NC}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MT5CLI_DIR="$(dirname "$SCRIPT_DIR")"

# MT5 Terminal service
sudo tee /etc/systemd/system/mt5terminal.service > /dev/null << EOF
[Unit]
Description=MetaTrader 5 Terminal (Wine)
After=network.target

[Service]
Type=simple
User=$CURRENT_USER
Group=$CURRENT_USER
Environment="DISPLAY=:0"
Environment="WINEPREFIX=$HOME_DIR/.wine"
Environment="WINEARCH=win64"
ExecStart=/usr/bin/wine "$MT5_PATH" /portable
Restart=on-failure
RestartSec=30
StandardOutput=journal
StandardError=journal
SyslogIdentifier=mt5terminal

[Install]
WantedBy=multi-user.target
EOF

# MT5 Bot service
sudo tee /etc/systemd/system/mt5bot.service > /dev/null << EOF
[Unit]
Description=MT5CLI Discord Bot (Wine)
After=network.target mt5terminal.service
Wants=mt5terminal.service

[Service]
Type=simple
User=$CURRENT_USER
Group=$CURRENT_USER
WorkingDirectory=$MT5CLI_DIR
Environment="DISPLAY=:0"
Environment="WINEPREFIX=$HOME_DIR/.wine"
Environment="WINEARCH=win64"
ExecStartPre=/bin/sleep 30
ExecStart=/usr/bin/wine $WINE_PYTHON -m mt5cli.bot
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=mt5bot

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
sudo systemctl daemon-reload

echo -e "\n${GREEN}Installation complete!${NC}"
echo ""
echo "Next steps:"
echo ""
echo "  1. Create .env file with your Discord token:"
echo "     cp $MT5CLI_DIR/.env.example $MT5CLI_DIR/.env"
echo "     nano $MT5CLI_DIR/.env"
echo ""
echo "  2. Enable services:"
echo "     sudo systemctl enable mt5terminal"
echo "     sudo systemctl enable mt5bot"
echo ""
echo "  3. Start services:"
echo "     sudo systemctl start mt5terminal"
echo "     sudo systemctl start mt5bot"
echo ""
echo "  4. Check status:"
echo "     sudo systemctl status mt5bot"
echo ""
echo "  5. View logs:"
echo "     journalctl -u mt5bot -f"
