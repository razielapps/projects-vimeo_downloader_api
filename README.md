# Vimeo Video Downloader API

A Django REST API for downloading Vimeo videos with chunked streaming, progress tracking, and video-audio merging capabilities.

## Features

- **Video Processing**: Submit Vimeo URLs and extract streaming data (playlist.json/master.json)
- **Chunked Downloads**: Download videos in segments for better reliability
- **Progress Tracking**: Real-time download progress with estimated time
- **Multiple Resolutions**: Support for various video qualities
- **Video-Audio Merging**: Automatic merging of video and audio streams
- **User Management**: Per-user video and download tracking
- **Streaming Responses**: Efficient chunked data transfer

## Tech Stack

- **Backend**: Django 4.x, Django REST Framework
- **Video Processing**: moviepy, requests
- **Database**: PostgreSQL/MySQL/SQLite (via Django ORM)
- **Authentication**: JWT/Session Authentication
- **Async Processing**: Threading (Celery recommended for production)

## Installationhttps://github.com/razielapps/projects-vimeo_downloader_api

### Prerequisites
- Python 3.8+
- pip
- Virtual environment (recommended)

### Setup

1. **Clone and navigate to project**
```bash
git clone https://github.com/razielapps/projects-vimeo_downloader_api
cd projects-vimeo_downloader_api

```

2. **Create and activate virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install django djangorestframework requests moviepy tqdm python-decouple
```

4. **Configure environment variables**
Create a `.env` file in the project root:
```env
SECRET_KEY=your-django-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

5. **Run migrations**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Create superuser**
```bash
python manage.py createsuperuser
```

7. **Run development server**
```bash
python manage.py runserver
```

## API Endpoints

### Health Check
- `GET /api/health/` - Check API status

### Video Management
- `POST /api/submit-url/` - Submit Vimeo URL for processing
- `GET /api/video-info/<uuid:video_id>/` - Get video information
- `GET /api/user-videos/` - Get all user's videos

### Download Management
- `POST /api/start-download/` - Start download with selected resolution
- `GET /api/stream-chunk/<uuid:download_id>/` - Stream specific chunk
- `GET /api/download-progress/<uuid:download_id>/` - Get download progress
- `POST /api/merge-video-audio/<uuid:download_id>/` - Merge video and audio
- `GET /api/user-downloads/` - Get all user's downloads

## Usage Examples

### 1. Submit Video URL
```bash
curl -X POST http://localhost:8000/api/submit-url/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your-token>" \
  -d '{"url": "https://vimeo.com/123456789"}'
```

Response:
```json
{
  "message": "Video submitted for processing",
  "video_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 2. Check Video Info
```bash
curl http://localhost:8000/api/video-info/550e8400-e29b-41d4-a716-446655440000/ \
  -H "Authorization: Bearer <your-token>"
```

Response:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "original_url": "https://vimeo.com/123456789",
  "title": "Sample Video",
  "thumbnail_url": "https://i.vimeocdn.com/video/123456_1280x720.jpg",
  "duration": 360,
  "available_resolutions": ["1080p", "720p", "480p"],
  "status": "ready",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### 3. Start Download
```bash
curl -X POST http://localhost:8000/api/start-download/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your-token>" \
  -d '{
    "video_id": "550e8400-e29b-41d4-a716-446655440000",
    "resolution": "720p"
  }'
```

Response:
```json
{
  "message": "Download started",
  "download_id": "660e8400-e29b-41d4-a716-446655440001"
}
```

### 4. Stream Chunks (Frontend Implementation)
```javascript
async function downloadVideo(downloadId, totalChunks) {
  const chunks = [];
  
  for (let i = 0; i < totalChunks; i++) {
    const response = await fetch(
      `/api/stream-chunk/${downloadId}/?chunk=${i}&type=video`,
      {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      }
    );
    
    const chunk = await response.blob();
    chunks.push(chunk);
    
    // Update UI progress
    const progress = ((i + 1) / totalChunks) * 100;
    updateProgressBar(progress);
  }
  
  // Merge chunks
  const fullVideo = new Blob(chunks, { type: 'video/mp4' });
  return fullVideo;
}
```

## Frontend Integration

### React Component Example
```jsx
import React, { useState } from 'react';
import axios from 'axios';

