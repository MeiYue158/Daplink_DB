# 📁 File Upload System - Backend Implementation

## 🎯 Overview

The file upload system has been enhanced to support both CSV and PDF file uploads for dental practice data. Files are stored on disk and metadata is stored in PostgreSQL database.

## 🔧 Features

### ✅ **Supported File Types**
- **CSV Files**: Structured data files (P&L, Tax Return, Procedures, Productivity)
- **PDF Documents**: Scanned or digital documents

### ✅ **File Categories**
- `p_and_l` - Profit & Loss statements
- `tax_return` - Tax filing documents
- `procedures` - Clinical procedure data
- `productivity` - Staff performance metrics

### ✅ **Security & Validation**
- File type validation (MIME type checking)
- File size limits (200MB per file)
- User authentication and ownership verification
- Category validation
- Duplicate file handling (soft delete)

## 🚀 API Endpoints

### 1. **File Upload**
```
POST /files/upload
Content-Type: multipart/form-data

Parameters:
- file: The file to upload
- owner_id: User ID (UUID)
- category: File category (p_and_l, tax_return, procedures, productivity)
- file_type: File type (csv or pdf)
```

### 2. **Get User Files**
```
GET /files/user/:userId

Returns list of all files uploaded by the user
```

### 3. **Delete File**
```
DELETE /files/:fileId

Parameters:
- owner_id: User ID (UUID)
```

## 🧪 Testing

### **Prerequisites**
1. Install dependencies:
   ```bash
   npm install
   ```

2. Ensure backend is running:
   ```bash
   export DATABASE_URL="postgresql://app:secret@localhost:5433/mydb"
   export PORT=3000
   node src/index.js
   ```

### **Run File Upload Tests**
```bash
node test-file-upload.js
```

This will test:
- ✅ Health check
- ✅ Files endpoint
- ✅ CSV file upload
- ✅ PDF file upload
- ✅ User files retrieval
- ✅ Invalid file type rejection
- ✅ Invalid category rejection

## 📊 Database Schema

The `user_file` table stores:
- `id`: Unique file identifier
- `owner_id`: User who uploaded the file
- `category`: File category (enum)
- `original_name`: Original filename
- `mime_type`: File MIME type
- `size_bytes`: File size in bytes
- `storage_key`: Path to stored file
- `uploaded_at`: Upload timestamp
- `status`: File status (active, replaced, deleted)
- `deleted_at`: Deletion timestamp (if applicable)

## 🔄 File Processing Flow

### **CSV Files**
1. File uploaded to backend
2. Stored on disk with unique filename
3. Metadata stored in database
4. File content loaded into session state for processing

### **PDF Files**
1. File uploaded to backend
2. Stored on disk with unique filename
3. Metadata stored in database
4. PDF processed for data extraction
5. Extracted data loaded into session state

## 🛡️ Error Handling

### **Validation Errors**
- `400 Bad Request`: Missing parameters, invalid file type/category
- `404 Not Found`: User not found
- `500 Internal Server Error`: Server processing errors

### **File Type Validation**
- CSV files must have MIME type: `text/csv` or `application/csv`
- PDF files must have MIME type: `application/pdf`

### **Category Validation**
- Must be one of: `p_and_l`, `tax_return`, `procedures`, `productivity`

## 📁 File Storage

Files are stored in the `uploads/` directory with naming convention:
```
{category}_{timestamp}_{random}.{extension}
```

Example: `p_and_l_1703123456789_123456789.csv`

## 🔍 Monitoring & Logging

The system logs:
- File upload success/failure
- File processing status
- Error details for debugging
- User activity tracking

## 🚀 Frontend Integration

The frontend (`auth_system.py`) now:
1. Uploads files to backend API
2. Stores upload results in session state
3. Processes file content for analysis
4. Shows upload progress and results

## 🔧 Troubleshooting

### **Common Issues**
1. **File too large**: Check 200MB limit
2. **Invalid file type**: Ensure correct MIME type
3. **Database connection**: Verify PostgreSQL is running
4. **Upload directory**: Check `uploads/` folder permissions

### **Debug Commands**
```bash
# Check database connection
psql -U app -d mydb -c "SELECT * FROM user_file;"

# Check upload directory
ls -la uploads/

# Check backend logs
tail -f backend.log
```

## 🎯 Next Steps

1. **Test file upload functionality**
2. **Verify database storage**
3. **Test frontend integration**
4. **Validate file processing pipeline**

---

**Note**: This system provides a robust foundation for file management in the dental practice valuation application.
