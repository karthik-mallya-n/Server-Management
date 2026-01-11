# Architecture Diagram

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        SERVER MANAGEMENT SYSTEM                      │
└─────────────────────────────────────────────────────────────────────┘

                              ┌───────────┐
                              │   User    │
                              └─────┬─────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
                    ▼               ▼               ▼
         ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
         │  Vendor API  │  │   Django     │  │   FastAPI    │
         │  (Port 8000) │  │  (Port 8001) │  │  (Port 8002) │
         └──────────────┘  └──────┬───────┘  └──────┬───────┘
                │                  │                  │
                │     GET          │                  │ SELECT
                │   /external/     │   INSERT         │
                │    servers       │   UPDATE         │
                └─────────────────►│   DELETE         ◄────────┘
                                   │                  
                                   ▼                  
                          ┌────────────────┐         
                          │   PostgreSQL   │         
                          │    Database    │         
                          └────────────────┘         


┌─────────────────────────────────────────────────────────────────────┐
│                           DATA FLOW                                  │
└─────────────────────────────────────────────────────────────────────┘

Step 1: User triggers sync
   User ──POST /server/sync──► Django Backend

Step 2: Django fetches vendor data
   Django ──GET /external/servers──► Vendor API
   
Step 3: Vendor responds with server list
   Vendor API ──JSON Server Data──► Django

Step 4: Django synchronizes with database
   Django ──CREATE/UPDATE/DELETE──► PostgreSQL
   
   • Creates servers not in DB
   • Updates existing servers
   • Deletes servers not in vendor API

Step 5: User queries server data
   User ──GET /api/servers──► FastAPI

Step 6: FastAPI queries database
   FastAPI ──SELECT──► PostgreSQL

Step 7: Results returned
   PostgreSQL ──Server Data──► FastAPI ──JSON──► User


┌─────────────────────────────────────────────────────────────────────┐
│                        DATABASE SCHEMA                               │
└─────────────────────────────────────────────────────────────────────┘

┌────────────────────┐
│      teams         │
├────────────────────┤
│ id (PK)            │
│ name (UNIQUE)      │
│ description        │
│ created_at         │
│ updated_at         │
└──────────┬─────────┘
           │ 1
           │
           │ N
┌──────────┴─────────┐
│     servers        │
├────────────────────┤
│ id (PK)            │
│ server_id (UNIQUE) │◄─── External ID from vendor
│ name               │
│ type               │
│ rack_id            │
│ rack_name          │
│ ip_address         │
│ region             │
│ tag                │
│ cpu                │
│ memory             │
│ storage            │
│ created_date       │
│ updated_date       │
│ engaged_upto       │
│ vendor (ENUM)      │◄─── AWS, AZURE, GCP, etc.
│ environment (ENUM) │◄─── PRODUCTION, STAGING, etc.
│ team_id (FK)       │───► References teams.id
│ synced_at          │
│ internal_created_at│
└────────────────────┘


┌─────────────────────────────────────────────────────────────────────┐
│                        COMPONENT DETAILS                             │
└─────────────────────────────────────────────────────────────────────┘

╔════════════════════════════════════════════════════════════════════╗
║                         VENDOR API (8000)                           ║
╠════════════════════════════════════════════════════════════════════╣
║ Technology:  Flask                                                  ║
║ Purpose:     Mock external cloud provider API                      ║
║                                                                     ║
║ Endpoints:                                                          ║
║   GET  /external/servers  → Returns 20 mock servers                ║
║   GET  /health           → Health check                            ║
║                                                                     ║
║ Data Format: JSON with all required server fields                  ║
╚════════════════════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════════════════════╗
║                      DJANGO BACKEND (8001)                          ║
╠════════════════════════════════════════════════════════════════════╣
║ Technology:  Django 5.0 + Django REST Framework                    ║
║ Purpose:     Synchronization and data management                   ║
║                                                                     ║
║ Endpoints:                                                          ║
║   POST /server/sync   → Sync with vendor API                       ║
║   PUT  /server/update → Update server metadata                     ║
║   GET  /admin/        → Django admin interface                     ║
║                                                                     ║
║ Features:                                                           ║
║   • Master Team table (default: INFRA)                             ║
║   • Vendor enum (8 providers)                                      ║
║   • Environment enum (5 types)                                     ║
║   • Complete CRUD operations                                       ║
║   • Transaction support                                            ║
╚════════════════════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════════════════════╗
║                        FASTAPI (8002)                               ║
╠════════════════════════════════════════════════════════════════════╣
║ Technology:  FastAPI + SQLAlchemy                                  ║
║ Purpose:     User-facing query API                                 ║
║                                                                     ║
║ Endpoints:                                                          ║
║   GET /api/servers          → List all (with filters)              ║
║   GET /api/servers/{id}     → Get specific server                  ║
║   GET /docs                 → Interactive docs                     ║
║   GET /health               → Health check                         ║
║                                                                     ║
║ Filters:                                                            ║
║   ?vendor=AWS               → Filter by vendor                     ║
║   ?environment=PRODUCTION   → Filter by environment                ║
║   ?team=DevOps              → Filter by team                       ║
╚════════════════════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════════════════════╗
║                       POSTGRESQL DATABASE                           ║
╠════════════════════════════════════════════════════════════════════╣
║ Version:     PostgreSQL 15+                                        ║
║ Database:    server_management                                     ║
║                                                                     ║
║ Tables:                                                             ║
║   • teams    - Master team table                                   ║
║   • servers  - Server data with FK to teams                        ║
║                                                                     ║
║ Features:                                                           ║
║   • Foreign key relationships                                      ║
║   • Indexes on: server_id, vendor, environment, region             ║
║   • Transaction support                                            ║
║   • Data integrity constraints                                     ║
╚════════════════════════════════════════════════════════════════════╝


