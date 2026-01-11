# Installation Checklist

## Pre-Installation Requirements

### System Requirements
- [ ] Python 3.11 or higher installed
- [ ] pip package manager available
- [ ] PostgreSQL 15 or higher installed
- [ ] 8GB RAM minimum
- [ ] 10GB free disk space

### Optional Requirements
- [ ] Docker Desktop (for Docker deployment)
- [ ] Git (for version control)
- [ ] Postman (for API testing)

## Step-by-Step Installation

### Phase 1: Database Setup
- [ ] PostgreSQL service is running
- [ ] Created database `server_management`
  ```bash
  createdb server_management
  ```
- [ ] Verified database connection
  ```bash
  psql -U postgres -d server_management
  ```
- [ ] Updated database credentials in `.env`

### Phase 2: Environment Configuration
- [ ] Copied `.env.example` to `.env`
  ```bash
  cp .env.example .env
  ```
- [ ] Updated `DB_NAME` in `.env`
- [ ] Updated `DB_USER` in `.env`
- [ ] Updated `DB_PASSWORD` in `.env`
- [ ] Updated `DB_HOST` in `.env`
- [ ] Updated `DB_PORT` in `.env`
- [ ] Verified `VENDOR_API_URL` (default: http://192.168.2.146:8000)
- [ ] Set `DJANGO_SECRET_KEY` to secure value

### Phase 3: Python Dependencies
- [ ] Created virtual environment (optional but recommended)
  ```bash
  python -m venv venv
  ```
- [ ] Activated virtual environment
  - Windows: `venv\Scripts\activate`
  - Linux/Mac: `source venv/bin/activate`
- [ ] Installed main requirements
  ```bash
  pip install -r requirements.txt
  ```
- [ ] Installed vendor API requirements
  ```bash
  cd vendor_api
  pip install -r requirements.txt
  cd ..
  ```
- [ ] Installed FastAPI requirements
  ```bash
  cd fastapi_service
  pip install -r requirements.txt
  cd ..
  ```

### Phase 4: Database Migrations
- [ ] Created Django migrations
  ```bash
  python manage.py makemigrations
  ```
- [ ] Applied migrations to database
  ```bash
  python manage.py migrate
  ```
- [ ] Verified migrations
  ```bash
  python manage.py showmigrations
  ```
- [ ] Initialized default teams
  ```bash
  python manage.py init_teams
  ```

### Phase 5: Admin User (Optional)
- [ ] Created Django superuser
  ```bash
  python manage.py createsuperuser
  ```
- [ ] Noted admin credentials
  - Username: ________________
  - Email: ________________
  - Password: ________________

## Service Verification

### Vendor API (Port 8000)
- [ ] Started vendor API
  ```bash
  cd vendor_api
  python app.py
  ```
- [ ] Verified vendor API is running
  ```bash
  curl http://192.168.2.146:8000/health
  ```
- [ ] Tested server endpoint
  ```bash
  curl http://192.168.2.146:8000/external/servers
  ```
- [ ] Received 20 mock servers

### Django Backend (Port 8001)
- [ ] Started Django backend
  ```bash
  python manage.py runserver 0.0.0.0:8001
  ```
- [ ] Verified Django is running
  ```bash
  curl http://192.168.2.146:8001/admin/
  ```
- [ ] Logged into admin interface
  - URL: http://192.168.2.146:8001/admin/
  - Status: [ ] Success
- [ ] Verified teams table in admin
  - [ ] INFRA team exists
  - [ ] Can create new teams

### FastAPI (Port 8002)
- [ ] Started FastAPI service
  ```bash
  cd fastapi_service
  uvicorn main:app --host 0.0.0.0 --port 8002 --reload
  ```
- [ ] Verified FastAPI is running
  ```bash
  curl http://192.168.2.146:8002/health
  ```
- [ ] Accessed interactive docs
  - URL: http://192.168.2.146:8002/docs
  - Status: [ ] Success
- [ ] Tested root endpoint
  ```bash
  curl http://192.168.2.146:8002/
  ```

## Functional Testing

### Test 1: Initial Sync
- [ ] Triggered sync endpoint
  ```bash
  curl -X POST http://192.168.2.146:8001/server/sync
  ```
- [ ] Verified response
  - [ ] Status: "success"
  - [ ] Created: 20
  - [ ] Updated: 0
  - [ ] Deleted: 0
- [ ] Checked database
  ```sql
  SELECT COUNT(*) FROM servers;  -- Should be 20
  ```

### Test 2: Query Servers
- [ ] Listed all servers
  ```bash
  curl http://192.168.2.146:8002/api/servers
  ```
- [ ] Received array of 20 servers
- [ ] Verified server data structure
  - [ ] Has id, name, status
  - [ ] Has region, ip_address
  - [ ] Has vendor, environment
  - [ ] Has team object

### Test 3: Get Specific Server
- [ ] Retrieved server by ID
  ```bash
  curl http://192.168.2.146:8002/api/servers/1
  ```
- [ ] Received single server object
- [ ] Verified all fields present

### Test 4: Update Server
- [ ] Updated server metadata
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
- [ ] Received success message
- [ ] Verified update
  ```bash
  curl http://192.168.2.146:8002/api/servers/1
  ```
- [ ] Confirmed changes applied

### Test 5: Filter Queries
- [ ] Filtered by vendor
  ```bash
  curl http://192.168.2.146:8002/api/servers?vendor=AWS
  ```
- [ ] Filtered by environment
  ```bash
  curl http://192.168.2.146:8002/api/servers?environment=PRODUCTION
  ```
- [ ] Filtered by team
  ```bash
  curl http://192.168.2.146:8002/api/servers?team=DevOps
  ```
- [ ] All filters working correctly

### Test 6: Second Sync
- [ ] Ran sync again
  ```bash
  curl -X POST http://192.168.2.146:8001/server/sync
  ```
- [ ] Verified response
  - [ ] Created: 0
  - [ ] Updated: 20
  - [ ] Deleted: 0
- [ ] Confirmed idempotent behavior

### Test 7: Admin Interface
- [ ] Logged into Django admin
- [ ] Viewed teams list
  - [ ] INFRA team visible
  - [ ] Other teams visible
- [ ] Viewed servers list
  - [ ] All 20 servers visible
  - [ ] Can filter by vendor
  - [ ] Can filter by environment
  - [ ] Can filter by team
- [ ] Viewed single server detail
  - [ ] All fields visible
  - [ ] Can edit server

### Test 8: Error Handling
- [ ] Tested invalid vendor
  ```bash
  curl -X PUT http://192.168.2.146:8001/server/update \
    -H "Content-Type: application/json" \
    -d '{"server_id": 1, "vendor_name": "INVALID"}'
  ```
  - [ ] Received 400 Bad Request
  - [ ] Error message explains issue

- [ ] Tested non-existent server
  ```bash
  curl http://192.168.2.146:8002/api/servers/99999
  ```
  - [ ] Received 404 Not Found
  - [ ] Error message explains issue

- [ ] Tested missing required field
  ```bash
  curl -X PUT http://192.168.2.146:8001/server/update \
    -H "Content-Type: application/json" \
    -d '{"server_id": 1}'
  ```
  - [ ] Received 400 Bad Request
  - [ ] Error message lists missing fields

## Docker Testing (Optional)

### Docker Compose Deployment
- [ ] Built Docker images
  ```bash
  docker-compose build
  ```
- [ ] Started services
  ```bash
  docker-compose up -d
  ```
- [ ] Verified all containers running
  ```bash
  docker-compose ps
  ```
- [ ] Checked logs
  ```bash
  docker-compose logs -f
  ```
- [ ] Tested health endpoints
  - [ ] Vendor API: http://192.168.2.146:8000/health
  - [ ] FastAPI: http://192.168.2.146:8002/health
- [ ] Ran full test suite on Docker deployment
- [ ] Stopped services
  ```bash
  docker-compose down
  ```

## Documentation Review

- [ ] Read [README.md](README.md)
- [ ] Read [DEPLOYMENT.md](DEPLOYMENT.md)
- [ ] Read [TESTING.md](TESTING.md)
- [ ] Read [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [ ] Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
- [ ] Read [ARCHITECTURE.md](ARCHITECTURE.md)
- [ ] Reviewed [swagger.yaml](swagger.yaml)

## Performance Verification

- [ ] Sync operation completes in < 5 seconds
- [ ] Query endpoints respond in < 500ms
- [ ] Update operations complete in < 1 second
- [ ] No memory leaks during extended operation
- [ ] All services restart cleanly

## Security Checklist

### Development
- [x] Debug mode enabled (for development)
- [x] CORS allows all origins (for development)
- [x] Simple database password (for development)

### Production Recommendations
- [ ] Set DEBUG=False
- [ ] Configure specific CORS origins
- [ ] Use strong database password
- [ ] Set strong DJANGO_SECRET_KEY
- [ ] Enable HTTPS/TLS
- [ ] Add authentication to endpoints
- [ ] Implement rate limiting
- [ ] Set up firewall rules
- [ ] Configure backup strategy

## Common Issues Resolution

### Issue: Port already in use
- [ ] Identified process using port
  ```bash
  # Windows
  netstat -ano | findstr :8001
  
  # Linux/Mac
  lsof -i :8001
  ```
- [ ] Killed process or changed port

### Issue: Database connection failed
- [ ] Verified PostgreSQL is running
- [ ] Checked credentials in .env
- [ ] Tested connection manually
  ```bash
  psql -U postgres -d server_management
  ```
- [ ] Verified firewall settings

### Issue: Migrations failed
- [ ] Dropped and recreated database
- [ ] Removed migration files
- [ ] Regenerated migrations
- [ ] Applied migrations

### Issue: Vendor API not responding
- [ ] Checked if Flask is installed
- [ ] Verified port 8000 is available
- [ ] Checked firewall settings
- [ ] Reviewed error logs

## Final Verification

- [ ] All three services running simultaneously
- [ ] Can sync servers from vendor API
- [ ] Can query servers via FastAPI
- [ ] Can update server metadata
- [ ] Can filter queries
- [ ] Admin interface accessible
- [ ] Interactive API docs working
- [ ] No errors in any service logs
- [ ] Database contains correct data
- [ ] All endpoints returning correct responses

## Sign-Off

Installation completed by: ________________
Date: ________________
Time: ________________

Services Status:
- [ ] Vendor API: Running on port 8000
- [ ] Django Backend: Running on port 8001
- [ ] FastAPI: Running on port 8002
- [ ] PostgreSQL: Running on port 5432

All tests passed: [ ] Yes [ ] No

Notes/Issues:
_________________________________________________
_________________________________________________
_________________________________________________

## Next Steps

Now that installation is complete:

1. **Start using the system**
   - Regularly sync from vendor API
   - Query server data as needed
   - Update server metadata

2. **Explore features**
   - Try different filter combinations
   - Use the admin interface
   - Review interactive API docs

3. **Production preparation** (if applicable)
   - Review security checklist
   - Configure production environment
   - Set up monitoring and backups
   - Implement CI/CD pipeline

4. **Learn more**
   - Read through all documentation
   - Experiment with the API
   - Customize for your needs

🎉 **Congratulations! Your Server Management System is ready to use!**
