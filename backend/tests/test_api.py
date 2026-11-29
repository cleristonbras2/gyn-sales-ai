import pytest
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.db import Base, get_db

@pytest.fixture
def client():
    test_url=os.getenv('TEST_DATABASE_URL','sqlite://')
    sqlite=test_url.startswith('sqlite:')
    engine=create_engine(test_url,**({'connect_args':{'check_same_thread':False},'poolclass':StaticPool} if sqlite else {}))
    Base.metadata.drop_all(engine)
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

def test_full_crud_and_dashboard_filters(client):
    owner = register(client, 'crud@example.com').json()
    headers = {'Authorization': f"Bearer {owner['access_token']}"}
    product = client.post('/api/v1/products', headers=headers, json={'name':'TESTE Etapa 01 Produto','price':'125.50'}).json()
    assert product['price'] == 125.5
    product_edit = client.put(f"/api/v1/products/{product['id']}", headers=headers, json={'name':'TESTE Etapa 01 Produto Editado','price':'130.00','active':True}).json()
    assert product_edit['name'].endswith('Editado')
    campaign = client.post('/api/v1/campaigns', headers=headers, json={'name':'TESTE Etapa 01 Campanha','channel':'email','status':'active'}).json()
    campaign_edit = client.put(f"/api/v1/campaigns/{campaign['id']}", headers=headers, json={'name':'TESTE Etapa 01 Campanha Editada','channel':'email','status':'active'}).json()
    assert campaign_edit['name'].endswith('Editada')
    lead = client.post('/api/v1/leads', headers=headers, json={'name':'TESTE Etapa 01 Lead','email':'lead-test@example.com','campaign_id':campaign['id'],'product_id':product['id']}).json()
    assert lead['campaign_id'] == campaign['id'] and lead['product_id'] == product['id']
    lead_edit = client.put(f"/api/v1/leads/{lead['id']}", headers=headers, json={'name':'TESTE Etapa 01 Lead Editado','email':'lead-test@example.com','campaign_id':campaign['id'],'product_id':product['id']}).json()
    assert lead_edit['name'].endswith('Editado')
    dashboard = client.get('/api/v1/dashboard?campaign_id='+campaign['id']+'&product_id='+product['id']+'&channel=email', headers=headers)
    assert dashboard.status_code == 200
    assert dashboard.json()['leads'] == 1 and dashboard.json()['active_campaigns'] == 1
    assert client.get('/api/v1/dashboard?start_date=2000-01-01&end_date=2000-01-02', headers=headers).json()['leads'] == 0
    assert client.delete(f"/api/v1/products/{product['id']}", headers=headers).json()['ok'] is True
    assert client.delete(f"/api/v1/campaigns/{campaign['id']}", headers=headers).json()['ok'] is True
    assert client.get('/api/v1/dashboard?start_date=2026-12-31&end_date=2026-01-01', headers=headers).status_code == 422

def test_organization_isolation_and_permissions(client):
    owner_a = register(client, 'owner-a@example.com').json()
    owner_b = register(client, 'owner-b@example.com').json()
    headers_a = {'Authorization': f"Bearer {owner_a['access_token']}"}
    headers_b = {'Authorization': f"Bearer {owner_b['access_token']}"}
    product = client.post('/api/v1/products', headers=headers_a, json={'name':'TESTE Isolamento','price':1}).json()
    assert client.get('/api/v1/products', headers=headers_b).json() == []
    assert client.put(f"/api/v1/products/{product['id']}", headers=headers_b, json={'name':'Tentativa','price':1}).status_code == 404
    assert client.get('/api/v1/dashboard', headers=headers_b).json()['leads'] == 0
    viewer = client.post('/api/v1/users', headers=headers_a, json={'name':'Leitor teste','email':'viewer@example.com','password':'SenhaDeTeste123!','role_name':'Visualizador'}).json()
    login = client.post('/api/v1/auth/login', json={'email':viewer['email'],'password':'SenhaDeTeste123!'}).json()
    viewer_headers = {'Authorization': f"Bearer {login['access_token']}"}
    assert client.get('/api/v1/products', headers=viewer_headers).status_code == 200
    assert client.post('/api/v1/products', headers=viewer_headers, json={'name':'Sem permissão','price':1}).status_code == 403

