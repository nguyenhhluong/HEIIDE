#!/bin/bash

# setup-app-dev.sh
# Master script to install all dependencies for HEIDE app, submodule, and Roo code
# This script runs all necessary installation commands in sequence

set -e  # Exit immediately if a command exits with a non-zero status

# Function to display messages with formatting
print_message() {
  echo -e "\n\033[1;36m==>\033[0m \033[1m$1\033[0m"
}

# Function to handle errors
handle_error() {
  echo -e "\n\033[1;31mERROR: $1\033[0m"
  exit 1
}

# Store the root directory
ROOT_DIR="$(pwd)"

# Step 1: Install HEIDE-Roo-Code dependencies
print_message "Installing HEIDE-Roo-Code dependencies..."
cd "$ROOT_DIR/HEIDE-Roo-Code" || handle_error "Could not navigate to HEIDE-Roo-Code directory"
npm run install:all || handle_error "Failed to install HEIDE-Roo-Code dependencies"
print_message "HEIDE-Roo-Code dependencies installed successfully!"

# Step 2: Install and build HEIDE submodule
print_message "Installing and building HEIDE submodule..."
cd "$ROOT_DIR/heide-submodule" || handle_error "Could not navigate to heide-submodule directory"
./scripts/install-and-build.sh || handle_error "Failed to install and build HEIDE submodule"
print_message "HEIDE submodule installed and built successfully!"

# Step 3: Install HEIDE app dependencies
print_message "Installing HEIDE app dependencies..."
cd "$ROOT_DIR/heide-app" || handle_error "Could not navigate to heide-app directory"
npm install || handle_error "Failed to install HEIDE app dependencies"
print_message "HEIDE app dependencies installed successfully!"

# Return to root directory
cd "$ROOT_DIR" || handle_error "Could not navigate back to root directory"

print_message "All installations completed successfully! 🎉"
echo "The HEIDE app, submodule, and Roo code are now set up and ready for development."