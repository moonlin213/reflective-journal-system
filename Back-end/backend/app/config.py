from pydantic_settings import BaseSettings


class Settings(BaseSettings):
	"""settings 							
	- 							
	"""
	POSTGRES_HOST: str = "db"
	POSTGRES_PORT: int = 5432
	POSTGRES_DB: str = "srj"
	POSTGRES_USER: str = "srj"
	POSTGRES_PASSWORD: str = "srj123"
	DATABASE_URL: str | None = None

	JWT_SECRET: str = "change-me-in-prod"
	JWT_ALGORITHM: str = "HS256"
	ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
	REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

	MINIO_ENDPOINT: str = "minio:9000"
	MINIO_ACCESS_KEY: str = "minioadmin"
	MINIO_SECRET_KEY: str = "minioadmin"
	MINIO_BUCKET: str = "srj-audio"
	MINIO_SECURE: bool = False

	# AI microservice configuration
	AI_SERVICE_URL: str = "http://ai-service:18002"  # Docker internal service name
	# for local development, set in .env: AI_SERVICE_URL=http://localhost:18002

	APP_ENV: str = "dev"
	APP_PORT: int = 18000

	class Config:
		env_file = ".env"

	@property
	def sqlalchemy_database_url(self) -> str:
		"""sqlalchemy_database_url 							"""
		if self.DATABASE_URL:
			return self.DATABASE_URL
		return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"


settings = Settings()


