#!/bin/bash

# Render deployment setup script
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
mkdir -p ~/.streamlit/

# Create Streamlit config for production
cat > ~/.streamlit/config.toml <<EOF
[server]
headless = true
port = \$PORT
enableCORS = false
enableXsrfProtection = false

[browser]
gatherUsageStats = false

[theme]
base = "light"
EOF

echo "Setup complete!"

