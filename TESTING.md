# API Testing Guide

## Prerequisites
Ensure all services are running:
- Vendor API: http://192.168.2.146:8000
- Django Backend: http://192.168.2.146:8001
- FastAPI: http://192.168.2.146:8002

## Testing Flow

### 1. Test Vendor API (Port 8000)

```bash
# Get all servers from vendor API
curl http://192.168.2.146:8000/external/servers

# Health check
curl http://192.168.2.146:8000/health
```

### 2. Sync Servers from Vendor API to Database (Port 8001)

```bash
# Trigger synchronization
curl -X POST http://192.168.2.146:8001/server/sync

# Expected response:
# {
#   "status": "success",
#   "message": "Synchronization completed successfully",
#   "created": 20,
#   "updated": 0,
#   "deleted": 0
# }
```

### 3. Update Server Information (Port 8001)

```bash
# Update server with ID 1
curl -X PUT http://192.168.2.146:8001/server/update \
  -H "Content-Type: application/json" \
  -d '{
    "server_id": 1,
    "vendor_name": "AWS",
    "team_name": "DevOps",
    "environment": "PRODUCTION",
    "tag": "production"
  }'

# Expected response:
# {
#   "message": "server with id 1 updated successfully"
# }
```

### 4. Query Servers via FastAPI (Port 8002)

```bash
# List all servers
curl http://192.168.2.146:8002/api/servers

# Filter by vendor
curl http://192.168.2.146:8002/api/servers?vendor=AWS

# Filter by environment
curl http://192.168.2.146:8002/api/servers?environment=PRODUCTION

# Filter by team
curl http://192.168.2.146:8002/api/servers?team=DevOps

# Get specific server by ID
curl http://192.168.2.146:8002/api/servers/1
```

## Using Postman

### Collection Setup

1. **Import Swagger**: Import `swagger.yaml` into Postman
2. **Set Base URLs**:
   - Vendor API: `http://192.168.2.146:8000`
   - Django: `http://192.168.2.146:8001`
   - FastAPI: `http://192.168.2.146:8002`

### Test Sequence

1. **GET Vendor Servers**: `GET http://192.168.2.146:8000/external/servers`
2. **Sync to Database**: `POST http://192.168.2.146:8001/server/sync`
3. **Query from Database**: `GET http://192.168.2.146:8002/api/servers`
4. **Update Server**: `PUT http://192.168.2.146:8001/server/update`
5. **Verify Update**: `GET http://192.168.2.146:8002/api/servers/1`

## FastAPI Interactive Documentation

Visit: http://192.168.2.146:8002/docs

This provides:
- Interactive API documentation
- Try-it-out functionality
- Schema definitions
- Response examples

## Testing Sync Behavior

### Initial Sync
```bash
curl -X POST http://192.168.2.146:8001/server/sync
# Response: created: 20, updated: 0, deleted: 0
```

### Second Sync (No Changes)
```bash
curl -X POST http://192.168.2.146:8001/server/sync
# Response: created: 0, updated: 20, deleted: 0
```

### Third Sync (After Manual Server Addition)
If you manually add a server to the database that doesn't exist in vendor API:
```bash
curl -X POST http://192.168.2.146:8001/server/sync
# Response: created: 0, updated: 20, deleted: 1
# The manually added server will be deleted
```

## Error Scenarios

### Invalid Vendor Name
```bash
curl -X PUT http://192.168.2.146:8001/server/update \
  -H "Content-Type: application/json" \
  -d '{
    "server_id": 1,
    "vendor_name": "INVALID"
  }'
# Expected: 400 Bad Request with validation error
```

### Non-existent Server
```bash
curl -X PUT http://192.168.2.146:8001/server/update \
  -H "Content-Type: application/json" \
  -d '{
    "server_id": 99999,
    "vendor_name": "AWS"
  }'
# Expected: 404 Not Found
```

### Server Not Found in FastAPI
```bash
curl http://192.168.2.146:8002/api/servers/99999
# Expected: 404 Not Found
```

## Database Verification

### Using psql
```bash
# Connect to database
psql -U postgres -d server_management

# Check teams
SELECT * FROM teams;

# Check servers
SELECT id, server_id, name, vendor, environment, team_id FROM servers;

# Check server count
SELECT COUNT(*) FROM servers;

# Check servers by vendor
SELECT vendor, COUNT(*) FROM servers GROUP BY vendor;
```

## Performance Testing

### Load Test Sync Endpoint
```bash
# Install Apache Bench
# Run 100 requests with 10 concurrent
ab -n 100 -c 10 http://192.168.2.146:8001/server/sync
```

### Load Test Query Endpoint
```bash
ab -n 1000 -c 50 http://192.168.2.146:8002/api/servers
```
