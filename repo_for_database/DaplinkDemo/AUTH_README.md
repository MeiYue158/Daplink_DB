# DAPLINK Authentication System

This document explains how to set up and use the new authentication system that connects the Streamlit frontend to the PostgreSQL backend.

## 🏗️ Architecture

```
┌─────────────────┐    HTTP API    ┌─────────────────┐
│   Streamlit     │ ◄────────────► │   Node.js       │
│   Frontend      │                │   Backend       │
│                 │                │                 │
│ - Login Form    │                │ - Auth Routes   │
│ - Registration  │                │ - PostgreSQL    │
│ - Main App      │                │ - Database      │
└─────────────────┘                └─────────────────┘
```

## 🚀 Quick Start

### 1. Start the Backend Server

First, ensure the PostgreSQL backend is running:

```bash
# Navigate to the backend directory
cd ../../DAPLINK-db/backend

# Set environment variables
export DATABASE_URL="postgresql://app:secret@localhost:5433/mydb"
export PORT=3000

# Start the development server
npm run dev
```

You should see:
```
✅ Server running on http://localhost:3000
[auth.js] router loaded
[index] mounted /auth
```

### 2. Start the Frontend

In a new terminal, start the Streamlit frontend:

```bash
# Navigate to the frontend directory
cd repo_for_database/DaplinkDemo

# Install dependencies (if not already done)
pip install -r requirements.txt

# Start the Streamlit app
streamlit run run_auth_app.py
```

The app will open in your browser at `http://localhost:8501`

## 🔐 Features

### User Registration
- **Username**: Choose a unique username
- **Email**: Must be unique in the system
- **Password**: Secure password storage with bcrypt
- **Organization**: Optional organization details
  - Organization name
  - Company size (1-10, 11-50, 51-200, 200+)

### User Login
- **Identifier**: Email or username
- **Password**: Secure authentication
- **Session Management**: Persistent login state

### Security Features
- **Password Hashing**: bcrypt with salt rounds
- **Unique Constraints**: Email, username, phone uniqueness
- **Input Validation**: Server-side validation
- **Error Handling**: Secure error messages

## 📊 Database Schema

The system uses these PostgreSQL tables:

### `organization`
- `id` (UUID, Primary Key)
- `name` (TEXT, Unique)
- `company_size` (TEXT)
- `created_at` (TIMESTAMP)

### `app_user`
- `id` (UUID, Primary Key)
- `organization_id` (UUID, Foreign Key)
- `username` (CITEXT, Unique)
- `email` (CITEXT, Unique)
- `phone` (TEXT, Unique)
- `birthday` (DATE)
- `password_hash` (TEXT)
- `role_title` (TEXT)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

## 🧪 Testing

### Backend Testing
```bash
cd ../../DAPLINK-db/backend
npm run smoke:auth
```

### Frontend Testing
1. Open the app in your browser
2. Try registering a new user
3. Try logging in with the registered user
4. Check that user data persists in the database

## 🔧 Troubleshooting

### Backend Connection Issues
- Ensure PostgreSQL is running: `docker-compose ps`
- Check environment variables: `echo $DATABASE_URL`
- Verify port 3000 is not blocked
- Check backend logs for errors

### Frontend Issues
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that backend is accessible at `http://localhost:3000`
- Verify Streamlit is running on port 8501

### Database Issues
- Check PostgreSQL connection: `psql -h localhost -p 5433 -U app -d mydb`
- Verify tables exist: `\dt`
- Check constraints: `\d+ organization` and `\d+ app_user`

## 📁 File Structure

```
repo_for_database/DaplinkDemo/
├── auth_system.py          # Main authentication system
├── run_auth_app.py         # Streamlit runner script
├── requirements.txt         # Python dependencies
├── AUTH_README.md          # This file
└── ...                     # Other existing files
```

## 🔄 API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/_alive` - Health check

### Health
- `GET /healthz` - Backend health status

## 🚀 Next Steps

After successful authentication, you can:

1. **Integrate with existing features**: Connect the auth system to your PDF processing and valuation features
2. **Add user roles**: Implement role-based access control
3. **Add file management**: Connect to the file upload system
4. **Add analytics**: User activity tracking and reporting

## 📞 Support

If you encounter issues:

1. Check the backend logs for detailed error messages
2. Verify database connectivity
3. Ensure all environment variables are set correctly
4. Check that ports 3000 (backend) and 8501 (frontend) are available
