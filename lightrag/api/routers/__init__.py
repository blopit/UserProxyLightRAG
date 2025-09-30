"""
This module contains all the routers for the LightRAG API.
"""

# Temporarily disabled for Python 3.9 compatibility
# from .document_routes import router as document_router
from .query_routes import router as query_router
from .graph_routes import router as graph_router
from .ollama_api import OllamaAPI

__all__ = ["query_router", "graph_router", "OllamaAPI"]  # "document_router",
