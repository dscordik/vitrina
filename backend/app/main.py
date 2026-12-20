from fastapi import FastAPI
from app.routes.auth import router as auth_router
from app.routes.business import router as businesses_router
from app.routes.users import router as users_router

app = FastAPI(title='Vitrina API')

app.include_router(auth_router, prefix='/api/auth')
app.include_router(users_router, prefix='/api')
app.include_router(businesses_router, prefix='/api')

@app.get('/api/health')
def health():
    return {'status': 'ok'}