┌─────────────────────────────────────────────────────────────────────┐
│                         DEPLOYMENT OPTIONS                           │
└─────────────────────────────────────────────────────────────────────┘

Option 1: Docker Compose (Recommended)
┌────────────────────────────────────────┐
│  docker-compose up -d                  │
│  • All services in containers          │
│  • Automated networking                │
│  • Health checks configured            │
│  • Volumes for data persistence        │
└────────────────────────────────────────┘

Option 2: Manual Windows
┌────────────────────────────────────────┐
│  setup.bat                             │
│  start_services.bat                    │
│  • 3 separate cmd windows              │
│  • Manual service management           │
└────────────────────────────────────────┘

Option 3: Manual Linux/Mac
┌────────────────────────────────────────┐
│  ./setup.sh                            │
│  ./start_services.sh                   │
│  • Background processes                │
│  • Process ID tracking                 │
└────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────┐
│                         SYNC ALGORITHM                               │
└─────────────────────────────────────────────────────────────────────┘

1. Fetch vendor_servers from Vendor API
   └─► GET http://vendor-api:8000/external/servers

2. Get existing_servers from Database
   └─► SELECT server_id FROM servers

3. Calculate differences:
   new_servers = vendor_servers - existing_servers
   removed_servers = existing_servers - vendor_servers
   common_servers = vendor_servers ∩ existing_servers

4. Perform operations:
   ┌─► CREATE: Insert new_servers
   ├─► UPDATE: Refresh common_servers
   └─► DELETE: Remove removed_servers

5. Return statistics:
   {
     created: count(new_servers),
     updated: count(common_servers),
     deleted: count(removed_servers)
   }

Result: Database = Exact mirror of Vendor API


┌─────────────────────────────────────────────────────────────────────┐
│                      NETWORK TOPOLOGY                                │
└─────────────────────────────────────────────────────────────────────┘

                    ┌─────────────────────┐
                    │    192.168.2.146    │
                    │      (Host IP)      │
                    └──────────┬──────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
    Port 8000              Port 8001             Port 8002
        │                      │                      │
  ┌─────▼─────┐         ┌─────▼─────┐         ┌─────▼─────┐
  │  Vendor   │         │  Django   │         │  FastAPI  │
  │    API    │         │  Backend  │         │  Service  │
  └───────────┘         └─────┬─────┘         └─────┬─────┘
                              │                      │
                              │      Port 5432       │
                              │          │           │
                              └──────────┼───────────┘
                                         │
                                  ┌──────▼──────┐
                                  │  PostgreSQL │
                                  │  Database   │
                                  └─────────────┘


┌─────────────────────────────────────────────────────────────────────┐
│                         TECHNOLOGY STACK                             │
└─────────────────────────────────────────────────────────────────────┘

┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│ Vendor API    │  │ Django        │  │ FastAPI       │
├───────────────┤  ├───────────────┤  ├───────────────┤
│ • Flask 3.0   │  │ • Django 5.0  │  │ • FastAPI     │
│ • Python 3.11 │  │ • DRF 3.14    │  │ • SQLAlchemy  │
│               │  │ • psycopg2    │  │ • Uvicorn     │
│               │  │ • requests    │  │ • Pydantic    │
└───────────────┘  └───────────────┘  └───────────────┘
                            │
                   ┌────────▼────────┐
                   │  PostgreSQL 15  │
                   │   • ACID        │
                   │   • Relational  │
                   │   • Indexed     │
                   └─────────────────┘
