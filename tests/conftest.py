import os
os.environ["JWT_SECRET"]="test-only-secret-that-is-long-enough-for-jwt-signing"
os.environ["DATABASE_URL"]="sqlite://"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import database
from database import Base
from main import app
from models import User
from auth import hash_password, create_token

@pytest.fixture
def client():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    TestingSession=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False)
    Base.metadata.create_all(engine)
    db=TestingSession()
    db.add(User(username="rootadmin",password_hash=hash_password("AdminPassword123!"),role="admin",status="approved"))
    db.commit();db.close()
    def override_db():
        s=TestingSession()
        try: yield s
        finally: s.close()
    app.dependency_overrides[database.get_db]=override_db
    with TestClient(app) as test_client: yield test_client
    app.dependency_overrides.clear();Base.metadata.drop_all(engine);engine.dispose()

def token_for(client,username,password):
    response=client.post("/api/auth/login",json={"username":username,"password":password})
    assert response.status_code==200
    return response.json()["access_token"]

@pytest.fixture
def admin_headers(client):
    return {"Authorization":"Bearer "+token_for(client,"rootadmin","AdminPassword123!")}
