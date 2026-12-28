
from fastapi import APIRouter, Request
router = APIRouter(tags=["Models"])

@router.get("/models")
def get_models(request: Request):
    df = request.app.state.df

    return {
        "total": int(df["model"].nunique()),
        "models": sorted(df["model"].dropna().unique().tolist())
    }


@router.get("/engines")
def get_engines(request: Request):
    df = request.app.state.df

    return {
        "total": int(df["engine"].nunique()),
        "engines": sorted(df["engine"].dropna().unique().tolist())
    }
