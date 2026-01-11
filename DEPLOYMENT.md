# Server Management System - Complete Project Documentation

## Project Overview

A comprehensive server management system that synchronizes server data from a vendor API, stores it in PostgreSQL, and provides query endpoints via FastAPI.

## Architecture Components

### 1. Vendor API (Port 8000)
- **Technology**: Flask
- **Purpose**: Mock external cloud provider API
- **Endpoint**: `GET /external/servers`
- **Data**: Returns 20 mock servers with complete specifications

### 2. Django Backend (Port 8001)
- **Technology**: Django + Django REST Framework
- **Purpose**: Synchronization and data management
- **Endpoints**:
  - `POST /server/sync` - Synchronize with vendor API
  - `PUT /server/update` - Update server information
- **Database**: PostgreSQL with SQLAlchemy ORM

### 3. FastAPI Query Service (Port 8002)
- **Technology**: FastAPI + SQLAlchemy
- **Purpose**: User-facing query API
- **Endpoints**:
  - `GET /api/servers` - List all servers (with filters)
  - `GET /api/servers/{id}` - Get specific server
- **Features**: Filtering by vendor, environment, and team

### 4. PostgreSQL Database
- **Tables**:
  - `teams` - Master team table (default: INFRA)
  - `servers` - Server data with foreign key to teams
- **Enums**:
  - Vendor: AWS, AZURE, GCP, ORACLE, IBM, DIGITALOCEAN, LINODE, OTHER
  - Environment: PRODUCTION, STAGING, DEVELOPMENT, TESTING, QA

## Data Flow

```
User → POST /server/sync → Django
       ↓
Django → GET /external/servers → Vendor API
       ↓
Django → Sync → PostgreSQL DB
       ↓
User → GET /api/servers → FastAPI → PostgreSQL DB
```

## Key Features Implemented

✅ **No ADD Button**: Data only comes from vendor API sync
✅ **Complete Sync Logic**:
   - Creates new servers from vendor API
   - Updates existing servers
   - Deletes servers not in vendor API (exact match)
✅ **Master Team Table**: Default team "INFRA"
✅ **Vendor Enum**: Multiple cloud providers supported
✅ **Environment Enum**: Production, Staging, Development, Testing, QA
✅ **Swagger Documentation**: Complete OpenAPI 3.0 spec
✅ **PostgreSQL Database**: Full relational database support
✅ **Error Handling**: Comprehensive error responses
✅ **Docker Support**: Complete containerization

## Database Schema

### Teams Table
```sql
CREATE TABLE teams (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

### Servers Table
```sql
CREATE TABLE servers (
    id SERIAL PRIMARY KEY,
    server_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(100) NOT NULL,
    rack_id VARCHAR(50) NOT NULL,
    rack_name VARCHAR(255) NOT NULL,
    ip_address VARCHAR(50) NOT NULL,
    region VARCHAR(100) NOT NULL,
    tag VARCHAR(100) NOT NULL,
    cpu INTEGER NOT NULL,
    memory INTEGER NOT NULL,
    storage INTEGER NOT NULL,
    created_date TIMESTAMP NOT NULL,
    updated_date TIMESTAMP NOT NULL,
    engaged_upto TIMESTAMP,
    vendor VARCHAR(50) NOT NULL,
    environment VARCHAR(50) NOT NULL,
    team_id INTEGER REFERENCES teams(id),
    synced_at TIMESTAMP,
    internal_created_at TIMESTAMP
);
```

## Vendor API Data Format

```json
{
  "id": "srv-001",
  "name": "server-web-01",
  "type": "web",
  "rack_id": "rack-05",
  "rack_name": "Data Center Rack 5",
  "region": "us-east-1",
  "ip_address": "192.168.1.100",
  "tag": "production",
  "cpu": 8,
  "memory": 32,
  "storage": 500,
  "created_date": "2024-01-15T10:30:00Z",
  "updated_date": "2024-01-20T14:45:00Z",
  "engaged_upto": "2025-12-31T23:59:59Z"
}
```

## Installation Methods

### Method 1: Docker Compose (Recommended)

```bash
# Create .env file
cp .env.example .env

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Method 2: Manual Installation (Windows)

```bash
# Run setup script
setup.bat

# Start all services
start_services.bat
```

### Method 3: Manual Installation (Linux/Mac)

```bash
# Make scripts executable
chmod +x setup.sh start_services.sh

# Run setup
./setup.sh

# Start services
./start_services.sh
```

## Quick Start Guide

### 1. Setup Database
```bash
# Create PostgreSQL database
createdb server_management

# Or using psql
psql -U postgres
CREATE DATABASE server_management;
\q
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
cd vendor_api && pip install -r requirements.txt && cd ..
cd fastapi_service && pip install -r requirements.txt && cd ..
```

### 3. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py init_teams
```

### 4. Start Services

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

## API Usage Examples

### 1. Sync Servers from Vendor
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

### 2. Update Server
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

### 3. Query All Servers
```bash
curl http://192.168.2.146:8002/api/servers
```

### 4. Filter Servers
```bash
# By vendor
curl http://192.168.2.146:8002/api/servers?vendor=AWS

