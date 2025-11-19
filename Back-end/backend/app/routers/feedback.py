from dataclasses import asdict
from datetime import datetime, timedelta
from io import BytesIO
import json
from typing import List
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session
import requests

from backend.app import models, schemas
from backend.app.database import get_db
from backend.app.dependencies import get_current_user, require_supervisor
from backend.app.repositories.feedback_repository import FeedbackRepository
from backend.app.repositories.journal_repository import JournalRepository
from backend.app.repositories.audio_blob_repository import AudioBlobRepository
from minio import Minio

from backend.app.repositories.transcript_repository import TranscriptRepository
from ..config import settings
# from faster_whisper import WhisperModel  # no longer used directly, using AI microservice instead

router = APIRouter()

class MinioHandler:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=False
        )
        self.bucket_name = settings.MINIO_BUCKET
        if not self.client.bucket_exists(self.bucket_name):
            self.client.make_bucket(self.bucket_name)

    def put_object(self, file_data, file_name, content_type):
        datetime_prefix = datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
        object_name = f"{datetime_prefix}___{file_name}"
        self.client.put_object(
            bucket_name=self.bucket_name,
            object_name=object_name,
            data=file_data,
            content_type=content_type,
            length=-1,
            part_size=10 * 1024 * 1024
        )
        url = self.client.presigned_get_object(
            bucket_name=self.bucket_name,
            object_name=object_name,
            expires=timedelta(days=7)
        )
        return {'bucket_name': self.bucket_name, 'file_name': object_name, 'url': url}


@router.get("/journals/{journal_id}/feedback", response_model=List[schemas.FeedbackRead])
def list_feedback(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """list feedback for a journal"""
    # permission check: user should have access to the journal
    journal_repo = JournalRepository(db)
    journal = journal_repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id: # simplified for now
        raise HTTPException(status_code=404, detail="Journal not found")

    repo = FeedbackRepository(db)
    return repo.list_by_journal(journal_id)


@router.post("/journals/{journal_id}/feedback", response_model=schemas.FeedbackRead, status_code=status.HTTP_201_CREATED)
def create_feedback(
    journal_id: uuid.UUID,
    feedback_in: schemas.FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_supervisor),
):
    """create feedback for a journal (supervisors only)"""
    repo = FeedbackRepository(db)
    feedback = repo.create(feedback_in, journal_id=journal_id, supervisor_id=current_user.id)
    return feedback


@router.post("/feedback/{feedback_id}/audio")
def request_audio_upload(feedback_id: str, file: UploadFile = File(...),
                         db: Session = Depends(get_db),
                         current_user: models.User = Depends(get_current_user),):
    """request presigned url for audio upload (placeholder)"""
    feedback_repo = FeedbackRepository(db)
    feedback = feedback_repo.get_by_id(feedback_id)
    if not feedback or feedback.supervisor_id != current_user.id:
        raise HTTPException(status_code=404, detail="Feedback not found")
    
    data = file.file.read()
    file_name = " ".join(file.filename.strip().split())
    file_size = file.size
    content_type = file.content_type
    minio_handler = MinioHandler()
    data_file = minio_handler.put_object(
        file_data=BytesIO(data),
        file_name=file_name,
        content_type=file.content_type
    )
    
    repo = AudioBlobRepository(db)
    repo.create(feedback_id=feedback_id, object_key=data_file["file_name"], content_type=content_type, size_bytes=file_size)
    return data_file

@router.post("/feedback/{feedback_id}/transcribe")
def start_transcribe(
    feedback_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_supervisor),
):
    """
    start audio transcription using AI microservice
    
    workflow:
    1. retrieve audio file from MinIO
    2. call AI microservice for transcription
    3. save transcription result to database
    """
    # validate feedback and permissions
    feedback_repo = FeedbackRepository(db)
    feedback = feedback_repo.get_by_id(feedback_id)
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")
    
    # verify audio file exists
    audio = feedback.audio_blob
    if not audio:
        raise HTTPException(status_code=404, detail="Audio not found")
    
    # update status to processing
    audio.status = "processing"
    db.commit()
    
    try:
        # 1. retrieve audio file from MinIO
        minio_handler = MinioHandler()
        audio_bytes = minio_handler.client.get_object(
            minio_handler.bucket_name, 
            audio.object_key
        ).read()
        
        # 2. call AI microservice for transcription
        ai_service_url = getattr(settings, 'AI_SERVICE_URL', 'http://localhost:8001')
        
        # prepare file upload
        files = {
            'file': (audio.object_key, BytesIO(audio_bytes), audio.content_type or 'audio/mpeg')
        }
        
        # call AI service
        response = requests.post(
            f"{ai_service_url}/ai/transcribe",
            files=files,
            timeout=300  # 5 minutes timeout
        )
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=500, 
                detail=f"AI service failed: {response.text}"
            )
        
        result = response.json()
        
        # 3. save transcription result to database
        repo = TranscriptRepository(db)
        repo.create(
            audio_blob_id=audio.id,
            text=result["text"],
            segments_json=result["segments"],
            engine=result.get("model_name", "faster-whisper"),
            lang=result.get("language"),
            confidence=result.get("language_probability", 0.0)
        )
        
        # update status to done
        audio.status = "done"
        db.commit()
        
        return {
            "text": result["text"],
            "language": result.get("language"),
            "language_probability": result.get("language_probability"),
            "duration": result.get("duration"),
            "segments_count": len(result.get("segments", []))
        }
        
    except requests.RequestException as e:
        # network or AI service error
        audio.status = "failed"
        db.commit()
        raise HTTPException(
            status_code=503,
            detail=f"AI service unavailable: {str(e)}"
        )
    except Exception as e:
        # other errors
        audio.status = "failed"
        db.commit()
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {str(e)}"
        )


