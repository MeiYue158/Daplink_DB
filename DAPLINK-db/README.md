# DAPLINK Database & File Management System

A modern file management and database system built with Node.js, Express, and PostgreSQL, designed for dental clinic organizations to manage documents, user data, and file uploads.

## 🚀 Features

### ✅ Completed Features
- **User Management**: Organization and user registration with role-based access
- **File Upload System**: Secure file upload with category classification
- **Database Integration**: PostgreSQL with proper schema design and indexing
- **Health Monitoring**: Database connectivity checks and system health endpoints
- **File Categories**: Support for P&L reports, tax returns, procedures, and productivity documents
- **Static File Serving**: Local file storage with upload directory management
- **CORS Support**: Cross-origin resource sharing enabled
- **Error Handling**: Comprehensive error handling and logging

### 🔄 In Progress
- File upload database persistence (currently returns file info without DB write)
- User authentication and authorization system
- File download and management endpoints

## 🛠️ Tech Stack

- **Backend**: Node.js + Express.js
- **Database**: PostgreSQL 16
- **File Storage**: Local filesystem (configurable for cloud storage)
- **Containerization**: Docker + Docker Compose
- **Database Admin**: pgAdmin 4
- **File Upload**: Multer middleware
- **Environment**: dotenv for configuration

## 📋 Prerequisites

- Node.js 18+ 
- Docker & Docker Compose
- PostgreSQL (via Docker)
- Git

## 🚀 Quick Start

### Option 1: Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd DAPLINK-db
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Install backend dependencies**
   ```bash
   cd backend
   npm install
   ```

5. **Start the backend server**
   ```bash
   npm run dev
   ```

### Option 2: Local Development

1. **Install PostgreSQL locally**
2. **Set up the database**
   ```bash
   psql -U postgres -d postgres -f init/01_extensions.sql
   psql -U postgres -d postgres -f init/02_schema.sql
   psql -U postgres -d postgres -f init/03_seed.sql
   ```

3. **Install dependencies and start**
   ```bash
   cd backend
   npm install
   npm run dev
   ```

## ⚙️ Environment Variables

Create a `.env` file in the project root:

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5433/database_name
POSTGRES_USER=app
POSTGRES_PASSWORD=your_password
POSTGRES_DB=mydb

# Storage Configuration
STORAGE_MODE=local
UPLOAD_DIR=./uploads

# Server Configuration
PORT=3000

# pgAdmin Configuration
PGADMIN_EMAIL=ivy@example.com
PGADMIN_PASSWORD=StrongPass
```

## 📚 API Documentation

### Health & Status Endpoints

#### GET /healthz
Check database connectivity and system health.
```bash
curl http://localhost:3000/healthz
```

#### GET /ping
Simple ping endpoint for testing.
```bash
curl http://localhost:3000/ping
```

### File Management Endpoints

#### GET /files/_alive
Check if the files router is properly mounted.
```bash
curl http://localhost:3000/files/_alive
```

#### POST /files/upload
Upload a file with metadata.
```bash
curl -X POST http://localhost:3000/files/upload \
  -F "file=@/path/to/your/file.pdf" \
  -F "owner_id=123e4567-e89b-12d3-a456-426614174000" \
  -F "category=p_and_l"
```

**Response:**
```json
{
  "ok": true,
  "owner_id": "123e4567-e89b-12d3-a456-426614174000",
  "category": "p_and_l",
  "storage_key": "uploads/1703123456789-123456789.pdf",
  "size_bytes": 523456
}
```

### Static File Access

#### GET /uploads/{filename}
Access uploaded files (when STORAGE_MODE=local).
```bash
curl http://localhost:3000/uploads/filename.pdf
```

## 🗂️ Project Structure

```
DAPLINK-db/
├── backend/                 # Node.js backend application
│   ├── src/
│   │   ├── index.js        # Main server file with Express setup
│   │   ├── db.js           # PostgreSQL connection and pool management
│   │   └── routes/
│   │       └── files.js    # File upload and management routes
│   ├── uploads/            # Local file storage directory
│   ├── package.json        # Node.js dependencies and scripts
│   └── package-lock.json   # Dependency lock file
├── init/                   # Database initialization scripts
│   ├── 01_extensions.sql  # PostgreSQL extensions (citext, pgcrypto)
│   ├── 02_schema.sql      # Database schema and tables
│   └── 03_seed.sql        # Sample data for testing
├── docker-compose.yml      # Docker services configuration
├── ER_Diagram.png          # Database entity relationship diagram
└── README.md               # This file
```

## 🗄️ Database Schema

### Core Tables
- **organization**: Dental clinic organizations
- **app_user**: User accounts with role-based access
- **user_file**: File metadata and storage information

### File Categories
- `p_and_l`: Profit & Loss reports
- `tax_return`: Tax return documents
- `procedures`: Clinical procedures documentation
- `productivity`: Productivity reports and metrics

## 🧪 Testing

### Manual Testing with curl

1. **Health Check**
   ```bash
   curl http://localhost:3000/healthz
   ```

2. **File Upload Test**
   ```bash
   # Create a test file
   echo "test content" > test.txt
   
   # Upload the file
   curl -X POST http://localhost:3000/files/upload \
     -F "file=@test.txt" \
     -F "owner_id=123e4567-e89b-12d3-a456-426614174000" \
     -F "category=procedures"
   ```

3. **Check File Access**
   ```bash
   # List uploaded files
   ls -la backend/uploads/
   ```

### Database Testing

1. **Connect to PostgreSQL**
   ```bash
   docker exec -it daplink-postgres psql -U app -d mydb
   ```

2. **Run test queries**
   ```sql
   SELECT * FROM organization;
   SELECT * FROM app_user;
   SELECT * FROM user_file;
   ```

## 🚀 Development

### Available Scripts

```bash
npm run dev      # Start development server with nodemon
npm start        # Start production server
npm test         # Run tests (currently placeholder)
```

### Adding New Features

1. **New Routes**: Add to `backend/src/routes/` directory
2. **Database Changes**: Update `init/02_schema.sql`
3. **Sample Data**: Add to `init/03_seed.sql`

## 🔧 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check if PostgreSQL container is running: `docker ps`
   - Verify DATABASE_URL in .env file
   - Check container logs: `docker logs daplink-postgres`

2. **File Upload Issues**
   - Ensure uploads directory exists and has write permissions
   - Check STORAGE_MODE and UPLOAD_DIR environment variables

3. **Port Conflicts**
   - Backend: Change PORT in .env (default: 3000)
   - PostgreSQL: Change port in docker-compose.yml (default: 5433)
   - pgAdmin: Change port in docker-compose.yml (default: 8080)

## 📝 TODO

### High Priority
- [ ] Implement file upload database persistence
- [ ] Add user authentication (JWT/OAuth)
- [ ] Implement file download endpoints
- [ ] Add file deletion and management
- [ ] Implement user role-based access control

### Future Enhancements
- [ ] **AWS S3 Integration**: Replace local storage with S3
  ```javascript
  // Example S3 configuration
  const s3Config = {
    bucket: process.env.S3_BUCKET,
    region: process.env.AWS_REGION,
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY
  };
  ```
- [ ] **File Versioning**: Track file changes and history
- [ ] **Search & Filtering**: Advanced file search capabilities
- [ ] **Audit Logging**: Track all file operations
- [ ] **API Rate Limiting**: Protect against abuse
- [ ] **File Compression**: Optimize storage usage

### Database Enhancements
- [ ] Add file metadata indexing for faster searches
- [ ] Implement soft delete for files
- [ ] Add file sharing and collaboration features
- [ ] Implement file access logs and analytics


