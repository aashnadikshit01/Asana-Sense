# Yoga Coach - Quick Start Guide

Get up and running in 3 minutes!

## Step 1: Install Dependencies

```bash
cd yoga_coach
pip install -r requirements.txt
```

## Step 2: Get Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key

## Step 3: Configure Environment

Create a `.env` file in the `yoga_coach` directory:

```bash
echo "GEMINI_API_KEY=your_actual_key_here" > .env
```

Replace `your_actual_key_here` with your actual API key from Step 2.

## Step 4: Run!

### Option A: Using the run script
```bash
./run.sh
```

### Option B: Direct Python
```bash
python -m app.main
```

The application will:
- Start the server
- Open your browser to `http://localhost:8080`
- Request camera permissions (click "Allow")

## Step 5: Try It!

1. Click **Start** button
2. Allow camera access
3. Step back so your full body is visible
4. Try a pose:
   - **Plank**: Get in push-up position with straight arms
   - **Downward Dog**: Inverted V shape with straight arms and legs
   - **Warrior II**: Lunge with arms extended to sides
   - **Chair**: Squat with arms up
   - **Tree**: Stand on one leg

Watch as the app:
- ✅ Detects your pose
- ✅ Scores your form
- ✅ Highlights issues in red
- ✅ Provides coaching cues
- ✅ Suggests variations and flows

## Troubleshooting

### "Camera not found"
- Make sure your webcam is connected
- Allow camera permissions in your browser
- On macOS: System Preferences → Security & Privacy → Camera

### "Gemini API error"
- Check your API key in `.env`
- Make sure you're not over quota
- Try setting `GEMINI_ENABLED=0` in `.env` to use fallback mode

### "No pose detected"
- Step back from camera
- Ensure full body is visible
- Improve lighting
- Check camera tips shown in the UI

### "Dependencies failed to install"
```bash
pip install --upgrade pip
pip install mediapipe --no-cache-dir
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Add poses to favorites with the ⭐ button
- Beat your personal best scores!
- Check out the code to add your own poses

## Testing

Run the tests to verify everything works:

```bash
pytest tests/
```

Or run the basic feature test:

```bash
python tests/test_features.py
```

## Features at a Glance

| Feature | Description |
|---------|-------------|
| 🎥 Real-time Detection | MediaPipe tracks 13 key body points |
| 📊 Detailed Scoring | 0-100 score with angle/alignment/symmetry breakdown |
| 🎯 Issue Highlighting | Red highlights on problematic joints |
| 🤖 AI Coaching | Personalized cues from Gemini |
| 📈 Personal Bests | Track your progress over time |
| ⭐ Favorites | Save your favorite poses |
| 🌊 Flow Suggestions | Get 4-8 pose sequences |

## Architecture

```
Browser (Webcam) 
  ↓ WebSocket
FastAPI Server
  ↓
MediaPipe → Features → Classifier → Scorer
  ↓
Gemini AI (throttled, cached)
  ↓
UI Update (skeleton + coaching)
```

Enjoy your yoga practice! 🧘
