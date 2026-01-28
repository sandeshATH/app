from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.environ.get("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 days

security = HTTPBearer()

app = FastAPI()
api_router = APIRouter(prefix="/api")

# ============ MODELS ============

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class LeadCreate(BaseModel):
    name: str
    company: str
    email: str
    phone: str
    status: str = "New"  # New, Contacted, Qualified, Lost
    notes: Optional[str] = ""

class LeadUpdate(BaseModel):
    name: Optional[str] = None
    company: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None

class LeadResponse(BaseModel):
    id: str
    name: str
    company: str
    email: str
    phone: str
    status: str
    notes: str
    created_at: datetime
    user_id: str

class DealCreate(BaseModel):
    title: str
    lead_id: Optional[str] = None
    lead_name: str
    company: str
    value: float
    stage: str = "Prospecting"  # Prospecting, Qualified, Proposal, Negotiation, Closed Won, Closed Lost
    expected_close_date: Optional[str] = None
    notes: Optional[str] = ""

class DealUpdate(BaseModel):
    title: Optional[str] = None
    lead_id: Optional[str] = None
    lead_name: Optional[str] = None
    company: Optional[str] = None
    value: Optional[float] = None
    stage: Optional[str] = None
    expected_close_date: Optional[str] = None
    notes: Optional[str] = None

class DealResponse(BaseModel):
    id: str
    title: str
    lead_id: Optional[str]
    lead_name: str
    company: str
    value: float
    stage: str
    expected_close_date: Optional[str]
    notes: str
    created_at: datetime
    user_id: str

class ActivityCreate(BaseModel):
    type: str  # Call, Meeting, Email, Note
    title: str
    description: str
    related_to: str  # "lead" or "deal"
    related_id: str
    related_name: str

class ActivityResponse(BaseModel):
    id: str
    type: str
    title: str
    description: str
    related_to: str
    related_id: str
    related_name: str
    created_at: datetime
    user_id: str

class DashboardStats(BaseModel):
    total_leads: int
    total_deals: int
    total_deal_value: float
    active_deals: int
    closed_won_deals: int
    recent_activities: List[ActivityResponse]

# ============ AUTHENTICATION FUNCTIONS ============

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if user is None:
        raise credentials_exception
    return user

# ============ AUTHENTICATION ENDPOINTS ============

@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    hashed_password = get_password_hash(user_data.password)
    user_dict = {
        "email": user_data.email,
        "name": user_data.name,
        "password": hashed_password,
        "created_at": datetime.utcnow()
    }
    result = await db.users.insert_one(user_dict)
    user_id = str(result.inserted_id)
    
    # Create token
    access_token = create_access_token(data={"sub": user_id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user_data.email,
            "name": user_data.name
        }
    }

@api_router.post("/auth/login", response_model=Token)
async def login(user_data: UserLogin):
    user = await db.users.find_one({"email": user_data.email})
    if not user or not verify_password(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    user_id = str(user["_id"])
    access_token = create_access_token(data={"sub": user_id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user["email"],
            "name": user["name"]
        }
    }

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "id": str(current_user["_id"]),
        "email": current_user["email"],
        "name": current_user["name"]
    }

# ============ LEAD ENDPOINTS ============

@api_router.post("/leads", response_model=LeadResponse)
async def create_lead(lead_data: LeadCreate, current_user: dict = Depends(get_current_user)):
    lead_dict = lead_data.dict()
    lead_dict["user_id"] = str(current_user["_id"])
    lead_dict["created_at"] = datetime.utcnow()
    
    result = await db.leads.insert_one(lead_dict)
    lead_dict["id"] = str(result.inserted_id)
    return lead_dict

@api_router.get("/leads", response_model=List[LeadResponse])
async def get_leads(current_user: dict = Depends(get_current_user), search: Optional[str] = None):
    query = {"user_id": str(current_user["_id"])}
    
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"company": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}}
        ]
    
    leads = await db.leads.find(query).sort("created_at", -1).to_list(1000)
    return [{**lead, "id": str(lead["_id"])} for lead in leads]

