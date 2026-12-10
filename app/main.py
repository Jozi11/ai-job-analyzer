from fastapi import FastAPI

from app.models.job import Job
from app.models.matching import MatchRequest, MatchResponse
from app.services import job_service

from app.services.job_parser import parse_job_text
from app.models.parsed_job import JobTextRequest
from app.models.parsed_job import ParsedJob
from app.services.matching import match_job

from app.database import Base, engine
from app.models.job_record import JobRecord  # noqa: F401  (registers the table)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Job Analyzer",
    description="An application for CV analysis and job matching",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to AI Job Analyzer",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/jobs")
def create_job(job: Job):
    job_service.add_job(job)
    return {
        "message": "Job successfully created",
        "job": job
    }


@app.get("/jobs")
def get_jobs():
    return job_service.get_all_jobs()


@app.post("/jobs/parse", response_model=ParsedJob)
def parse_job(text_request: JobTextRequest):
    return parse_job_text(text_request.text)


@app.post("/match", response_model=MatchResponse)
def match_endpoint(request: MatchRequest):
    job = parse_job_text(request.job_text)
    match_result = match_job(job, request.candidate, request.weights)
    return MatchResponse(job=job, match=match_result)

