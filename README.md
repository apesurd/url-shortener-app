# URL Shortener - Multi-tenant Application

A scalable multi-tenant URL shortening application built with Next.js (frontend) and FastAPI (backend), using MongoDB Atlas for data persistence.

## Architecture

- **Frontend**: Next.js 14 with TypeScript, NextUI, TailwindCSS
- **Backend**: FastAPI with Python, Motor (async MongoDB driver)
- **Database**: MongoDB Atlas with multi-tenant indexing
- **Multi-tenancy**: Organization-based tenant isolation
- **Authentication**: JWT with role-based access control

## Project Structure

```
├── backend/               # FastAPI application
│   ├── app/
│   │   ├── api/v1/       # API endpoints (auth, urls, organizations, users)
│   │   ├── core/         # Configuration, database, security
│   │   ├── models/       # Pydantic models (organization, user, url)
│   │   ├── services/     # Business logic services
│   │   └── main.py       # FastAPI app with redirect endpoint
│   ├── requirements.txt
│   └── Dockerfile.dev
├── frontend/             # Next.js application
│   ├── app/             # App router (layout, page, providers)
│   ├── components/      # React components (Dashboard, LandingPage)
│   ├── lib/             # API client, auth context
│   ├── types/           # TypeScript definitions
│   └── package.json
├── scripts/             # Utility scripts
│   ├── setup.sh         # Automated setup script
│   └── seed_db.py       # Database seeding script
├── docker-compose.yml   # Development environment with Redis
└── .env.example        # Environment variables template
```

## Quick Start

### 🚀 Option 1: Automated Setup
```bash
# Run the setup script (recommended)
./scripts/setup.sh

# Update .env with your MongoDB Atlas connection string
# MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/url_shortener

# Seed test data
cd backend && python ../scripts/seed_db.py

# Start backend (Terminal 1)
cd backend && source venv/bin/activate && uvicorn app.main:app --reload

# Start frontend (Terminal 2)  
cd frontend && npm run dev
```

### 🛠️ Option 2: Manual Setup

#### Prerequisites
- Node.js 18+
- Python 3.9+
- MongoDB Atlas account

#### Backend Setup
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install
```

#### Environment Configuration
```bash
# Copy environment templates
cp .env.example .env
cp frontend/.env.example frontend/.env.local

# Update .env with your MongoDB Atlas connection:
# MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/url_shortener?retryWrites=true&w=majority
# JWT_SECRET=your-super-secret-jwt-key-change-this-in-production
```

#### Database Seeding
```bash
# Create demo organization and user
cd backend && python ../scripts/seed_db.py
```

#### Start Development Servers
```bash
# Terminal 1 - Backend
cd backend && source venv/bin/activate && uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend && npm run dev
```

### 🐳 Docker Development
```bash
# Start all services
docker-compose up

# Backend will be available at http://localhost:8000
# Frontend will be available at http://localhost:3000
```

## Usage Instructions

### 🎯 Demo Login
After seeding the database, use these credentials:
- **Email**: `admin@demo.com`
- **Password**: `password123`
- **Organization**: Demo Organization

### 📱 Using the Application

1. **Login/Register**: Access the landing page at http://localhost:3000
2. **Dashboard**: After login, you'll see the main dashboard
3. **Shorten URLs**: 
   - Enter any valid URL in the form
   - Optionally add a title and custom short code
   - Click "Shorten URL"
4. **Manage URLs**: View all your shortened URLs in the table
5. **Analytics**: See click counts for each URL
6. **Copy & Share**: Use the copy button to get short URLs

### 🔗 URL Redirection
Short URLs work immediately: `http://localhost:3000/abc123` → redirects to original URL

### 🛡️ API Endpoints

#### Authentication
- `POST /api/v1/auth/login` - Login with email/password
- `GET /api/v1/auth/me` - Get current user info

#### URLs
- `POST /api/v1/urls/` - Create shortened URL
- `GET /api/v1/urls/` - Get user's URLs
- `GET /api/v1/urls/{id}` - Get specific URL
- `PUT /api/v1/urls/{id}` - Update URL
- `DELETE /api/v1/urls/{id}` - Delete URL

#### Public
- `GET /{short_code}` - Redirect to original URL (with click tracking)
- `GET /health` - Health check

## Multi-tenancy Design

### 🏢 Organization Isolation
- Each organization has a unique `organization_id`
- All database queries include organization filtering
- Users can only access their organization's data
- URL short codes are unique per organization (not globally)

### 🔐 Security Features
- JWT tokens include organization context
- API endpoints enforce tenant boundaries
- Password hashing with bcrypt
- CORS protection configured
- Request/response interceptors for error handling

### 📊 Database Schema
```javascript
// Organizations Collection
{
  _id: ObjectId,
  name: "Company Name",
  slug: "company-slug",
  description: "Optional description",
  is_active: true,
  created_at: ISODate,
  updated_at: ISODate
}

// Users Collection  
{
  _id: ObjectId,
  email: "user@company.com",
  full_name: "User Name",
  role: "admin" | "user",
  organization_id: ObjectId,
  hashed_password: "...",
  is_active: true,
  created_at: ISODate,
  last_login: ISODate
}

// URLs Collection
{
  _id: ObjectId,
  original_url: "https://example.com",
  short_code: "abc123",
  title: "Optional title",
  organization_id: ObjectId,
  user_id: ObjectId,
  click_count: 42,
  is_active: true,
  expires_at: ISODate, // optional
  created_at: ISODate
}
```

## Scaling Considerations

### 🚀 Ready for Growth
- **Horizontal scaling**: Stateless API design
- **Database optimization**: Multi-tenant indexes created automatically
- **Caching layer**: Redis integration ready (see docker-compose.yml)
- **Load balancing**: FastAPI supports multiple workers
- **CDN ready**: Static assets can be served from CDN

### 🔧 Performance Features
- **Database indexes** on frequently queried fields
- **Connection pooling** with Motor async driver
- **Query optimization** with organization-scoped queries
- **Click analytics** stored separately for performance
- **JWT stateless** authentication (no session storage)

## Development Commands

```bash
# Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000    # Development server
python -m pytest                            # Run tests (when added)

# Frontend  
cd frontend
npm run dev          # Development server
npm run build        # Production build
npm run start        # Production server
npm run lint         # ESLint
npm run type-check   # TypeScript check

# Database
python scripts/seed_db.py    # Seed test data
```

## Troubleshooting

### Common Issues
1. **MongoDB Connection**: Ensure your IP is whitelisted in MongoDB Atlas
2. **Environment Variables**: Double-check `.env` file configuration
3. **Port Conflicts**: Make sure ports 3000 and 8000 are available
4. **CORS Errors**: Check `ALLOWED_HOSTS` in backend configuration

### Support
- Check the FastAPI docs at: http://localhost:8000/docs
- Review browser console for frontend errors
- Check terminal output for backend errors