const VimeoDownloader = () => {
  const [url, setUrl] = useState('');
  const [videoInfo, setVideoInfo] = useState(null);
  const [selectedResolution, setSelectedResolution] = useState('');
  const [downloadProgress, setDownloadProgress] = useState(0);

  const submitVideo = async () => {
    try {
      const response = await axios.post('/api/submit-url/', { url });
      const videoId = response.data.video_id;
      
      // Poll for video info
      const checkVideo = setInterval(async () => {
        const info = await axios.get(`/api/video-info/${videoId}/`);
        if (info.data.status === 'ready') {
          clearInterval(checkVideo);
          setVideoInfo(info.data);
        }
      }, 2000);
    } catch (error) {
      console.error('Error submitting video:', error);
    }
  };

  const startDownload = async () => {
    if (!videoInfo || !selectedResolution) return;
    
    try {
      const response = await axios.post('/api/start-download/', {
        video_id: videoInfo.id,
        resolution: selectedResolution
      });
      
      const downloadId = response.data.download_id;
      await downloadChunks(downloadId);
    } catch (error) {
      console.error('Error starting download:', error);
    }
  };

  const downloadChunks = async (downloadId) => {
    // First get download info
    const downloadInfo = await axios.get(`/api/download-progress/${downloadId}/`);
    const totalChunks = downloadInfo.data.total_chunks;
    
    // Download all chunks
    for (let i = 0; i < totalChunks; i++) {
      const response = await axios.get(
        `/api/stream-chunk/${downloadId}/?chunk=${i}&type=video`,
        { responseType: 'blob' }
      );
      
      // Save chunk locally
      saveChunkLocally(response.data, i);
      
      // Update progress
      const progress = ((i + 1) / totalChunks) * 100;
      setDownloadProgress(progress);
    }
    
    // Merge video and audio
    await axios.post(`/api/merge-video-audio/${downloadId}/`);
  };

  return (
    <div>
      <input
        type="text"
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        placeholder="Enter Vimeo URL"
      />
      <button onClick={submitVideo}>Process Video</button>
      
      {videoInfo && (
        <div>
          <h2>{videoInfo.title}</h2>
          <select 
            value={selectedResolution}
            onChange={(e) => setSelectedResolution(e.target.value)}
          >
            <option value="">Select Resolution</option>
            {videoInfo.available_resolutions.map(res => (
              <option key={res} value={res}>{res}</option>
            ))}
          </select>
          <button onClick={startDownload}>Download</button>
        </div>
      )}
      
      {downloadProgress > 0 && (
        <div>
          <progress value={downloadProgress} max="100" />
          <span>{downloadProgress.toFixed(1)}%</span>
        </div>
      )}
    </div>
  );
};
```

## Database Schema

### VimeoVideo Model
- `id`: UUID primary key
- `user`: Foreign key to User
- `original_url`: Vimeo video URL
- `playlist_json`: Extracted streaming data
- `available_resolutions`: List of available qualities
- `status`: Processing status (pending/processing/ready/error)

### VideoDownload Model
- `id`: UUID primary key
- `video`: Foreign key to VimeoVideo
- `resolution`: Selected video quality
- `progress`: Download progress (0.0 to 1.0)
- `status`: Download status
- `estimated_duration`: Estimated download time

## Configuration

### Django Settings
Add to `settings.py`:
```python
INSTALLED_APPS = [
    'rest_framework',
    'rest_framework.authtoken',
    'your_app',
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

# File upload settings
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# CORS settings (for frontend)
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
```

## Production Deployment

### 1. Use Production Database
```python
# settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'vimeo_downloader',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 2. Implement Celery for Background Tasks
```python
# celery.py
from celery import Celery

app = Celery('vimeo_downloader')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# tasks.py
from celery import shared_task

@shared_task
def process_vimeo_url_task(video_id):
    # Your processing logic here
    pass
```

### 3. Add Redis for Caching
```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

### 4. Configure File Storage
```python
# Use S3 for production
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
AWS_ACCESS_KEY_ID = 'your-access-key'
AWS_SECRET_ACCESS_KEY = 'your-secret-key'
AWS_STORAGE_BUCKET_NAME = 'your-bucket-name'
```

## Security Considerations

1. **Rate Limiting**: Implement to prevent abuse
2. **Authentication**: Use JWT tokens for API access
3. **Input Validation**: Sanitize all user inputs
4. **File Size Limits**: Restrict maximum download sizes
5. **CORS**: Configure properly for your frontend domain
6. **HTTPS**: Always use in production

## Error Handling

The API includes comprehensive error handling for:
- Invalid URLs
- Network failures
- Processing errors
- Authentication failures
- Rate limit violations

## Testing

Run tests with:
```bash
python manage.py test
```

Or test specific endpoints with:
```bash
python -m pytest tests/test_views.py -v
```

## License

This project is for educational purposes. Ensure compliance with Vimeo's Terms of Service and copyright laws before use in production.

## Support

For issues and questions:
1. Check the troubleshooting section below
2. Open an issue on GitHub
3. Review Django and DRF documentation

---

**Note**: This tool should only be used for downloading content you have permission to download, in compliance with Vimeo's Terms of Service and applicable copyright laws.

Made by Conscience Ekhomwandolor with [tap_drf](https://github.com/razielapps/tap_drf)