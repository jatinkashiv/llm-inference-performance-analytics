
import pandas as pd
from fastapi import APIRouter, Query, Request

from fastapi import HTTPException
from app.services.analytics import compare_engines

from app.services.analytics import (
    get_dataset_summary,
    analyze_model_performance,
    analyze_engine_performance,
    analyze_concurrency_impact,
    analyze_hardware_performance,
    get_top_throughput_configurations,
    analyze_latency_percentiles
)

router = APIRouter(
    prefix="/performance",
    tags=["Performance"]
)


def dataframe_to_records(df: pd.DataFrame):
    """Convert DataFrame into JSON-safe records."""

    safe_df = df.astype(object).where(pd.notna(df), None)

    return safe_df.to_dict(orient="records")


@router.get("/summary")
def performance_summary(request: Request):

    df = request.app.state.df

    return get_dataset_summary(df)


@router.get("/models")
def model_performance(request: Request):

    df = request.app.state.df

    result = analyze_model_performance(df)

    return {
        "total": len(result),
        "data": dataframe_to_records(result)
    }


@router.get("/engines")
def engine_performance(request: Request):

    df = request.app.state.df

    result = analyze_engine_performance(df)

    return {
        "total": len(result),
        "data": dataframe_to_records(result)
    }


@router.get("/concurrency")
def concurrency_performance(request: Request):

    df = request.app.state.df

    result = analyze_concurrency_impact(df)

    return {
        "total": len(result),
        "data": dataframe_to_records(result)
    }


@router.get("/hardware")
def hardware_performance(request: Request):

    df = request.app.state.df

    result = analyze_hardware_performance(df)

    return {
        "total": len(result),
        "data": dataframe_to_records(result)
    }


@router.get("/top-throughput")
def top_throughput(
    request: Request,
    limit: int = Query(default=10, ge=1, le=100)
):

    df = request.app.state.df

    result = get_top_throughput_configurations(
        df,
        limit=limit
    )

    return {
        "total": len(result),
        "data": dataframe_to_records(result)
    }


@router.get("/compare-engines")
def compare_inference_engines(
    request: Request,
    engine_a: str,
    engine_b: str
):
    df = request.app.state.df

    try:
        result = compare_engines(
            df,
            engine_a,
            engine_b
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/latency-percentiles")
def latency_percentiles(request: Request):

    df = request.app.state.df

    result = analyze_latency_percentiles(df)

    return {
        "total": len(result),
        "data": dataframe_to_records(result)
    }
