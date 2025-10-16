from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import text
from datetime import datetime
import uuid


Base = declarative_base()


class TimestampMixin:
	"""timestamp mixin to provide created_at and updated_at fields"""
	created_at: Mapped[datetime] = mapped_column(server_default=text("now()"))
	updated_at: Mapped[datetime] = mapped_column(server_default=text("now()"), onupdate=text("now()"))


class LockVersionMixin:
	"""optimistic lock version mixin"""
	lock_version: Mapped[int] = mapped_column(server_default=text("0"))


def gen_uuid():
	"""default function to generate uuid"""
	return uuid.uuid4()
