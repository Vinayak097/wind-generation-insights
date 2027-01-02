from fastapi import FastAPI
from app.routes import analysis




app = FastAPI(title="Electric City API")



app.include_router(analysis.router)
# @app.get("/analysis")
# def analysis_check() -> dict[str,str]:
#     return {"status": "ok"}

# @app.get("/health")
# def health_check() -> dict[str, str]:
#     return {"status": "ok"}


def start():
    print("start")
    

