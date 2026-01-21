"""Simplified UI for debugging camera issues."""
from nicegui import ui, app as nicegui_app
from ..db.init_db import repo


def build_simple_ui():
    """Build simplified UI for testing."""
    
    @ui.page('/')
    def index():
        ui.page_title('Yoga Coach - Simple Test')
        
        ui.label('🧘 Yoga Coach - Camera Test').classes('text-2xl font-bold mb-4')
        
        with ui.row().classes('w-full gap-4'):
            # Left: Camera test
            with ui.column().classes('flex-1'):
                ui.label('Camera Test').classes('text-xl font-bold')
                
                # Add HTML5 video element directly
                ui.html('''
                    <div style="border: 2px solid #ccc; padding: 10px;">
                        <video id="webcam" autoplay playsinline muted style="width: 100%; max-width: 640px;"></video>
                        <canvas id="canvas" style="display:none;"></canvas>
                    </div>
                ''', sanitize=False)
                
                ui.button('Test Camera', on_click=lambda: test_camera())
                status_label = ui.label('Click button to test camera')
            
            # Right: Info
            with ui.column().classes('flex-1'):
                ui.label('Status').classes('text-xl font-bold')
                output = ui.log().classes('w-full h-96')
        
        async def test_camera():
            """Test camera access."""
            output.clear()
            output.push('Testing camera access...')
            
            try:
                result = await ui.run_javascript('''
                    return new Promise(async (resolve, reject) => {
                        try {
                            const video = document.getElementById('webcam');
                            const canvas = document.getElementById('canvas');
                            
                            if (!video) {
                                reject('Video element not found');
                                return;
                            }
                            
                            // Request camera access
                            const stream = await navigator.mediaDevices.getUserMedia({ 
                                video: { 
                                    width: { ideal: 640 },
                                    height: { ideal: 480 }
                                } 
                            });
                            
                            video.srcObject = stream;
                            await video.play();
                            
                            window.testStream = stream;
                            
                            resolve({
                                success: true,
                                width: video.videoWidth,
                                height: video.videoHeight
                            });
                        } catch (err) {
                            reject({
                                success: false,
                                error: err.name,
                                message: err.message
                            });
                        }
                    });
                ''', timeout=10)
                
                if result.get('success'):
                    output.push(f'✅ Camera started successfully!')
                    output.push(f'Resolution: {result.get("width")}x{result.get("height")}')
                    status_label.set_text('✅ Camera working!')
                else:
                    output.push(f'❌ Camera failed: {result.get("error")}')
                    output.push(f'Message: {result.get("message")}')
                    status_label.set_text('❌ Camera failed')
                    
            except Exception as e:
                output.push(f'❌ Error: {str(e)}')
                status_label.set_text(f'❌ Error: {e}')
    
    @ui.page('/main')
    def main_app():
        """Link back to main app."""
        ui.label('Main app coming soon...')
        ui.button('Back to Test', on_click=lambda: ui.navigate.to('/'))
