"""
Точка входа FastAPI для Vercel.
Локально по-прежнему: python web_server.py
"""
from api.web_server import app

__all__ = ["app"]
