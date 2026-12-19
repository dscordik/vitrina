from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from app.routes.users import router as users_router
from app.routes.auth import router as auth_router
from app.routes.business import router as business_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(users_router, prefix='/api/users')
app.include_router(auth_router, prefix='/api/auth')
app.include_router(business_router, prefix='/api')

@app.get('/api/health')
def health():
    return {'status':'ok'}