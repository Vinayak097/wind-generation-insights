# from fastapi import FastAPI

# app = FastAPI(title="Electric City API")


# @app.get("/analysis")
# def analysis_check() -> dict[str,str]:
#     return {"status": "ok"}

# @app.get("/health")
# def health_check() -> dict[str, str]:
#     return {"status": "ok"}




def start():
    #get the genreations 
    generations = get_generations()
    forecasts = get_forecasts()

    matches = get_matches(generations, forecasts)
    
