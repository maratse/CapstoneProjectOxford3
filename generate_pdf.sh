#!/bin/bash

echo "=========================================="
echo "Starting PDF Generation Process"
echo "=========================================="

# Ensure reportlab is installed
pip install -q reportlab

# Run the python script to build the PDF
python3 generate_pdf.py

echo "=========================================="
echo "PDF Generation Completed"
echo "=========================================="
