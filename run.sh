#!/bin/bash

# Keyboard control for GO2 robot
# Setup and run instructions

echo "=========================================="
echo "  GO2 Keyboard Control Setup"
echo "=========================================="

# Check if running in correct directory
if [ ! -f "keyboard_control.py" ]; then
	echo "Error: Run this script from the keyboard_walk directory"
	exit 1
fi

# Set PYTHONPATH to find unitree_sdk2py
export PYTHONPATH="/home/ubuntu/uc-robot/unitree_sdk2_python:$PYTHONPATH"

# Run the keyboard control script
python3 keyboard_control.py
