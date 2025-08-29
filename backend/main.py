from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import route modules
from backend.routes import assist, contact, dashboard, explore, learn, login, contribute

app = FastAPI(title="BhashaSanskriti AI Assistant")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(assist.router)
app.include_router(contact.router)
app.include_router(dashboard.router)
app.include_router(explore.router)
app.include_router(learn.router)
app.include_router(login.router)
app.include_router(contribute.router)

@app.get("/")
def root():
    return {"message": "Backend running successfully"}
