from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from app.db import get_db
from app.core.config import settings
from app.core.security import hash_password, verify_password, token_for
from app.models import Organization, User, Product, Campaign, Lead, Role, Permission, AuditLog
from app.schemas import Register, Login, ProductIn, CampaignIn, LeadIn, UserCreate, UserState

router=APIRouter(); bearer=HTTPBearer()
def current_user(auth: HTTPAuthorizationCredentials=Depends(bearer),db: Session=Depends(get_db)):
    try: payload=jwt.decode(auth.credentials,settings.jwt_secret,algorithms=["HS256"]); user=db.get(User,payload.get("sub"))
    except JWTError: user=None
    if not user or not user.active: raise HTTPException(401,"Sessão inválida")
    return user
def audit(db,user,action,kind,obj):
    db.add(AuditLog(organization_id=user.organization_id,user_id=user.id,action=action,entity_type=kind,entity_id=obj.id)); db.commit()
def asdict(obj, fields): return {f:getattr(obj,f) for f in fields} | {"id":obj.id}
def need(code):
    def check(user:User=Depends(current_user)):
        if not any(code==p.code for role in user.roles for p in role.permissions):
            raise HTTPException(403,"Permissão insuficiente")
    return check

@router.post('/auth/register')
def register(data:Register,db:Session=Depends(get_db)):
    if db.query(User).filter(User.email==data.email).first(): raise HTTPException(409,"E-mail já cadastrado")
    org=Organization(name=data.organization_name); db.add(org); db.flush()
    user=User(organization_id=org.id,email=data.email,name=data.name,password_hash=hash_password(data.password)); db.add(user); db.flush()
    role=Role(organization_id=org.id,name="Administrador"); perms=[]
    for code in ("products:write","campaigns:write","leads:write","users:manage"):
        perm=db.query(Permission).filter_by(code=code).first()
        if not perm: perm=Permission(code=code,description=code); db.add(perm); db.flush()
        perms.append(perm)
    role.permissions=perms; user.roles=[role]; db.commit()
    return {"access_token":token_for(user.id,org.id),"token_type":"bearer","user":{"id":user.id,"name":user.name,"email":user.email,"organization":org.name}}
@router.post('/auth/login')
def login(data:Login,db:Session=Depends(get_db)):
    user=db.query(User).filter_by(email=data.email,active=True).first()
    if not user or not verify_password(data.password,user.password_hash): raise HTTPException(401,"E-mail ou senha inválidos")
    return {"access_token":token_for(user.id,user.organization_id),"token_type":"bearer","user":{"id":user.id,"name":user.name,"email":user.email,"organization":user.organization.name}}
@router.post('/auth/logout')
def logout(user:User=Depends(current_user)): return {"ok":True}

def crud_routes(kind, model, schema, fields):
    @router.get('/'+kind)
    def listing(user:User=Depends(current_user),db:Session=Depends(get_db)):
        return [asdict(o,fields) for o in db.query(model).filter_by(organization_id=user.organization_id).all()]
    @router.post('/'+kind)
    def create(data:schema,user:User=Depends(current_user),db:Session=Depends(get_db),_:None=Depends(need(kind+':write'))):
        obj=model(organization_id=user.organization_id,**data.model_dump()); db.add(obj); db.commit(); audit(db,user,'create',kind,obj); return asdict(obj,fields)
    @router.put('/'+kind+'/{id}')
    def update(id:str,data:schema,user:User=Depends(current_user),db:Session=Depends(get_db),_:None=Depends(need(kind+':write'))):
        obj=db.query(model).filter_by(id=id,organization_id=user.organization_id).first()
        if not obj: raise HTTPException(404,"Registro não encontrado")
        for k,v in data.model_dump().items(): setattr(obj,k,v)
        db.commit(); audit(db,user,'update',kind,obj); return asdict(obj,fields)
    return listing
crud_routes('products',Product,ProductIn,['name','description','price','active'])
crud_routes('campaigns',Campaign,CampaignIn,['name','channel','status','archived'])
crud_routes('leads',Lead,LeadIn,['name','email','phone','status','source'])

@router.delete('/products/{id}')
def deactivate_product(id:str,user:User=Depends(current_user),db:Session=Depends(get_db),_:None=Depends(need('products:write'))):
    obj=db.query(Product).filter_by(id=id,organization_id=user.organization_id).first()
    if not obj: raise HTTPException(404,"Produto não encontrado")
    obj.active=False; db.commit(); audit(db,user,'deactivate','products',obj); return {"ok":True}
@router.delete('/campaigns/{id}')
def archive_campaign(id:str,user:User=Depends(current_user),db:Session=Depends(get_db),_:None=Depends(need('campaigns:write'))):
    obj=db.query(Campaign).filter_by(id=id,organization_id=user.organization_id).first()
    if not obj: raise HTTPException(404,"Campanha não encontrada")
    obj.archived=True; db.commit(); audit(db,user,'archive','campaigns',obj); return {"ok":True}
@router.get('/dashboard')
def dashboard(user:User=Depends(current_user),db:Session=Depends(get_db)):
    return {"revenue":None,"investment":None,"visitors":None,"leads":db.query(Lead).filter_by(organization_id=user.organization_id).count(),"sales":None,"conversion_rate":None,"cac":None,"roas":None,"roi":None,"average_ticket":None,"active_campaigns":db.query(Campaign).filter_by(organization_id=user.organization_id,status='active',archived=False).count(),"published_funnels":None,"note":"Receita, visitas, vendas e taxas indisponíveis até a implementação desses módulos."}
@router.get('/users')
def users(user:User=Depends(current_user),db:Session=Depends(get_db),_:None=Depends(need('users:manage'))):
    return [{"id":u.id,"name":u.name,"email":u.email,"active":u.active,"roles":[r.name for r in u.roles]} for u in db.query(User).filter_by(organization_id=user.organization_id).all()]
@router.post('/users')
def create_user(data:UserCreate,user:User=Depends(current_user),db:Session=Depends(get_db),_:None=Depends(need('users:manage'))):
    if db.query(User).filter_by(organization_id=user.organization_id,email=data.email).first(): raise HTTPException(409,'E-mail já cadastrado nesta organização')
    role=db.query(Role).filter_by(organization_id=user.organization_id,name=data.role_name).first()
    if not role:
        if data.role_name!='Visualizador': raise HTTPException(400,'Papel inválido')
        role=Role(organization_id=user.organization_id,name='Visualizador'); db.add(role); db.flush()
    obj=User(organization_id=user.organization_id,email=data.email,name=data.name,password_hash=hash_password(data.password),roles=[role]); db.add(obj); db.commit(); audit(db,user,'create','users',obj)
    return {"id":obj.id,"name":obj.name,"email":obj.email,"active":obj.active,"roles":[role.name]}
@router.patch('/users/{id}')
def set_user_state(id:str,data:UserState,user:User=Depends(current_user),db:Session=Depends(get_db),_:None=Depends(need('users:manage'))):
    obj=db.query(User).filter_by(id=id,organization_id=user.organization_id).first()
    if not obj: raise HTTPException(404,'Usuário não encontrado')
    if obj.id==user.id and not data.active: raise HTTPException(400,'Não é possível desativar o próprio usuário')
    obj.active=data.active; db.commit(); audit(db,user,'update','users',obj)
    return {"id":obj.id,"name":obj.name,"email":obj.email,"active":obj.active,"roles":[r.name for r in obj.roles]}
