# Server Management System

A comprehensive server management system with vendor API synchronization, Django backend, and FastAPI query interface.

## 🚀 Quick Start

### Option 1: Docker (Recommended)
```bash
docker-compose up -d
```

### Option 2: Manual Setup (Windows)
```bash
setup.bat
start_services.bat
```

### Option 3: Manual Setup (Linux/Mac)
```bash
chmod +x setup.sh start_services.sh
./setup.sh
./start_services.sh
```

## 📋 Architecture

- **Vendor API** (Port 8000): Mocked external cloud provider API
- **Django Backend** (Port 8001): Synchronization and update operations
- **FastAPI** (Port 8002): User-facing query API
- **PostgreSQL**: Database for server data

## 🔄 Data Flow

```
1. User → POST /server/sync → Django
2. Django → GET /external/servers → Vendor API
3. Django → Sync (Create/Update/Delete) → PostgreSQL
4. User → GET /api/servers → FastAPI → PostgreSQL
```

## 📦 Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- pip

### 1. Database Setup
```bash
createdb server_management
```

### 2. Environment Configuration
```bash
cp .env.example .env
# Edit .env with your settings
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py init_teams
```

### 5. Create Admin User (Optional)
```bash
python manage.py createsuperuser
```

## 🎯 Start Services

### Manual Start

**Terminal 1 - Vendor API:**
```bash
cd vendor_api
python app.py
```

**Terminal 2 - Django Backend:**
```bash
python manage.py runserver 0.0.0.0:8001
```

**Terminal 3 - FastAPI:**
```bash
cd fastapi_service
uvicorn main:app --host 0.0.0.0 --port 8002 --reload
```

### Or Use Start Script
```bash
# Windows
start_services.bat

# Linux/Mac
./start_services.sh
```

## 🌐 API Endpoints

### Vendor API (Port 8000)
- `GET /external/servers` - Get all servers from vendor
- `GET /health` - Health check

### Django Backend (Port 8001)
- `POST /server/sync` - Synchronize servers from vendor API
- `PUT /server/update` - Update server information
- `/admin/` - Django admin interface

### FastAPI (Port 8002)
- `GET /api/servers` - List all servers (supports filtering)
- `GET /api/servers/{id}` - Get specific server by ID
- `GET /docs` - Interactive API documentation
- `GET /health` - Health check

## 📝 Usage Examples

### 1. Sync Servers
```bash
curl -X POST http://192.168.2.146:8001/server/sync
```

Response:
```json
{
  "status": "success",
  "message": "Synchronization completed successfully",
  "created": 20,
  "updated": 0,
  "deleted": 0
}
```

### 2. Query Servers
```bash
# List all
curl http://192.168.2.146:8002/api/servers

# Filter by vendor
curl http://192.168.2.146:8002/api/servers?vendor=AWS

# Filter by environment
curl http://192.168.2.146:8002/api/servers?environment=PRODUCTION

# Get specific server
curl http://192.168.2.146:8002/api/servers/1
```

### 3. Update Server
```bash
curl -X PUT http://192.168.2.146:8001/server/update \
  -H "Content-Type: application/json" \
  -d '{
    "server_id": 1,
    "vendor_name": "AWS",
    "team_name": "DevOps",
    "environment": "PRODUCTION"
  }'
```

## ✨ Key Features

### Implemented Features
- ✅ **No Manual Add**: Data only from vendor API sync
- ✅ **Complete Sync Logic**: Create, Update, Delete to match vendor API exactly
- ✅ **Master Team Table**: Default team "INFRA" with extensible team management
- ✅ **Vendor Enum**: AWS, AZURE, GCP, ORACLE, IBM, DIGITALOCEAN, LINODE, OTHER
- ✅ **Environment Enum**: PRODUCTION, STAGING, DEVELOPMENT, TESTING, QA
- ✅ **Swagger Documentation**: Complete OpenAPI 3.0 specification
- ✅ **PostgreSQL Database**: Full relational database with indexes
- ✅ **Error Handling**: Comprehensive error responses with proper HTTP codes
- ✅ **Docker Support**: Complete containerization with docker-compose
- ✅ **Admin Interface**: Django admin for database management
- ✅ **Interactive API Docs**: FastAPI automatic documentation

### Vendor Data Fields
- Server name, type, rack info
- IP address, region
- Hardware specs (CPU, Memory, Storage)
- Dates (created, updated, engaged until)
- Tags and metadata

### Database Features
- Foreign key relationships (Team → Servers)
- Enums for vendors and environments
- Automatic timestamps
- Database indexes for performance
- Transaction support for sync operations

## 📚 Documentation

- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Complete deployment guide
- **[TESTING.md](TESTING.md)** - API testing guide and examples
- **[swagger.yaml](swagger.yaml)** - OpenAPI specification

## 🎨 API Documentation

### Swagger/OpenAPI
Import `swagger.yaml` into:
- Postman
- Swagger UI
- Swagger Editor

### Interactive Docs
Visit: http://192.168.2.146:8002/docs
- Try API calls directly
- View request/response schemas
- See examples

## 🗄️ Database Schema

### Teams Table
```sql
id, name, description, created_at, updated_at
```

### Servers Table
```sql
id, server_id, name, type, rack_id, rack_name, 
ip_address, region, tag, cpu, memory, storage,
created_date, updated_date, engaged_upto,
vendor, environment, team_id, synced_at
```

## 🐳 Docker Deployment

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild
docker-compose up -d --build
```

## 🔧 Configuration

Edit `.env` file:
```env
DB_NAME=server_management
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

VENDOR_API_URL=http://192.168.2.146:8000
DJANGO_PORT=8001
FASTAPI_PORT=8002
```

## 🧪 Testing

See [TESTING.md](TESTING.md) for comprehensive testing guide.

Quick test sequence:
```bash
# 1. Start services
# 2. Sync from vendor
curl -X POST http://192.168.2.146:8001/server/sync

# 3. Query servers
curl http://192.168.2.146:8002/api/servers

# 4. Update a server
curl -X PUT http://192.168.2.146:8001/server/update \
  -H "Content-Type: application/json" \
  -d '{"server_id": 1, "vendor_name": "AWS"}'
```

## 🛠️ Troubleshooting

### Port conflicts
```bash
# Windows
netstat -ano | findstr :8001

# Linux/Mac
lsof -i :8001
```

### Database connection
```bash
psql -U postgres -d server_management
```

### Reset database
```bash
python manage.py migrate servers zero
python manage.py migrate
python manage.py init_teams
```

## 📊 Project Structure

```
02/
├── vendor_api/              # Flask vendor API
├── django_backend/          # Django settings
├── servers/                 # Django app (models, views)
├── fastapi_service/         # FastAPI service
├── manage.py               # Django CLI
├── swagger.yaml            # API spec
├── docker-compose.yml      # Docker orchestration
├── requirements.txt        # Dependencies
└── README.md              # This file
```

## 🎓 Requirements Met

✅ Mocked Vendor API with server data  
✅ Django backend for synchronization  
✅ FastAPI for querying  
✅ No ADD button - data from sync only  
✅ Complete sync logic (create/update/delete)  
✅ Swagger documentation  
✅ PostgreSQL database  
✅ Master Team table with INFRA default  
✅ Vendor enum  
✅ Environment enum  
✅ All required server fields  
✅ Error-free build  

## 📄 License

Educational/Assignment Project

## 🤝 Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Verify database connection
3. Review [TESTING.md](TESTING.md)
4. Check [DEPLOYMENT.md](DEPLOYMENT.md)
