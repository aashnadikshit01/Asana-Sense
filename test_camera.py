"""Quick camera test script."""
from nicegui import ui
from app.ui.simple_ui import build_simple_ui

# Build test UI
build_simple_ui()

# Run
ui.run(
    host='0.0.0.0',
    port=8081,
    title='Yoga Coach - Camera Test',
    reload=False,
    show=True,
    storage_secret='test_secret'
)
