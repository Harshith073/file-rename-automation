#!/bin/bash

# Demo script for Batch File Renaming Utility
# This script demonstrates various features of the utility

echo "======================================"
echo "Batch File Renaming Utility - Demo"
echo "======================================"
echo ""

# Create demo directory with sample files
echo "Creating demo files..."
mkdir -p demo_files
cd demo_files

# Create sample files
touch "IMG_0001.jpg" "IMG_0002.jpg" "IMG_0003.jpg"
touch "Document 1.pdf" "Document 2.pdf"
touch "DATA_FILE.csv" "TEST_FILE.txt"
touch "photo.png" "image.png"

echo "Created sample files:"
ls -1
echo ""

# Demo 1: Preview numbering
echo "======================================"
echo "Demo 1: Sequential Numbering (Preview)"
echo "======================================"
python ../batch_rename.py rename --directory . --number --prefix "vacation" --preview
echo ""
read -p "Press Enter to continue..."
echo ""

# Demo 2: Convert to lowercase
echo "======================================"
echo "Demo 2: Convert to Lowercase"
echo "======================================"
python ../batch_rename.py rename --directory . --case lower --preview
echo ""
read -p "Press Enter to apply? (Ctrl+C to skip)"
python ../batch_rename.py rename --directory . --case lower --yes
echo ""
echo "Files after lowercase conversion:"
ls -1
echo ""
read -p "Press Enter to continue..."
echo ""

# Demo 3: Template-based renaming
echo "======================================"
echo "Demo 3: Template with Date and Index"
echo "======================================"
python ../batch_rename.py rename --directory . --template "{date}_{index1:03d}_{name}" --extensions .jpg --preview
echo ""
read -p "Press Enter to continue..."
echo ""

# Demo 4: Regex replacement
echo "======================================"
echo "Demo 4: Replace Spaces with Underscores"
echo "======================================"
python ../batch_rename.py rename --directory . --regex " " --replace "_" --preview
echo ""
read -p "Press Enter to apply? (Ctrl+C to skip)"
python ../batch_rename.py rename --directory . --regex " " --replace "_" --yes
echo ""
echo "Files after regex replacement:"
ls -1
echo ""
read -p "Press Enter to continue..."
echo ""

# Demo 5: Undo
echo "======================================"
echo "Demo 5: Undo Last Operation"
echo "======================================"
python ../batch_rename.py undo --list
echo ""
read -p "Press Enter to undo..."
python ../batch_rename.py undo --yes
echo ""
echo "Files after undo:"
ls -1
echo ""

# Cleanup
echo "======================================"
echo "Demo Complete!"
echo "======================================"
echo ""
read -p "Clean up demo files? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    cd ..
    rm -rf demo_files
    echo "Demo files removed."
else
    echo "Demo files kept in ./demo_files"
fi
