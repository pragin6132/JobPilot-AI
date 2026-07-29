import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, UploadFile, status
from pypdf import PdfReader
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import get_current_user
from core.exceptions import ValidationException
from models.resume import Resume
from models.user import User
from repositories.base_repository import BaseRepository
from schemas.ai import ATSScoreRequest, ATSScoreResponse
from schemas.resume import ResumeRead
from services.resume_service import ResumeService

router = APIRouter(prefix="/resumes", tags=["Resume"])

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
UPLOAD_DIR = Path("uploads/resumes")  # swapped for S3 client when STORAGE_PROVIDER=s3


def _extract_text(file_path: Path) -> str:
    if file_path.suffix == ".pdf":
        reader = PdfReader(str(file_path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if file_path.suffix == ".docx":
        from docx import Document

        doc = Document(str(file_path))
        return "\n".join(p.text for p in doc.paragraphs)
    return ""


@router.post("", response_model=ResumeRead, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise ValidationException("Only .pdf and .docx resumes are supported.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4()}{suffix}"
    dest_path = UPLOAD_DIR / stored_name

    contents = await file.read()
    
    # Validate file size
    if len(contents) > MAX_FILE_SIZE:
        raise ValidationException(f"File size exceeds maximum limit of {MAX_FILE_SIZE / (1024 * 1024)}MB.")
    
    dest_path.write_bytes(contents)

    raw_text = _extract_text(dest_path)

    resume = Resume(
        user_id=current_user.id,
        file_name=file.filename,
        file_url=str(dest_path),
        raw_text=raw_text,
    )
    return await BaseRepository(Resume, db).create(resume)


@router.get("", response_model=list[ResumeRead])
async def list_resumes(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    from sqlalchemy import select

    result = await db.execute(select(Resume).where(Resume.user_id == current_user.id))
    return result.scalars().all()


@router.post("/{resume_id}/parse")
async def parse_resume(resume_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await ResumeService(db).parse_resume_text(resume_id, user_id=current_user.id)


@router.post("/ats-score", response_model=ATSScoreResponse)
async def ats_score(payload: ATSScoreRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await ResumeService(db).compute_ats_score(payload.resume_id, payload.job_id, user_id=current_user.id)
