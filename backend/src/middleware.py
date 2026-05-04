from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

class StudentIDMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, student_id: str):
        super().__init__(app)
        self.student_id = student_id
    
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Student-ID"] = self.student_id
        return response