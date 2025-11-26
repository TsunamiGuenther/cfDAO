#!/bin/bash
# Installation script for Fleet Vehicle Types Extended Module

# Check if Odoo path is provided
if [ $# -eq 0 ]; then
    echo "Usage: $0 /path/to/odoo/addons"
    echo "Example: $0 /opt/odoo/addons"
    exit 1
fi

ODOO_ADDONS_PATH=$1
MODULE_NAME="fleet_vehicle_types_extended"

# Validate Odoo addons path
if [ ! -d "$ODOO_ADDONS_PATH" ]; then
    echo "Error: Directory $ODOO_ADDONS_PATH does not exist"
    exit 1
fi

# Check if fleet module exists (dependency check)
if [ ! -d "$ODOO_ADDONS_PATH/fleet" ]; then
    echo "Error: Fleet module not found in $ODOO_ADDONS_PATH"
    echo "This module requires the 'fleet' module to be installed"
    exit 1
fi

# Copy module to addons directory
echo "Installing $MODULE_NAME to $ODOO_ADDONS_PATH..."

# Remove old version if exists
if [ -d "$ODOO_ADDONS_PATH/$MODULE_NAME" ]; then
    echo "Removing old version..."
    rm -rf "$ODOO_ADDONS_PATH/$MODULE_NAME"
fi

# Copy new version
cp -r . "$ODOO_ADDONS_PATH/$MODULE_NAME"

# Remove development files
echo "Cleaning up development files..."
cd "$ODOO_ADDONS_PATH/$MODULE_NAME"
rm -rf .vscode/ .pylintrc .gitignore *.code-workspace install.sh CODE_QUALITY.md

echo "✅ Module installed successfully!"
echo ""
echo "Next steps:"
echo "1. Restart your Odoo server"
echo "2. Update the app list (Settings > Apps > Update Apps List)"
echo "3. Search for 'Fleet Vehicle Types Extended' and install it"
echo ""
echo "The module adds 'Truck' and 'Trailer' vehicle types to your Fleet application."
