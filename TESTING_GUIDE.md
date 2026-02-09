# Testing Guide - Validation & Verification

Complete testing guide to verify your multimodal AI system is working correctly.

## Pre-Testing Checklist

- [ ] Docker installed and running
- [ ] Node.js 18+ installed
- [ ] Port 3000 available (frontend)
- [ ] Port 8000 available (API)
- [ ] Port 5432 available (PostgreSQL)
- [ ] Port 6379 available (Redis)
- [ ] 8GB+ RAM available
- [ ] GPU available (optional but recommended)

## Phase 1: Backend Services

### 1.1 Start Services

```bash
cd Image
docker-compose up -d
```

Wait 30 seconds for services to initialize.

### 1.2 Verify All Services Running

```bash
docker-compose ps
```

**Expected Output:**

```
NAME                   STATUS      PORTS
postgres              Up 30s      0.0.0.0:5432->5432/tcp
redis                 Up 30s      0.0.0.0:6379->6379/tcp
api                   Up 20s      0.0.0.0:8000->8000/tcp
celery_text_to_image  Up 15s
celery_image_to_image Up 15s
celery_text_to_video  Up 15s
celery_image_to_text  Up 15s
celery_beat           Up 15s
```

All services should show ✅ `Up`.

### 1.3 Test API Health

```bash
curl http://localhost:8000/api/v1/health
```

**Expected Response:**

```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:00:00Z"
}
```

### 1.4 Check API Documentation

Open in browser: **http://localhost:8000/docs**

You should see Swagger UI with all endpoints:

- POST `/api/v1/generate/text-to-image`
- POST `/api/v1/generate/image-to-image`
- POST `/api/v1/generate/text-to-video`
- POST `/api/v1/analyze/caption`
- POST `/api/v1/analyze/ocr`
- POST `/api/v1/analyze/understand`
- GET `/api/v1/tasks/{task_id}`
- GET `/api/v1/tasks`

### 1.5 View Worker Logs

```bash
docker-compose logs celery_text_to_image --tail 20
```

You should see:

```
[tasks] Ready to accept tasks!
```

---

## Phase 2: Database Connectivity

### 2.1 Connect to PostgreSQL

```bash
docker-compose exec postgres psql -U user -d multimodal_ai
```

### 2.2 Check Tables

```sql
\dt
```

**Expected tables**: `tasks`, `ai_models`, `generated_content`

### 2.3 Verify Connection

```sql
SELECT COUNT(*) FROM tasks;
```

Should return `0` (no tasks yet).

Exit with: `\q`

---

## Phase 3: API Testing

### 3.1 Test Text-to-Image Generation

```bash
curl -X POST http://localhost:8000/api/v1/generate/text-to-image \
-H "Content-Type: application/json" \
-d '{
  "prompt": "A beautiful sunset over mountains",
  "negative_prompt": "",
  "height": 512,
  "width": 512,
  "num_inference_steps": 20,
  "guidance_scale": 7.5,
  "seed": null
}'
```

**Expected Response:**

```json
{
  "task_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

Save the `task_id` for polling.

### 3.2 Poll Task Status

Replace `TASK_ID` with the actual ID from 3.1:

```bash
# Check immediately (should be processing)
curl http://localhost:8000/api/v1/tasks/TASK_ID

# Expected response
{
  "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "task_type": "text_to_image",
  "status": "processing",
  "created_at": "2024-01-15T10:05:00Z",
  "model": "runwayml/stable-diffusion-v1-5"
}
```

### 3.3 Poll for Completion

Keep polling until status is "completed" (20-60 seconds):

```bash
# Repeat every 5 seconds until complete
curl http://localhost:8000/api/v1/tasks/TASK_ID/result
```

**When Completed:**

```json
{
  "status": "completed",
  "result": {
    "image_url": "/results/TASK_ID/output.png"
  },
  "completed_at": "2024-01-15T10:06:00Z"
}
```

### 3.4 Download Generated Image

```bash
# The image is stored in the backend
# Access via API or direct file access
curl http://localhost:8000/results/TASK_ID/output.png --output my_image.png
```

### 3.5 Test Image-to-Image Transformation

First, create a test image:

```bash
# Create a simple 512x512 red image (or use any image)
curl -X POST http://localhost:8000/api/v1/generate/text-to-image \
-H "Content-Type: application/json" \
-d '{
  "prompt": "a red apple on white background",
  "height": 512,
  "width": 512,
  "num_inference_steps": 20,
  "guidance_scale": 7.5
}'
```

Get the task_id, wait for completion, then download the image.

Now transform it:

```bash
curl -X POST http://localhost:8000/api/v1/generate/image-to-image \
-H "Content-Type: multipart/form-data" \
-F "image=@/path/to/image.png" \
-F "prompt=turn it into a painting" \
-F "strength=0.7" \
-F "num_inference_steps=20" \
-F "guidance_scale=7.5"
```

**Expected**: Task ID for transformed image

### 3.6 Test Text-to-Video

```bash
curl -X POST http://localhost:8000/api/v1/generate/text-to-video \
-H "Content-Type: application/json" \
-d '{
  "prompt": "a beautiful sunset over ocean waves",
  "num_frames": 16,
  "fps": 8,
  "duration": 2.0
}'
```

⏰ This takes 2-5 minutes. Check status periodically:

```bash
curl http://localhost:8000/api/v1/tasks/TASK_ID
# Will show: "processing" for several minutes

