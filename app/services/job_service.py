from sqlalchemy import delete, select

from app.models.job import Job
from app.database import SessionLocal
from app.models.job_record import JobRecord


def add_job(job: Job) -> Job:
    record = JobRecord(**job.model_dump())

    with SessionLocal() as session:
        session.add(record)
        session.commit()

    return job



def get_all_jobs() -> list[Job]:
    with SessionLocal() as session:
        rows = session.scalars(select(JobRecord)).all()
        return [Job.model_validate(row, from_attributes=True) for row in rows]


def clear_jobs() -> None:
    with SessionLocal() as session:
        session.execute(delete(JobRecord))
        session.commit()