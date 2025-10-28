from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 															
# 															
# 															
# note: 													

from .routers import auth, dicts, consultations, journals, feedback, followups, analytics, users


def create_app() -> FastAPI:
	"""
	"""
	app = FastAPI(title="Student Reflection Journal API", version="0.2.0")

	# 							
	app.add_middleware(
		CORSMiddleware,
		allow_origins=["*"],  # 					
		allow_credentials=True,
		allow_methods=["*"],
		allow_headers=["*"],
	)

	# 						
	app.include_router(auth.router, prefix="/auth", tags=["auth"])
	app.include_router(dicts.router, prefix="/dicts", tags=["dicts"])
	app.include_router(consultations.router, prefix="/consultations", tags=["consultations"])
	app.include_router(journals.router, prefix="/journals", tags=["journals"])
	app.include_router(followups.router, prefix="/journals", tags=["followups"])  # nested under journals
	app.include_router(feedback.router, tags=["feedback"])  # mixed: nested + direct
	app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
	app.include_router(users.router, prefix="/users", tags=["users"])

	@app.get("/health")
	def health():
		"""health 							"""
		return {"status": "ok"}

	return app


app = create_app()


