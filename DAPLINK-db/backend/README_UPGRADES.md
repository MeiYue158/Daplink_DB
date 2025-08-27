# DAPLINK Backend Upgrades

This document describes the recent upgrades made to the DAPLINK backend system.

## 🆕 New Features Added

### 1. SHA256 File Integrity
- **New field**: `sha256_hex` added to `user_file` table
- **Purpose**: Ensures file integrity and enables deduplication
- **Implementation**: Automatically calculated during file upload

### 2. StorageService Interface
- **Location**: `src/services/StorageService.js`
- **Purpose**: Abstract file storage operations for future cloud migration
- **Features**:
  - Local file storage (current)
  - S3 storage (prepared, not implemented)
  - SHA256 calculation
  - File existence checking

### 3. Environment Configuration
- **File**: `env.example`
- **New variables**:
  - `STORAGE_DRIVER`: Storage backend selection
  - `S3_BUCKET`: AWS S3 bucket name
  - `AWS_REGION`: AWS region
  - `AWS_ACCESS_KEY_ID`: AWS access key
  - `AWS_SECRET_ACCESS_KEY`: AWS secret key

### 4. Nginx Reverse Proxy
- **File**: `nginx.conf`
- **Configuration**:
  - `/api/*` → Backend (localhost:3000)
  - `/` → Frontend (static files)
  - CORS headers included

### 5. Backup Scripts
- **Database**: `scripts/backup-db.sh`
- **Files**: `scripts/backup-files.sh`
- **Features**: Automatic cleanup, compression, timestamping

## 🔧 Installation & Setup

### 1. Database Schema Update
```bash
# Run the migration script
psql -U app -d mydb -f init/04_add_sha256.sql
```

### 2. Environment Configuration
```bash
# Copy example file
cp env.example .env

# Edit .env with your values
nano .env
```

### 3. Nginx Setup
```bash
# Copy nginx config to your system
sudo cp nginx.conf /etc/nginx/sites-available/daplink
sudo ln -s /etc/nginx/sites-available/daplink /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 4. Backup Scripts
```bash
# Make scripts executable
chmod +x scripts/*.sh

# Run backups
./scripts/backup-db.sh
./scripts/backup-files.sh
```

## 🚀 Usage

### File Upload with SHA256
Files are automatically processed with SHA256 calculation:
```javascript
// The system now returns SHA256 in upload response
{
  "ok": true,
  "file_id": "uuid",
  "sha256_hex": "a1b2c3d4...",
  // ... other fields
}
```

### StorageService Usage
```javascript
const StorageService = require('./services/StorageService');
const storage = new StorageService();

// Save file
await storage.saveFile(fileBuffer, storageKey);

// Read file
const fileContent = await storage.readFile(storageKey);

// Calculate SHA256
const sha256 = storage.calculateSHA256(fileBuffer);
```

## 🔒 Security Notes

- SHA256 hashes are stored in the database for file integrity
- Environment variables should be properly secured
- Backup scripts include automatic cleanup of old files
- Nginx configuration includes CORS headers

## 📋 Migration Checklist

- [ ] Run database migration script
- [ ] Copy and configure environment file
- [ ] Test file upload with SHA256
- [ ] Configure Nginx (if using reverse proxy)
- [ ] Test backup scripts
- [ ] Verify StorageService integration

## 🐛 Troubleshooting

### SHA256 Field Missing
```sql
-- Check if field exists
\d user_file

-- Add field manually if needed
ALTER TABLE user_file ADD COLUMN IF NOT EXISTS sha256_hex TEXT;
```

### StorageService Errors
- Check environment variables
- Ensure uploads directory exists
- Verify file permissions

### Backup Script Issues
- Check if `pg_dump` is installed
- Verify database connection
- Ensure backup directory is writable

## 📞 Support

For issues or questions about these upgrades, please check:
1. Database logs
2. Application logs
3. Nginx error logs
4. File permissions
5. Environment variable configuration