def test_logout_endpoint_and_invalid_credentials(client):
    response = register(client, 'logout@example.com')
    token = response.json()['access_token']
    assert client.post('/api/v1/auth/logout', headers={'Authorization':f'Bearer {token}'}).status_code == 200
    assert client.post('/api/v1/auth/login', json={'email':'logout@example.com','password':'senha incorreta'}).status_code == 401


def test_product_workspace_catalog_fields_search_filters_and_sku_scope(client):
    owner = register(client, 'workspace-owner@example.com').json()
    headers = {'Authorization': f"Bearer {owner['access_token']}"}
    product = client.post('/api/v1/products', headers=headers, json={
        'name': 'Produto Workspace Teste', 'sku': 'PW-TEST-001', 'category': 'Componentes',
        'subcategory': 'Controle', 'brand': 'Marca Demo', 'model': 'Modelo A',
        'short_description': 'Resumo de teste', 'description': 'Descrição completa de teste',
        'price': '200.00', 'cost': '100.00', 'production_days': 5, 'warranty': '12 meses',
        'dimensions': {'width': 10, 'height': 20, 'depth': 5}, 'weight': '1.250',
        'materials': 'Aço', 'finish': 'Pintura', 'technical_specs': {'voltage': '12V'},
        'compatibilities': ['Unidade teste'], 'accessories': ['Cabo teste'],
        'image_url': 'https://example.com/test-product.png',
        'gallery': ['https://example.com/test-gallery.png'],
        'videos': ['https://example.com/test-video.mp4'],
        'documents': ['https://example.com/test-catalog.pdf'], 'external_id': 'ERP-TEST-01',
    }).json()
    assert product['sku'] == 'PW-TEST-001'
    assert product['margin_percentage'] == 50.0
    detail = client.get(f"/api/v1/products/{product['id']}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()['technical_specs'] == {'voltage': '12V'}
    assert detail.json()['dimensions']['width'] == 10
    assert client.post('/api/v1/products', headers=headers, json={
        'name': 'SKU duplicado', 'sku': 'PW-TEST-001', 'price': '5.00',
    }).status_code == 409

    client.post('/api/v1/products', headers=headers, json={
        'name': 'Produto Workspace Segundo', 'sku': 'PW-TEST-002', 'category': 'Componentes', 'price': '50.00',
    })
    page = client.get('/api/v1/products?category=Componentes&active=true&page=1&page_size=1', headers=headers)
    assert page.status_code == 200
    assert page.json()['total'] == 2
    assert len(page.json()['items']) == 1
    search = client.get('/api/v1/products?search=PW-TEST-001&page=1&page_size=12', headers=headers)
    assert search.json()['total'] == 1
    assert search.json()['items'][0]['id'] == product['id']

    campaign = client.post('/api/v1/campaigns', headers=headers, json={
        'name': 'Campanha vinculada ao produto', 'channel': 'email', 'status': 'draft',
        'product_id': product['id'],
    })
    assert campaign.status_code == 200
    assert campaign.json()['product_id'] == product['id']

    other = register(client, 'workspace-other@example.com').json()
    other_headers = {'Authorization': f"Bearer {other['access_token']}"}
    assert client.get(f"/api/v1/products/{product['id']}", headers=other_headers).status_code == 404
    assert client.post('/api/v1/products', headers=other_headers, json={
        'name': 'Mesmo SKU em outra empresa', 'sku': 'PW-TEST-001', 'price': '10.00',
    }).status_code == 200
    assert client.post('/api/v1/campaigns', headers=other_headers, json={
        'name': 'Tentativa de vínculo externo', 'product_id': product['id'],
    }).status_code == 404
