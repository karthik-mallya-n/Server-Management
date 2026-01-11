# Quick Reference Card

## 🚀 Quick Commands

### Start Services (Windows)
```bash
start_services.bat
```

### Start Services (Linux/Mac)
```bash
./start_services.sh
```

### Docker
```bash
docker-compose up -d
```

## 🌐 URLs

| Service | URL | Purpose |
|---------|-----|---------|
| Vendor API | http://192.168.2.146:8000 | Mock cloud provider |
| Django Backend | http://192.168.2.146:8001 | Sync operations |
| FastAPI | http://192.168.2.146:8002 | Query service |
| FastAPI Docs | http://192.168.2.146:8002/docs | Interactive docs |
| Django Admin | http://192.168.2.146:8001/admin | Database admin |

## 📡 API Endpoints

### Vendor API (8000)
```bash
GET  /external/servers    # List servers
GET  /health             # Health check
```

### Django (8001)
```bash
POST /server/sync        # Sync from vendor
PUT  /server/update      # Update server
```

### FastAPI (8002)
```bash
GET  /api/servers                # List all servers
GET  /api/servers?vendor=AWS     # Filter by vendor
GET  /api/servers?environment=PRODUCTION
GET  /api/servers?team=DevOps
GET  /api/servers/{id}           # Get specific server
```

## 💻 Common Operations

### 1. Sync Servers
```bash
curl -X POST http://192.168.2.146:8001/server/sync
```

### 2. Query Servers
```bash
curl http://192.168.2.146:8002/api/servers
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

### 4. Get Server Details
```bash
curl http://192.168.2.146:8002/api/servers/1
```

## 🗄️ Database Commands

### Connect to Database
```bash
psql -U postgres -d server_management
```

### Common SQL Queries
```sql
-- Count servers
SELECT COUNT(*) FROM servers;

-- List teams
SELECT * FROM teams;

-- Servers by vendor
SELECT vendor, COUNT(*) FROM servers GROUP BY vendor;

-- Recent syncs
SELECT server_id, name, synced_at FROM servers ORDER BY synced_at DESC LIMIT 10;
```

## 🐍 Django Commands

```bash
# Migrations
python manage.py makemigrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Initialize teams
python manage.py init_teams

# Run server
python manage.py runserver 0.0.0.0:8001

# Django shell
python manage.py shell
```

## 🐳 Docker Commands

```bash
# Start
docker-compose up -d

# Stop
docker-compose down

# Logs
docker-compose logs -f

# Specific service logs
docker-compose logs -f django_backend

# Rebuild
docker-compose up -d --build

# Clean up
docker-compose down -v
```

## 📊 Status Checks

```bash
# Check all services
curl http://192.168.2.146:8000/health  # Vendor
curl http://192.168.2.146:8002/health  # FastAPI

# Database connection
pg_isready -h localhost -p 5432

# Port status (Windows)
netstat -ano | findstr :8001

# Port status (Linux/Mac)
lsof -i :8001
```

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :8001
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8001
kill -9 <PID>
```

### Reset Database
```bash
python manage.py migrate servers zero
python manage.py migrate
python manage.py init_teams
```

### Recreate Database
```bash
dropdb server_management
createdb server_management
python manage.py migrate
python manage.py init_teams
```

### View Logs
```bash
# Docker
docker-compose logs -f

# Service specific
docker-compose logs -f django_backend
docker-compose logs -f vendor_api
docker-compose logs -f fastapi_service
```

## 📝 Enums Reference

### Vendors
- AWS
- AZURE
- GCP
- ORACLE
- IBM
- DIGITALOCEAN
- LINODE
- OTHER

### Environments
- PRODUCTION
- STAGING
- DEVELOPMENT
- TESTING
- QA

## 🔑 Default Values

- **Default Team**: INFRA
- **Default Vendor**: AWS
- **Default Environment**: PRODUCTION

## 📦 File Locations

| Component | Path |
|-----------|------|
| Django Settings | `django_backend/settings.py` |
| Django Models | `servers/models.py` |
| Django Views | `servers/views.py` |
| FastAPI Main | `fastapi_service/main.py` |
| Vendor API | `vendor_api/app.py` |
| Environment | `.env` |
| Swagger | `swagger.yaml` |

## 🎯 Testing Flow

1. **Start all services**
2. **Sync**: `POST /server/sync`
3. **Verify**: `GET /api/servers`
4. **Update**: `PUT /server/update`
5. **Check**: `GET /api/servers/{id}`

## 🚨 Error Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request (validation error) |
| 404 | Not Found |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

## 📞 Support Resources

- **Full Docs**: [DEPLOYMENT.md](DEPLOYMENT.md)
- **Testing**: [TESTING.md](TESTING.md)
- **API Spec**: [swagger.yaml](swagger.yaml)
- **Interactive Docs**: http://192.168.2.146:8002/docs

## 🎓 Key Concepts

**Sync Logic**: The sync endpoint makes the database an exact mirror of the vendor API:
- Creates new servers
- Updates existing servers
- Deletes servers not in vendor API

**No Manual Add**: All server data must come from vendor API sync - there is no manual add functionality by design.

**Team Assignment**: Servers are automatically assigned to the INFRA team on first sync. Can be changed via update endpoint.
