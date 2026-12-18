from fastapi import FastAPI
from app.api.v1.router import router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title= 'Personal Finance Tracker API'
)

app.add_middleware(
    CORSMiddleware,allow_origins=['http://localhost:8080/','http://localhost:8080', 'http://localhost:8081'], allow_credentials=True,allow_methods=['*'],allow_headers=
    ['*']
)

app.include_router(router,prefix='/api/v1')

@app.get('/')
def home():
    return{ 'message': 'Welcome to Personal Finance Tracker API'}

@app.get('/health')
def health():
    return{ 'message' : 'Healthy' }
