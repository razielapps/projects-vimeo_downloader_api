from rest_framework import serializers
from .models import VimeoVideo, VideoDownload

class VimeoVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = VimeoVideo
        fields = [
            'id', 'original_url', 'title', 'thumbnail_url', 
            'duration', 'available_resolutions', 'status', 'created_at'
        ]
        read_only_fields = fields

class VideoDownloadSerializer(serializers.ModelSerializer):
    video_details = VimeoVideoSerializer(source='video', read_only=True)
    
    class Meta:
        model = VideoDownload
        fields = [
            'id', 'video', 'video_details', 'resolution', 'status',
            'progress', 'file_size', 'estimated_duration',
            'downloaded_chunks', 'total_chunks', 'created_at',
            'started_at', 'completed_at'
        ]
        read_only_fields = fields

class CreateVideoRequestSerializer(serializers.Serializer):
    url = serializers.URLField(required=True)
    
class CreateDownloadRequestSerializer(serializers.Serializer):
    video_id = serializers.UUIDField(required=True)
    resolution = serializers.CharField(required=True)