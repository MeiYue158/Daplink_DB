#!/bin/bash

# Database Backup Script for DAPLINK
# This script creates a compressed backup of the PostgreSQL database

# Configuration
BACKUP_DIR="./backups"
DB_NAME="mydb"
DB_USER="app"
DB_HOST="localhost"
DB_PORT="5433"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="daplink_db_${TIMESTAMP}.pg"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🗄️  DAPLINK Database Backup Script${NC}"
echo "=================================="

# Check if backup directory exists, create if not
if [ ! -d "$BACKUP_DIR" ]; then
    echo -e "${YELLOW}📁 Creating backup directory: $BACKUP_DIR${NC}"
    mkdir -p "$BACKUP_DIR"
fi

# Check if pg_dump is available
if ! command -v pg_dump &> /dev/null; then
    echo -e "${RED}❌ Error: pg_dump command not found${NC}"
    echo "Please install PostgreSQL client tools"
    exit 1
fi

# Set environment variables if .env file exists
if [ -f ".env" ]; then
    echo -e "${YELLOW}📋 Loading environment variables from .env${NC}"
    export $(cat .env | grep -v '^#' | xargs)
fi

# Use DATABASE_URL if available, otherwise use individual parameters
if [ -n "$DATABASE_URL" ]; then
    echo -e "${YELLOW}🔗 Using DATABASE_URL from environment${NC}"
    BACKUP_CMD="pg_dump -Fc -f \"$BACKUP_DIR/$BACKUP_FILE\" \"$DATABASE_URL\""
else
    echo -e "${YELLOW}🔗 Using individual database parameters${NC}"
    BACKUP_CMD="pg_dump -h $DB_HOST -p $DB_PORT -U $DB_USER -Fc -f \"$BACKUP_DIR/$BACKUP_FILE\" $DB_NAME"
fi

echo -e "${YELLOW}📤 Starting database backup...${NC}"
echo "Backup file: $BACKUP_DIR/$BACKUP_FILE"

# Execute backup
if eval $BACKUP_CMD; then
    echo -e "${GREEN}✅ Database backup completed successfully!${NC}"
    
    # Get file size
    BACKUP_SIZE=$(du -h "$BACKUP_DIR/$BACKUP_FILE" | cut -f1)
    echo "Backup size: $BACKUP_SIZE"
    
    # List recent backups
    echo -e "\n📋 Recent backups:"
    ls -lh "$BACKUP_DIR"/daplink_db_*.pg | tail -5
    
    # Cleanup old backups (keep last 7 days)
    echo -e "\n🧹 Cleaning up old backups (keeping last 7 days)..."
    find "$BACKUP_DIR" -name "daplink_db_*.pg" -mtime +7 -delete
    
    echo -e "${GREEN}🎉 Backup process completed!${NC}"
else
    echo -e "${RED}❌ Database backup failed!${NC}"
    exit 1
fi
