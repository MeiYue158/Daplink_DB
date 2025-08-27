#!/bin/bash

# File Backup Script for DAPLINK
# This script creates a compressed backup of uploaded files

# Configuration
BACKUP_DIR="./backups"
UPLOADS_DIR="./uploads"
TIMESTAMP=$(date +"%Y%m%d")
BACKUP_FILE="uploads_${TIMESTAMP}.tgz"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}📁 DAPLINK File Backup Script${NC}"
echo "================================"

# Check if backup directory exists, create if not
if [ ! -d "$BACKUP_DIR" ]; then
    echo -e "${YELLOW}📁 Creating backup directory: $BACKUP_DIR${NC}"
    mkdir -p "$BACKUP_DIR"
fi

# Check if uploads directory exists
if [ ! -d "$UPLOADS_DIR" ]; then
    echo -e "${RED}❌ Error: Uploads directory not found: $UPLOADS_DIR${NC}"
    echo "Please ensure the uploads directory exists"
    exit 1
fi

# Check if uploads directory is empty
if [ -z "$(ls -A $UPLOADS_DIR)" ]; then
    echo -e "${YELLOW}⚠️  Warning: Uploads directory is empty${NC}"
    echo "No files to backup"
    exit 0
fi

# Count files to backup
FILE_COUNT=$(find "$UPLOADS_DIR" -type f | wc -l)
echo -e "${YELLOW}📊 Found $FILE_COUNT files to backup${NC}"

# Get total size of uploads directory
TOTAL_SIZE=$(du -sh "$UPLOADS_DIR" | cut -f1)
echo "Total size: $TOTAL_SIZE"

echo -e "${YELLOW}📤 Starting file backup...${NC}"
echo "Backup file: $BACKUP_DIR/$BACKUP_FILE"

# Create backup
if tar -czf "$BACKUP_DIR/$BACKUP_FILE" -C "$(dirname "$UPLOADS_DIR")" "$(basename "$UPLOADS_DIR")"; then
    echo -e "${GREEN}✅ File backup completed successfully!${NC}"
    
    # Get backup file size
    BACKUP_SIZE=$(du -h "$BACKUP_DIR/$BACKUP_FILE" | cut -f1)
    echo "Backup size: $BACKUP_SIZE"
    
    # Calculate compression ratio
    ORIGINAL_SIZE_BYTES=$(du -sb "$UPLOADS_DIR" | cut -f1)
    BACKUP_SIZE_BYTES=$(du -sb "$BACKUP_DIR/$BACKUP_FILE" | cut -f1)
    COMPRESSION_RATIO=$(echo "scale=1; $BACKUP_SIZE_BYTES * 100 / $ORIGINAL_SIZE_BYTES" | bc -l 2>/dev/null || echo "N/A")
    echo "Compression ratio: ${COMPRESSION_RATIO}%"
    
    # List recent backups
    echo -e "\n📋 Recent file backups:"
    ls -lh "$BACKUP_DIR"/uploads_*.tgz | tail -5
    
    # Cleanup old backups (keep last 7 days)
    echo -e "\n🧹 Cleaning up old backups (keeping last 7 days)..."
    find "$BACKUP_DIR" -name "uploads_*.tgz" -mtime +7 -delete
    
    echo -e "${GREEN}🎉 File backup process completed!${NC}"
else
    echo -e "${RED}❌ File backup failed!${NC}"
    exit 1
fi