@api_router.get("/leads/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: str, current_user: dict = Depends(get_current_user)):
    lead = await db.leads.find_one({"_id": ObjectId(lead_id), "user_id": str(current_user["_id"])})
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return {**lead, "id": str(lead["_id"])}

@api_router.put("/leads/{lead_id}", response_model=LeadResponse)
async def update_lead(lead_id: str, lead_data: LeadUpdate, current_user: dict = Depends(get_current_user)):
    update_data = {k: v for k, v in lead_data.dict().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.leads.update_one(
        {"_id": ObjectId(lead_id), "user_id": str(current_user["_id"])},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    return {**lead, "id": str(lead["_id"])}

@api_router.delete("/leads/{lead_id}")
async def delete_lead(lead_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.leads.delete_one({"_id": ObjectId(lead_id), "user_id": str(current_user["_id"])})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Lead not found")
    return {"message": "Lead deleted successfully"}

# ============ DEAL ENDPOINTS ============

@api_router.post("/deals", response_model=DealResponse)
async def create_deal(deal_data: DealCreate, current_user: dict = Depends(get_current_user)):
    deal_dict = deal_data.dict()
    deal_dict["user_id"] = str(current_user["_id"])
    deal_dict["created_at"] = datetime.utcnow()
    
    result = await db.deals.insert_one(deal_dict)
    deal_dict["id"] = str(result.inserted_id)
    return deal_dict

@api_router.get("/deals", response_model=List[DealResponse])
async def get_deals(current_user: dict = Depends(get_current_user), stage: Optional[str] = None, search: Optional[str] = None):
    query = {"user_id": str(current_user["_id"])}
    
    if stage:
        query["stage"] = stage
    
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"lead_name": {"$regex": search, "$options": "i"}},
            {"company": {"$regex": search, "$options": "i"}}
        ]
    
    deals = await db.deals.find(query).sort("created_at", -1).to_list(1000)
    return [{**deal, "id": str(deal["_id"])} for deal in deals]

@api_router.get("/deals/{deal_id}", response_model=DealResponse)
async def get_deal(deal_id: str, current_user: dict = Depends(get_current_user)):
    deal = await db.deals.find_one({"_id": ObjectId(deal_id), "user_id": str(current_user["_id"])})
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    return {**deal, "id": str(deal["_id"])}

@api_router.put("/deals/{deal_id}", response_model=DealResponse)
async def update_deal(deal_id: str, deal_data: DealUpdate, current_user: dict = Depends(get_current_user)):
    update_data = {k: v for k, v in deal_data.dict().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.deals.update_one(
        {"_id": ObjectId(deal_id), "user_id": str(current_user["_id"])},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Deal not found")
    
    deal = await db.deals.find_one({"_id": ObjectId(deal_id)})
    return {**deal, "id": str(deal["_id"])}

@api_router.delete("/deals/{deal_id}")
async def delete_deal(deal_id: str, current_user: dict = Depends(get_current_user)):
    result = await db.deals.delete_one({"_id": ObjectId(deal_id), "user_id": str(current_user["_id"])})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Deal not found")
    return {"message": "Deal deleted successfully"}

# ============ ACTIVITY ENDPOINTS ============

@api_router.post("/activities", response_model=ActivityResponse)
async def create_activity(activity_data: ActivityCreate, current_user: dict = Depends(get_current_user)):
    activity_dict = activity_data.dict()
    activity_dict["user_id"] = str(current_user["_id"])
    activity_dict["created_at"] = datetime.utcnow()
    
    result = await db.activities.insert_one(activity_dict)
    activity_dict["id"] = str(result.inserted_id)
    return activity_dict

@api_router.get("/activities", response_model=List[ActivityResponse])
async def get_activities(current_user: dict = Depends(get_current_user), related_id: Optional[str] = None):
    query = {"user_id": str(current_user["_id"])}
    
    if related_id:
        query["related_id"] = related_id
    
    activities = await db.activities.find(query).sort("created_at", -1).to_list(1000)
    return [{**activity, "id": str(activity["_id"])} for activity in activities]

# ============ DASHBOARD ENDPOINT ============

@api_router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard(current_user: dict = Depends(get_current_user)):
    user_id = str(current_user["_id"])
    
    # Get counts
    total_leads = await db.leads.count_documents({"user_id": user_id})
    total_deals = await db.deals.count_documents({"user_id": user_id})
    
    # Get deal stats
    deals = await db.deals.find({"user_id": user_id}).to_list(1000)
    total_deal_value = sum(deal.get("value", 0) for deal in deals)
    active_deals = sum(1 for deal in deals if deal.get("stage") not in ["Closed Won", "Closed Lost"])
    closed_won_deals = sum(1 for deal in deals if deal.get("stage") == "Closed Won")
    
    # Get recent activities
    activities = await db.activities.find({"user_id": user_id}).sort("created_at", -1).limit(10).to_list(10)
    recent_activities = [{**activity, "id": str(activity["_id"])} for activity in activities]
    
    return {
        "total_leads": total_leads,
        "total_deals": total_deals,
        "total_deal_value": total_deal_value,
        "active_deals": active_deals,
        "closed_won_deals": closed_won_deals,
        "recent_activities": recent_activities
    }

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
