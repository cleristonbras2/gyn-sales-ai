from pydantic import BaseModel, EmailStr, Field
from decimal import Decimal
class Register(BaseModel): organization_name: str=Field(min_length=2,max_length=200); name: str=Field(min_length=2,max_length=200); email: EmailStr; password: str=Field(min_length=10,max_length=128)
class Login(BaseModel): email: EmailStr; password: str
class ProductIn(BaseModel): name: str; description: str=""; price: Decimal=Field(ge=0, max_digits=12, decimal_places=2); active: bool=True
class CampaignIn(BaseModel): name: str; channel: str="outro"; status: str="draft"
class LeadIn(BaseModel): name: str; email: EmailStr; phone: str=""; status: str="new"; source: str="direct"; campaign_id: str|None=None; product_id: str|None=None
class UserCreate(BaseModel): name: str=Field(min_length=2,max_length=200); email: EmailStr; password: str=Field(min_length=10,max_length=128); role_name: str="Visualizador"
class UserState(BaseModel): active: bool
