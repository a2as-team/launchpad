from google.adk.apps import App
from fastapi.staticfiles import StaticFiles
from app.agent import root_agent

def create_app():
    """
    This function is the entrypoint for the ADK's web server.
    """
    app = App(root_agent)
    fastapi_app = app.get_fastapi_app()

    # Mount the 'output' directory to serve static files like the zip kit
    fastapi_app.mount("/output", StaticFiles(directory="output"), name="output")

    return fastapi_app

__all__ = ["create_app", "root_agent"]