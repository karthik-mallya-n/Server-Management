"""
FastAPI service for querying server data
Port: 8002
"""
from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DATABASE_URL = f"postgresql://{os.getenv('DB_USER', 'postgres')}:" \
               f"{os.getenv('DB_PASSWORD', 'postgres')}@" \
               f"{os.getenv('DB_HOST', 'localhost')}:" \
               f"{os.getenv('DB_PORT', '5432')}/" \
               f"{os.getenv('DB_NAME', 'server_management')}"

# SQLAlchemy setup
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# SQLAlchemy Models
class TeamModel(Base):
    __tablename__ = 'teams'
    
    team_id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    
    servers = relationship("ServerModel", back_populates="team")


class ServerModel(Base):
    __tablename__ = 'servers'
    
    id = Column(Integer, primary_key=True, index=True)
    server_id = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(100), nullable=False)
    rack_id = Column(String(50), nullable=False)
    rack_name = Column(String(255), nullable=False)
    ip_address = Column(String(50), nullable=False)
    region = Column(String(100), nullable=False)
    tag = Column(String(100), nullable=False)
    cpu = Column(Integer, nullable=False)
    memory = Column(Integer, nullable=False)
    storage = Column(Integer, nullable=False)
    created_date = Column(DateTime, nullable=False)
    updated_date = Column(DateTime, nullable=False)
    engaged_upto = Column(DateTime, nullable=True)
    vendor = Column(String(50), nullable=False)
    environment = Column(String(50), nullable=False)
    team_id = Column(Integer, ForeignKey('teams.team_id'), nullable=True)
    synced_at = Column(DateTime)
    internal_created_at = Column(DateTime)
    
    team = relationship("TeamModel", back_populates="servers")


# Pydantic Models
class TeamResponse(BaseModel):
    name: str
    
    class Config:
        from_attributes = True


class ServerListResponse(BaseModel):
    id: str
    name: str
    status: str
    region: str
    ip_address: str
    vendor: str
    environment: str
    team: Optional[TeamResponse] = None
    
    class Config:
        from_attributes = True


class ServerDetailResponse(BaseModel):
    id: int
    name: str
    status: str
    region: str
    ip_address: str
    vendor: str
    environment: str
    team_name: Optional[str] = None
    
    class Config:
        from_attributes = True


# FastAPI app
app = FastAPI(
    title="Server Management Query API",
    description="FastAPI service for querying server data from PostgreSQL",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Helper function to determine server status
def get_server_status(engaged_upto: Optional[datetime]) -> str:
    """Determine server status based on engagement date"""
    if engaged_upto:
        if engaged_upto > datetime.now(engaged_upto.tzinfo):
            return "active"
        else:
            return "expired"
    return "active"


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "service": "Server Management Query API",
        "version": "1.0.0",
        "endpoints": {
            "list_servers": "/api/servers",
            "get_server": "/api/servers/{server_id}",
            "docs": "/docs"
        }
    }


@app.get("/api/servers", response_model=List[ServerListResponse])
def list_servers(
    vendor: Optional[str] = Query(None, description="Filter by vendor"),
    environment: Optional[str] = Query(None, description="Filter by environment"),
    team: Optional[str] = Query(None, description="Filter by team name"),
    db: Session = Depends(get_db)
):
    """
    List all servers from database with optional filtering
    
    Supports filtering by:
    - vendor: Cloud provider (AWS, AZURE, GCP, etc.)
    - environment: Environment type (PRODUCTION, STAGING, etc.)
    - team: Team name
    """
    try:
        query = db.query(ServerModel)
        
        # Apply filters
        if vendor:
            query = query.filter(ServerModel.vendor == vendor.upper())
        if environment:
            query = query.filter(ServerModel.environment == environment.upper())
        if team:
            query = query.join(TeamModel).filter(TeamModel.name == team)
        
        servers = query.all()
        
        # Transform to response model
        response = []
        for server in servers:
            team_data = None
            if server.team:
                team_data = TeamResponse(name=server.team.name)
            
            response.append(ServerListResponse(
                id=server.server_id,
                name=server.name,
                status=get_server_status(server.engaged_upto),
                region=server.region,
                ip_address=server.ip_address,
                vendor=server.vendor,
                environment=server.environment,
                team=team_data
            ))
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "InternalServerError",
                "message": f"An unexpected error occurred while querying the database: {str(e)}"
            }
        )


@app.get("/api/servers/{server_id}", response_model=ServerDetailResponse)
def get_server(server_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific server by ID (primary key)
    """
    try:
        server = db.query(ServerModel).filter(ServerModel.id == server_id).first()
        
        if not server:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "NotFoundError",
                    "message": f"Server with the specified ID was not found"
                }
            )
        
        team_name = server.team.name if server.team else None
        
        return ServerDetailResponse(
            id=server.id,
            name=server.name,
            status=get_server_status(server.engaged_upto),
            region=server.region,
            ip_address=server.ip_address,
            vendor=server.vendor,
            environment=server.environment,
            team_name=team_name
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "InternalServerError",
                "message": f"An unexpected error occurred while retrieving server information: {str(e)}"
            }
        )


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "FastAPI Query Service"}


if __name__ == "__main__":
    import uvicorn
    print("Starting FastAPI Query Service on port 8002...")
    print("API Documentation: http://192.168.2.146:8002/docs")
    uvicorn.run(app, host="0.0.0.0", port=8002)
