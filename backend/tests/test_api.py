import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.db import Base, get_db

@pytest.fixture
def client():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    TestingSession=sessionmaker(bind=engine,autoflush=False,autocommit=False)
    Base.metadata.create_all(engine)
    def override():
        db=TestingSession()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db]=override
    with TestClient(app) as c: yield c
    app.dependency_overrides.clear(); Base.metadata.drop_all(engine)

def register(c,email='owner@example.com'):
    return c.post('/api/v1/auth/register',json={'organization_name':'Empresa Teste','name':'Admin Teste','email':email,'password':'SenhaForte123!'})

def test_auth_product_crud_and_org_isolation(client):
    r=register(client); assert r.status_code==200
    token=r.json()['access_token']; headers={'Authorization':f'Bearer {token}'}
    made=client.post('/api/v1/products',headers=headers,json={'name':'Plano A','price':49.9}); assert made.status_code==200
    assert len(client.get('/api/v1/products',headers=headers).json())==1
    assert client.get('/api/v1/dashboard',headers=headers).json()['leads']==0
    assert client.post('/api/v1/products',json={'name':'No token','price':5}).status_code==401
    assert client.post('/api/v1/auth/login',json={'email':'owner@example.com','password':'SenhaForte123!'}).status_code==200

def test_user_only_sees_own_organization(client):
    a=register(client,'a@example.com').json()['access_token']; b=register(client,'b@example.com').json()['access_token']
    client.post('/api/v1/products',headers={'Authorization':f'Bearer {a}'},json={'name':'A','price':1})
    assert client.get('/api/v1/products',headers={'Authorization':f'Bearer {b}'}).json()==[]

def test_admin_can_manage_org_users(client):
    token=register(client).json()['access_token']; headers={'Authorization':f'Bearer {token}'}
    created=client.post('/api/v1/users',headers=headers,json={'name':'Leitor Um','email':'reader@example.com','password':'LeitorSenha123!','role_name':'Visualizador'})
    assert created.status_code==200 and created.json()['roles']==['Visualizador']
    assert client.get('/api/v1/users',headers=headers).status_code==200
    assert client.patch('/api/v1/users/'+created.json()['id'],headers=headers,json={'active':False}).status_code==200