# By environment
curl http://192.168.2.146:8002/api/servers?environment=PRODUCTION

# By team
curl http://192.168.2.146:8002/api/servers?team=DevOps
```

### 5. Get Specific Server
```bash
curl http://192.168.2.146:8002/api/servers/1
```

## Sync Logic Explained

The sync endpoint implements a complete refresh strategy:

1. **Fetch** all servers from vendor API
2. **Create** servers that don't exist in database
3. **Update** servers that exist in both vendor API and database
4. **Delete** servers that exist in database but not in vendor API

This ensures the database is an exact mirror of the vendor API state.

Example:
```
Vendor API has: srv-001, srv-002, srv-003
Database has: srv-001, srv-002, srv-004

After sync:
- srv-001: Updated
- srv-002: Updated
- srv-003: Created
- srv-004: Deleted
```

## Environment Variables

```env
# Database
DB_NAME=server_management
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Services
VENDOR_API_URL=http://192.168.2.146:8000
DJANGO_PORT=8001
FASTAPI_PORT=8002
VENDOR_PORT=8000

# Django
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=192.168.2.146,localhost,127.0.0.1
```

## Project Structure

```
02/
├── vendor_api/              # Vendor API (Port 8000)
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── django_backend/          # Django settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── servers/                 # Django app
│   ├── models.py           # Database models
│   ├── views.py            # API endpoints
│   ├── serializers.py      # DRF serializers
│   ├── admin.py            # Admin interface
│   └── management/
│       └── commands/
│           └── init_teams.py
├── fastapi_service/         # FastAPI service (Port 8002)
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── manage.py               # Django management
├── requirements.txt        # Main dependencies
├── swagger.yaml           # API documentation
├── docker-compose.yml     # Docker orchestration
├── .env                   # Environment config
├── README.md              # Main documentation
├── TESTING.md             # Testing guide
└── DEPLOYMENT.md          # This file
```

## Admin Interface

Django provides an admin interface at: http://192.168.2.146:8001/admin

Create superuser:
```bash
python manage.py createsuperuser
```

## API Documentation

### Swagger/OpenAPI
- File: `swagger.yaml`
- Import into Postman or Swagger UI

### FastAPI Interactive Docs
- URL: http://192.168.2.146:8002/docs
- Features: Try-it-out, schema viewing, examples

## Monitoring and Logging

### Health Check Endpoints

```bash
# Vendor API
curl http://192.168.2.146:8000/health

# FastAPI
curl http://192.168.2.146:8002/health
```

### Django Logging

Logs are output to console. Configure in `settings.py`:
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}
```

## Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL is running
pg_isready

# Test connection
psql -U postgres -d server_management
```

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :8001
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8001
kill -9 <PID>
```

### Vendor API Not Responding
```bash
# Check if running
curl http://192.168.2.146:8000/health

# Restart
cd vendor_api
python app.py
```

### Migration Issues
```bash
# Reset migrations
python manage.py migrate servers zero
python manage.py makemigrations
python manage.py migrate
```

## Production Considerations

### Security
- [ ] Change `DJANGO_SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=False` in production
- [ ] Use environment-specific credentials
- [ ] Enable HTTPS/TLS
- [ ] Implement rate limiting
- [ ] Add authentication/authorization

### Performance
- [ ] Enable database connection pooling
- [ ] Add caching layer (Redis)
- [ ] Use gunicorn for Django (instead of runserver)
- [ ] Enable database indexes
- [ ] Implement pagination for large result sets

### Monitoring
- [ ] Set up application monitoring (e.g., Sentry)
- [ ] Add metrics collection (Prometheus)
- [ ] Configure log aggregation (ELK stack)
- [ ] Set up alerts for failures

### Deployment
- [ ] Use Docker Compose for orchestration
- [ ] Set up CI/CD pipeline
- [ ] Configure automatic backups
- [ ] Use managed PostgreSQL service
- [ ] Implement blue-green deployment

## Testing

See [TESTING.md](TESTING.md) for comprehensive testing guide.

Quick test:
```bash
# 1. Sync servers
curl -X POST http://192.168.2.146:8001/server/sync

# 2. Query servers
curl http://192.168.2.146:8002/api/servers

# 3. Update server
curl -X PUT http://192.168.2.146:8001/server/update \
  -H "Content-Type: application/json" \
  -d '{"server_id": 1, "vendor_name": "AWS"}'
```

## Contributing

### Code Style
- Python: Follow PEP 8
- Use Black for formatting
- Use flake8 for linting

### Git Workflow
1. Create feature branch
2. Make changes
3. Write tests
4. Submit pull request

## License

This project is for educational/assignment purposes.

## Support

For issues or questions:
1. Check [TESTING.md](TESTING.md)
2. Review error logs
3. Check Docker logs: `docker-compose logs -f`
4. Verify database connection

## Version History

- v1.0.0 (2026-01-11): Initial release
  - Vendor API mock
  - Django sync endpoints
  - FastAPI query service
  - PostgreSQL database
  - Docker support
  - Complete documentation