# When done:
curl http://localhost:8000/api/v1/tasks/TASK_ID/result
# Returns video file path
```

### 3.7 Test Image-to-Text (Caption)

```bash
# First download a test image
curl -X POST http://localhost:8000/api/v1/generate/text-to-image \
-H "Content-Type: application/json" \
-d '{
  "prompt": "a dog playing fetch in a park",
  "height": 256,
  "width": 256,
  "num_inference_steps": 15,
  "guidance_scale": 7.5
}'

# Get image, then caption it
curl -X POST http://localhost:8000/api/v1/analyze/caption \
-F "image=@/path/to/image.png"
```

**Response**:

```json
{
  "task_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

Poll for result:

```bash
curl http://localhost:8000/api/v1/tasks/TASK_ID/result

# Response when done
{
  "status": "completed",
  "result": {
    "captions": ["a dog playing fetch", "a dog running in grass"]
  }
}
```

### 3.8 Test OCR

```bash
# Use any image with text, or download a text-containing image
curl -X POST http://localhost:8000/api/v1/analyze/ocr \
-F "image=@/path/to/text_image.png"

# Poll for result
curl http://localhost:8000/api/v1/tasks/TASK_ID/result

# Response
{
  "status": "completed",
  "result": {
    "text": "Extracted text from image..."
  }
}
```

### 3.9 List All Tasks

```bash
curl http://localhost:8000/api/v1/tasks
```

**Response**:

```json
{
  "tasks": [
    {
      "id": "task-1",
      "task_type": "text_to_image",
      "status": "completed",
      "created_at": "2024-01-15T10:00:00Z"
    },
    {
      "id": "task-2",
      "task_type": "image_to_image",
      "status": "completed",
      "created_at": "2024-01-15T10:05:00Z"
    }
  ],
  "total": 2
}
```

### 3.10 Cancel a Task

Start a long task (text-to-video), then cancel:

```bash
# Start video generation
curl -X POST http://localhost:8000/api/v1/generate/text-to-video \
-H "Content-Type: application/json" \
-d '{"prompt": "...", "num_frames": 100}'

# Get task ID immediately
# Cancel it
curl -X DELETE http://localhost:8000/api/v1/tasks/TASK_ID

# Verify cancellation
curl http://localhost:8000/api/v1/tasks/TASK_ID
# Status should be "cancelled"
```

---

## Phase 4: Frontend Testing

### 4.1 Start Frontend

In a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Wait for: `▲ Next.js 14.x.x`

### 4.2 Open in Browser

Open: **http://localhost:3000**

You should see:

- Navigation bar with 4 links
- Home page with feature cards
- "Health Check" button showing "✅ API Connected"

### 4.3 Test Home Page

- [ ] Health check shows "✅ API Connected"
- [ ] All 4 feature cards visible
- [ ] Navbar responsive (resize browser to test mobile menu)
- [ ] Links navigate correctly

### 4.4 Test Text-to-Image Page

1. Navigate to "Text-to-Image"
2. Enter prompt: "A golden retriever puppy"
3. Leave other fields as default
4. Click "Generate Image"
5. You should see:
   - Loading spinner animation
   - Status updates in sidebar
   - Generated image appears below
   - Task card shows completion time

### 4.5 Test Image-to-Image Page

1. Navigate to "Image-to-Image"
2. Click file upload or drag-drop an image
3. Enter prompt: "turn it into a Van Gogh painting"
4. Click "Transform Image"
5. Verify:
   - Original image shown in preview
   - Transformed image appears in results
   - Status tracking works

### 4.6 Test Text-to-Video Page

1. Navigate to "Text-to-Video"
2. Enter prompt: "A forest with sunlight"
3. Leave other parameters at defaults
4. Click "Generate Video"
5. You should see:
   - ⏳ Long processing message (2-5 min expected)
   - Status updates every 5 seconds
   - Video player appears when done
   - Can play/pause/download

### 4.7 Test Image-to-Text Page

1. Navigate to "Image-to-Text"
2. Upload an image
3. Select "Caption" mode
4. Click "Analyze"
5. Verify:
   - Captions appear in results
   - Multiple captions if toggled
6. Test "OCR" mode:
   - Upload image with text
   - See extracted text in results
7. Test "Understand" mode:
   - Upload image
   - See understanding/VQA results

### 4.8 Test Responsive Design

1. Right-click → "Inspect"
2. Toggle device toolbar (Cmd+Shift+M / Ctrl+Shift+M)
3. Test on:
   - iPhone 12 (390×844)
   - iPad (768×1024)
   - Desktop (1920×1080)
4. All pages should be readable and functional

### 4.9 Test Task History

1. Generate multiple images
2. Check sidebar "Recent Tasks"
3. Click on previous task to view result
4. "Clear History" button should remove all
5. Verify database isn't cleared (new generation still works)

### 4.10 Test Error Handling

1. Try generating with empty prompt:
   - Should show validation error
2. Upload invalid file:
   - Should show error message
3. Disconnect backend:
   - Stop API: `docker-compose stop api`
   - Try generating
   - Should show "Cannot reach API" error
4. Restart API:
   - `docker-compose start api`
   - Try generating again

---

## Phase 5: Integration Testing

### 5.1 End-to-End Test

1. Frontend generates image
2. Check database for task
3. Verify worker processed it
4. Download result via API
5. Confirm file exists

```bash
# In database
docker-compose exec postgres psql -U user -d multimodal_ai
SELECT * FROM tasks ORDER BY created_at DESC LIMIT 5;

# Check file system
docker-compose exec api ls -la /app/results/
```

### 5.2 Performance Test

```bash
# Generate 5 images sequentially via curl
for i in {1..5}; do
  curl -X POST http://localhost:8000/api/v1/generate/text-to-image \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Test image '$i'",
    "num_inference_steps": 20
  }' | jq '.task_id'

  sleep 2
done

# Monitor workers
docker-compose logs celery_text_to_image -f
```

### 5.3 Concurrent Operations

Run frontend tests while checking backend:

```bash
# Terminal 1: Monitor API
docker-compose logs api -f

# Terminal 2: Monitor workers
docker-compose logs celery_text_to_image -f

# Terminal 3: Frontend (already running)
# Open http://localhost:3000 and generate multiple images

# Terminal 4: Check tasks
watch 'curl -s http://localhost:8000/api/v1/tasks | jq ".total"'
```

You should see:

- Multiple tasks queued
- Workers processing sequentially
- All complete successfully

---

## Phase 6: Stress Testing (Optional)

### 6.1 High Load Test

```bash
# Generate 20 image requests rapidly
python3 << 'EOF'
import requests
import concurrent.futures

def generate_image(index):
    response = requests.post(
        'http://localhost:8000/api/v1/generate/text-to-image',
        json={
            'prompt': f'Test image {index}',
            'num_inference_steps': 15
        }
    )
    return response.json()

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(generate_image, range(20)))
    print(f"Generated {len(results)} tasks")

# Monitor
curl http://localhost:8000/api/v1/tasks | jq '.total'
EOF
```

Expected: All complete within 5-10 minutes.

### 6.2 Memory/CPU Monitoring

```bash
# Watch resource usage
docker stats
```

Expected:

- CPU: 20-100% (depends on GPU availability)
- Memory: 2-6GB per worker
- No container crashes

---

## Troubleshooting Test Failures

### Test: API Health Check Failed

```bash
# Check service status
docker-compose ps api

# View logs
docker-compose logs api --tail 50

# Restart
docker-compose restart api

# Wait 10 seconds
sleep 10

# Retry test
curl http://localhost:8000/api/v1/health
```

### Test: Task Stuck in Processing

```bash
# Check worker status
docker-compose ps celery_text_to_image

# View worker logs
docker-compose logs celery_text_to_image --tail 100

# Restart worker
docker-compose restart celery_text_to_image

# Cancel stuck task if needed
curl -X DELETE http://localhost:8000/api/v1/tasks/TASK_ID
```

### Test: File Upload Fails

```bash
# Check file size (max 50MB default)
ls -lh /path/to/image.png

# Verify file format (PNG, JPG, GIF, WebP)
file /path/to/image.png

# Check file upload endpoint
curl -X POST http://localhost:8000/api/v1/analyze/caption \
  -F "image=@/path/to/image.png" \
  -v
```

### Test: Out of Memory

```bash
# Check memory usage
docker stats

# Reduce batch size
# In docker-compose.yml, lower the -c parameter
# celery -A app.tasks worker -l info -Q text_to_image -c 1

docker-compose down
docker-compose up -d

# Retry smaller test
```

### Test: GPU Not Used

```bash
# SSH into container and check GPU
docker-compose exec api nvidia-smi

# If GPU not detected:
# 1. Install NVIDIA Docker runtime
# 2. Update docker-compose.yml:
#    runtime: nvidia
# 3. Restart services
# 4. Verify torch sees CUDA:
docker-compose exec api python -c "import torch; print(torch.cuda.is_available())"
```

---

## Test Results Summary

Create a checklist of all tests:

```markdown
## Backend Tests

- [ ] Phase 1.1: Services started
- [ ] Phase 1.2: All services running
- [ ] Phase 1.3: API health check
- [ ] Phase 1.4: API documentation loaded
- [ ] Phase 1.5: Worker logs show ready

## Database Tests

- [ ] Phase 2.1: PostgreSQL connected
- [ ] Phase 2.2: Tables exist
- [ ] Phase 2.3: Query executed

## API Tests

- [ ] Phase 3.1: Text-to-Image submitted
- [ ] Phase 3.2: Task status polled
- [ ] Phase 3.3: Task completed
- [ ] Phase 3.4: Image downloaded
- [ ] Phase 3.5: Image-to-Image works
- [ ] Phase 3.6: Text-to-Video works
- [ ] Phase 3.7: Caption works
- [ ] Phase 3.8: OCR works
- [ ] Phase 3.9: List tasks works
- [ ] Phase 3.10: Cancel task works

## Frontend Tests

- [ ] Phase 4.1: Frontend started
- [ ] Phase 4.2: Home page loaded
- [ ] Phase 4.3: Health check passed
- [ ] Phase 4.4: Text-to-Image works
- [ ] Phase 4.5: Image-to-Image works
- [ ] Phase 4.6: Text-to-Video works
- [ ] Phase 4.7: Image-to-Text works
- [ ] Phase 4.8: Responsive design works
- [ ] Phase 4.9: Task history works
- [ ] Phase 4.10: Error handling works

## Integration Tests

- [ ] Phase 5.1: E2E test complete
- [ ] Phase 5.2: Performance acceptable
- [ ] Phase 5.3: Concurrent ops work
```

---

## Performance Benchmarks

Record your test results:

| Operation              | Duration | Status | Notes |
| ---------------------- | -------- | ------ | ----- |
| Text→Image (20 steps)  | 15-30s   | ✅/❌  |       |
| Image→Image (20 steps) | 10-20s   | ✅/❌  |       |
| Text→Video (16 frames) | 120-180s | ✅/❌  |       |
| Caption                | 3-8s     | ✅/❌  |       |
| OCR                    | 2-5s     | ✅/❌  |       |
| Understand             | 5-10s    | ✅/❌  |       |

---

## Next Steps

After all tests pass:

1. ✅ **Development**: Customize models in `app/config/settings.py`
2. ✅ **Enhancement**: Add features in `frontend/app/` or `app/api/`
3. ✅ **Deployment**: Follow [DEPLOYMENT.md](../DEPLOYMENT.md)
4. ✅ **Monitoring**: Set up logging and alerting
5. ✅ **Security**: Add authentication per [DEPLOYMENT.md](../DEPLOYMENT.md#security)

---

**All tests passed?** 🎉 Your system is production-ready!

**Issues found?** Check [QUICK_START_FULL_STACK.md](./QUICK_START_FULL_STACK.md#troubleshooting) troubleshooting section.
