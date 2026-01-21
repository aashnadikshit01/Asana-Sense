"""Main entry point for Yoga Coach application."""
from nicegui import app, ui
from .api.server import app as fastapi_app
from .ui.nicegui_app import build_ui


def main():
    """Run the application."""
    # Mount FastAPI routes into NiceGUI
    app.mount('/api', fastapi_app)
    
    # Add WebSocket route directly
    from fastapi import WebSocket
    from .api.server import websocket_coach
    
    @app.websocket('/ws/coach')
    async def ws_endpoint(websocket: WebSocket):
        await websocket_coach(websocket)
    
    # Build UI routes
    build_ui()
    
    # Run NiceGUI
    ui.run(
        host='0.0.0.0',
        port=8080,
        title='Yoga Coach',
        reload=False,
        show=True,
        storage_secret='yoga_coach_secret_key_change_in_production'
    )


if __name__ == '__main__':
    main()
