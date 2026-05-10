#!/bin/bash

echo "Clearing Firebase emulator data..."
rm -rf firebase-data/

echo "Clearing geometry debug output..."
rm -rf tests/output/geometry_test/web/*

echo "Done. Fresh start ready."


# chmod +x scripts/clean.sh
# ./scripts/clean.sh
