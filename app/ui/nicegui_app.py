"""NiceGUI application."""
import asyncio
import base64
import json
from nicegui import ui, app as nicegui_app
import aiohttp
from .state import UIState


# Store state per client
states = {}


def get_state() -> UIState:
    """Get or create state for current client."""
    client_id = nicegui_app.storage.browser.get('client_id')
    if not client_id:
        client_id = str(len(states))
        nicegui_app.storage.browser['client_id'] = client_id
    
    if client_id not in states:
        states[client_id] = UIState()
    
    return states[client_id]


def build_ui():
    """Build the main NiceGUI interface."""
    
    @ui.page('/')
    async def coach_page():
        """Main coaching page."""
        state = get_state()
        
        # Load favorites
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(f'http://localhost:8080/favorites?user_id={state.user_id}') as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        state.favorites = data.get('favorites', [])
            except:
                pass
        
        ui.page_title('Yoga Coach')
        
        # Top bar
        with ui.row().classes('w-full items-center gap-4 p-4'):
            ui.label('🧘 Yoga Coach').classes('text-2xl font-bold')
            start_btn = ui.button('Start', on_click=lambda: start_session())
            stop_btn = ui.button('Stop', on_click=lambda: stop_session()).props('color=red')
            stop_btn.visible = False
            continue_btn = ui.button('✓ Continue', on_click=lambda: resume_capture()).props('color=green')
            continue_btn.visible = False
            wrong_pose_btn = ui.button('✗ Wrong Pose', on_click=lambda: resume_capture())
            wrong_pose_btn.visible = False
            ui.button('⭐ Favorites', on_click=lambda: ui.navigate.to('/favorites'))
        
        # Main layout
        with ui.row().classes('w-full gap-4'):
            # Left: Video feed
            with ui.column().classes('flex-1'):
                ui.label('Live Feed').classes('text-xl font-bold')
                video_image = ui.image().classes('w-full border-2 border-gray-300 rounded')
                # Hidden video and canvas for capture
                ui.html('''
                    <video id="yogaVideo" autoplay playsinline muted style="display:none;"></video>
                    <canvas id="yogaCanvas" style="display:none;"></canvas>
                ''', sanitize=False)
            
            # Right: Coaching info
            with ui.column().classes('flex-1 gap-4'):
                # Pose info
                with ui.card().classes('w-full'):
                    pose_label = ui.label('Pose: --').classes('text-xl font-bold')
                    confidence_label = ui.label('Confidence: --').classes('text-sm text-gray-600')
                
                # Score
                with ui.card().classes('w-full'):
                    ui.label('Score').classes('text-lg font-bold')
                    score_label = ui.label('--').classes('text-4xl font-bold text-blue-600')
                    with ui.row().classes('gap-4 mt-2'):
                        angles_label = ui.label('Angles: --').classes('text-sm')
                        alignment_label = ui.label('Alignment: --').classes('text-sm')
                    with ui.row().classes('gap-4'):
                        symmetry_label = ui.label('Symmetry: --').classes('text-sm')
                        stability_label = ui.label('Stability: --').classes('text-sm')
                
                # Review status
                review_status = ui.label('').classes('text-lg font-bold text-center p-4')
                review_status.visible = False
                
                # Cues
                with ui.card().classes('w-full'):
                    ui.label('Coaching Cues').classes('text-lg font-bold')
                    cues_container = ui.column().classes('gap-2')
                
                # Modifications
                with ui.row().classes('w-full gap-4'):
                    with ui.card().classes('flex-1'):
                        ui.label('Ease').classes('font-bold')
                        ease_list = ui.column().classes('text-sm')
                    
                    with ui.card().classes('flex-1'):
                        ui.label('Challenge').classes('font-bold')
                        challenge_list = ui.column().classes('text-sm')
                
                # Flow
                with ui.card().classes('w-full'):
                    ui.label('Suggested Flow').classes('text-lg font-bold')
                    flow_container = ui.column().classes('gap-1')
                
                # Favorite button
                favorite_btn = ui.button('⭐ Favorite this pose', on_click=lambda: add_to_favorites()).classes('w-full')
        
        # WebSocket connection
        ws = None
        
        async def start_session():
            """Start webcam and WebSocket."""
            nonlocal ws
            
            state.is_running = True
            state.is_paused = False
            start_btn.visible = False
            stop_btn.visible = True
            
            # Start webcam
            try:
                await ui.run_javascript('''
                    (async () => {
                        const video = document.getElementById('yogaVideo');
                        const canvas = document.getElementById('yogaCanvas');
                        if (!video || !canvas) throw new Error('Elements not found');
                        
                        const stream = await navigator.mediaDevices.getUserMedia({ 
                            video: { width: 640, height: 480 } 
                        });
                        video.srcObject = stream;
                        await video.play();
                        
                        window.yogaStream = stream;
                        window.yogaVideo = video;
                        window.yogaCanvas = canvas;
                    })();
                ''', timeout=10)
                ui.notify('Camera started!', type='positive')
            except Exception as e:
                ui.notify(f'Camera error: {e}', type='negative')
                state.is_running = False
                start_btn.visible = True
                stop_btn.visible = False
                return
            
            # Connect WebSocket and start capture loop in browser
            try:
                await ui.run_javascript(f'''
                    // Create WebSocket connection
                    const ws = new WebSocket('ws://localhost:8080/ws/coach');
                    window.yogaWS = ws;
                    
                    ws.onopen = () => {{
                        console.log('WebSocket connected');
                        
                        // Start capture loop
                        window.yogaIsPaused = false;
                        window.yogaCaptureInterval = setInterval(async () => {{
                            if (window.yogaIsPaused) return;  // Skip if paused
                            
                            const video = window.yogaVideo;
                            const canvas = window.yogaCanvas;
                            if (!video || !canvas || !video.videoWidth) return;
                            
                            canvas.width = video.videoWidth;
                            canvas.height = video.videoHeight;
                            const ctx = canvas.getContext('2d');
                            ctx.drawImage(video, 0, 0);
                            
                            const jpeg = canvas.toDataURL('image/jpeg', 0.8);
                            const base64Data = jpeg.split(',')[1];
                            
                            // Send frame to server
                            const frameData = {{
                                frame_id: window.yogaFrameId || 0,
                                user_id: '{state.user_id}',
                                mode: 'auto',
                                target_pose: null,
                                jpeg_b64: base64Data
                            }};
                            window.yogaFrameId = (window.yogaFrameId || 0) + 1;
                            
                            ws.send(JSON.stringify(frameData));
                        }}, 166); // ~6 FPS
                    }};
                    
                    ws.onmessage = (event) => {{
                        const data = JSON.parse(event.data);
                        window.lastCoachData = data;
                        // Trigger UI update
                        window.dispatchEvent(new CustomEvent('coachUpdate', {{ detail: data }}));
                    }};
                    
                    ws.onerror = (error) => {{
                        console.error('WebSocket error:', error);
                    }};
                    
                    ws.onclose = () => {{
                        console.log('WebSocket closed');
                        if (window.yogaCaptureInterval) {{
                            clearInterval(window.yogaCaptureInterval);
                        }}
                    }};
                ''', timeout=5)
                
                ui.notify('Connected to server!', type='positive')
                
                # Start UI update timer (runs in proper context)
                ui.timer(0.2, lambda: update_ui_from_js())
                
            except Exception as e:
                ui.notify(f'Failed to connect: {e}', type='negative')
                state.is_running = False
                start_btn.visible = True
                stop_btn.visible = False
        
        async def resume_capture():
            """Resume capturing after review."""
            state.is_paused = False
            continue_btn.visible = False
            wrong_pose_btn.visible = False
            review_status.visible = False
            await ui.run_javascript('window.yogaIsPaused = false;')
            ui.notify('Resuming...', type='info')
        
        async def stop_session():
            """Stop webcam and WebSocket."""
            nonlocal ws
            
            state.is_running = False
            state.is_paused = False
            start_btn.visible = True
            stop_btn.visible = False
            continue_btn.visible = False
            wrong_pose_btn.visible = False
            review_status.visible = False
            
            # Stop webcam and WebSocket
            await ui.run_javascript('''
                if (window.yogaStream) {
                    window.yogaStream.getTracks().forEach(track => track.stop());
                }
                if (window.yogaCaptureInterval) {
                    clearInterval(window.yogaCaptureInterval);
                }
                if (window.yogaWS) {
                    window.yogaWS.close();
                }
                window.yogaIsPaused = false;
            ''')
            
            state.ws_connected = False
        
        async def update_ui_from_js():
            """Update UI from JavaScript data (called by timer in proper context)."""
            if not state.is_running:
                return
                
            try:
                # Get latest coaching data from JavaScript
                data = await ui.run_javascript('''
                    const data = window.lastCoachData;
                    if (data) window.lastCoachData = null;  // Clear after reading
                    return data;
                ''', timeout=0.3)
                
                if data and isinstance(data, dict):
                    # Update UI elements
                    video_image.set_source(f'data:image/jpeg;base64,{data["annotated_jpeg_b64"]}')
                    pose_label.set_text(f'Pose: {data["pose_name"]}')
                    confidence_label.set_text(f'Confidence: {data["confidence"]:.0%}')
                    score_label.set_text(f'{data["score"]:.0f}')
                    
                    subscores = data["subscores"]
                    angles_label.set_text(f'Angles: {subscores.get("angles", 0):.0f}')
                    alignment_label.set_text(f'Alignment: {subscores.get("alignment", 0):.0f}')
                    symmetry_label.set_text(f'Symmetry: {subscores.get("symmetry", 0):.0f}')
                    stability_label.set_text(f'Stability: {subscores.get("stability", 0):.0f}')
                    
                    # Update cues
                    cues_container.clear()
                    for cue in data.get("cues", [])[:3]:
                        with cues_container:
                            ui.label(f'• {cue.get("title", "")}').classes('font-bold')
                            for step in cue.get("steps", []):
                                ui.label(f'  - {step}').classes('text-sm ml-4')
                    
                    # Update ease/challenge
                    ease_list.clear()
                    for item in data.get("ease", [])[:3]:
                        with ease_list:
                            ui.label(f'• {item}')
                    
                    challenge_list.clear()
                    for item in data.get("challenge", [])[:3]:
                        with challenge_list:
                            ui.label(f'• {item}')
                    
                    # Update flow
                    flow_container.clear()
                    for i, pose_item in enumerate(data.get("flow", []), 1):
                        with flow_container:
                            ui.label(f'{i}. {pose_item.get("pose", "")} — {pose_item.get("hold", "")}').classes('text-sm')
                    
                    # Auto-pause if pose detected with good confidence
                    if not state.is_paused and data["pose_name"] != "Unknown" and data["confidence"] >= 0.7:
                        state.is_paused = True
                        await ui.run_javascript('window.yogaIsPaused = true;')
                        continue_btn.visible = True
                        wrong_pose_btn.visible = True
                        review_status.visible = True
                        review_status.set_text(f'🎯 Detected: {data["pose_name"]} - Review your form!')
                        ui.notify(f'Pose detected: {data["pose_name"]}! Review and click Continue.', type='info')
                    
                    # Personal best
                    if data.get("personal_best") and data.get("prev_best"):
                        ui.notify(f'🎉 New PB: {data["prev_best"]:.0f} → {data["score"]:.0f}!', type='positive')
                    
            except Exception as e:
                # Silently ignore timeout/null errors
                if 'timeout' not in str(e).lower() and 'null' not in str(e).lower():
                    print(f"UI update error: {e}")
        
        async def add_to_favorites():
            """Add current pose to favorites."""
            if state.last_coach_out:
                pose_name = state.last_coach_out.get("pose_name")
                if pose_name and pose_name != "Unknown":
                    async with aiohttp.ClientSession() as session:
                        try:
                            async with session.post(
                                'http://localhost:8080/favorites',
                                json={"user_id": state.user_id, "pose_name": pose_name}
                            ) as resp:
                                if resp.status == 200:
                                    ui.notify(f'Added {pose_name} to favorites!', type='positive')
                                    state.favorites.append(pose_name)
                        except Exception as e:
                            ui.notify(f'Error: {e}', type='negative')
    
    @ui.page('/favorites')
    def favorites_page():
        """Favorites page."""
        state = get_state()
        
        ui.page_title('Favorites')
        
        with ui.column().classes('w-full p-4 gap-4'):
            with ui.row().classes('w-full items-center gap-4'):
                ui.label('⭐ Favorite Poses').classes('text-2xl font-bold')
                ui.button('← Back to Coach', on_click=lambda: ui.navigate.to('/'))
            
            if state.favorites:
                for pose in state.favorites:
                    with ui.card().classes('w-full'):
                        with ui.row().classes('w-full items-center'):
                            ui.label(pose).classes('flex-1 text-lg')
                            ui.button('Remove', on_click=lambda p=pose: remove_favorite(p)).props('color=red flat')
            else:
                ui.label('No favorites yet. Add some from the coaching page!').classes('text-gray-500')
        
        async def remove_favorite(pose_name: str):
            """Remove from favorites."""
            async with aiohttp.ClientSession() as session:
                try:
                    async with session.delete(
                        'http://localhost:8080/favorites',
                        json={"user_id": state.user_id, "pose_name": pose_name}
                    ) as resp:
                        if resp.status == 200:
                            state.favorites.remove(pose_name)
                            ui.notify(f'Removed {pose_name}', type='info')
                            # Reload page
                            ui.navigate.to('/favorites')
                except Exception as e:
                    ui.notify(f'Error: {e}', type='negative')
