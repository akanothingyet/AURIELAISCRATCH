"""
AurielAI Integration Tests - Video Processing Pipeline
Elite video transformation end-to-end testing
"""

import pytest
import asyncio
import json
import time
from pathlib import Path
from typing import Dict, List, Any

import httpx
from testcontainers.compose import DockerCompose

# Test configuration
TEST_CONFIG = {
    "api_base_url": "http://localhost:8000",
    "timeout": 300,  # 5 minutes max per test
    "quality_thresholds": {
        "elite": 0.9,
        "premium": 0.8,
        "standard": 0.7
    }
}

class AurielAITestClient:
    """Test client for AurielAI API interactions"""
    
    def __init__(self, base_url: str = TEST_CONFIG["api_base_url"]):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=TEST_CONFIG["timeout"])
    
    async def upload_video(self, video_path: str) -> str:
        """Upload video and return upload ID"""
        with open(video_path, "rb") as video_file:
            files = {"video": video_file}
            response = await self.client.post(f"{self.base_url}/api/upload", files=files)
            response.raise_for_status()
            return response.json()["upload_id"]
    
    async def process_video(self, upload_id: str, settings: Dict[str, Any]) -> str:
        """Start video processing and return job ID"""
        payload = {"upload_id": upload_id, **settings}
        response = await self.client.post(f"{self.base_url}/api/videos/process", json=payload)
        response.raise_for_status()
        return response.json()["job_id"]
    
    async def get_processing_status(self, job_id: str) -> Dict[str, Any]:
        """Get current processing status"""
        response = await self.client.get(f"{self.base_url}/api/videos/status/{job_id}")
        response.raise_for_status()
        return response.json()
    
    async def wait_for_completion(self, job_id: str, timeout: int = 600) -> Dict[str, Any]:
        """Wait for processing to complete"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            status = await self.get_processing_status(job_id)
            
            if status["status"] in ["completed", "failed"]:
                return status
            
            await asyncio.sleep(5)  # Check every 5 seconds
        
        raise TimeoutError(f"Processing did not complete within {timeout} seconds")
    
    async def get_service_health(self) -> Dict[str, Any]:
        """Check health of all AI services"""
        response = await self.client.get(f"{self.base_url}/api/health/services")
        response.raise_for_status()
        return response.json()


@pytest.fixture(scope="session")
async def test_client():
    """Create test client for API interactions"""
    client = AurielAITestClient()
    yield client
    await client.client.aclose()


@pytest.fixture(scope="session") 
def sample_videos():
    """Load sample video fixtures"""
    fixtures_path = Path(__file__).parent.parent / "fixtures" / "sample_videos.json"
    with open(fixtures_path) as f:
        return json.load(f)


@pytest.fixture(scope="session")
def docker_services():
    """Start Docker Compose services for testing"""
    compose_path = Path(__file__).parent.parent.parent
    
    with DockerCompose(str(compose_path), compose_file_name="docker-compose.yml") as compose:
        # Wait for services to be ready
        compose.wait_for("http://localhost:8000/health")
        yield compose


class TestVideoProcessingPipeline:
    """Test the complete video processing pipeline"""
    
    @pytest.mark.asyncio
    async def test_service_health(self, test_client: AurielAITestClient):
        """Verify all AI services are healthy"""
        health_status = await test_client.get_service_health()
        
        # Check critical services
        critical_services = [
            "scene-detector", "object-tracking", "face-emotion",
            "speech-to-text", "music-detection", 
            "thumbnail-creator", "title-generator"
        ]
        
        for service in critical_services:
            assert service in health_status
            assert health_status[service]["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_high_quality_processing(self, test_client: AurielAITestClient, sample_videos):
        """Test elite quality video processing"""
        scenario = next(s for s in sample_videos["test_scenarios"] if s["name"] == "High Quality Processing")
        video = next(v for v in sample_videos["sample_videos"] if v["id"] == scenario["video_id"])
        
        # Upload video
        upload_id = await test_client.upload_video(video["path"])
        
        # Start processing
        job_id = await test_client.process_video(upload_id, scenario["processing_settings"])
        
        # Wait for completion
        result = await test_client.wait_for_completion(job_id)
        
        # Verify results
        assert result["status"] == "completed"
        assert result["progress"] == 100
        assert len(result["clips"]) >= scenario["expected_results"]["clips_generated"]
        assert result["quality_score"] >= scenario["expected_results"]["quality_score_min"]
    
    @pytest.mark.asyncio 
    async def test_fast_processing(self, test_client: AurielAITestClient, sample_videos):
        """Test fast processing for TikTok content"""
        scenario = next(s for s in sample_videos["test_scenarios"] if s["name"] == "Fast Processing")
        video = next(v for v in sample_videos["sample_videos"] if v["id"] == scenario["video_id"])
        
        start_time = time.time()
        
        # Upload and process
        upload_id = await test_client.upload_video(video["path"])
        job_id = await test_client.process_video(upload_id, scenario["processing_settings"])
        result = await test_client.wait_for_completion(job_id)
        
        processing_time = time.time() - start_time
        
        # Verify speed and quality
        assert result["status"] == "completed"
        assert processing_time <= scenario["expected_results"]["processing_time_max"]
        assert result["quality_score"] >= scenario["expected_results"]["quality_score_min"]
    
    @pytest.mark.asyncio
    async def test_multi_platform_processing(self, test_client: AurielAITestClient, sample_videos):
        """Test processing for multiple platforms simultaneously"""
        scenario = next(s for s in sample_videos["test_scenarios"] if s["name"] == "Multi-Platform")
        video = next(v for v in sample_videos["sample_videos"] if v["id"] == scenario["video_id"])
        
        # Upload video
        upload_id = await test_client.upload_video(video["path"])
        
        # Process for multiple platforms
        job_id = await test_client.process_video(upload_id, scenario["processing_settings"])
        result = await test_client.wait_for_completion(job_id)
        
        # Verify platform-specific outputs
        assert result["status"] == "completed"
        assert len(result["platform_outputs"]) == len(scenario["processing_settings"]["platforms"])
        
        for platform in scenario["processing_settings"]["platforms"]:
            assert platform in result["platform_outputs"]
            platform_clips = result["platform_outputs"][platform]
            assert len(platform_clips) > 0
    
    @pytest.mark.asyncio
    async def test_error_handling(self, test_client: AurielAITestClient):
        """Test error handling for invalid inputs"""
        # Test invalid video format
        with pytest.raises(httpx.HTTPStatusError):
            await test_client.upload_video("/invalid/path/video.txt")
        
        # Test invalid processing settings
        with pytest.raises(httpx.HTTPStatusError):
            await test_client.process_video("invalid_id", {"invalid": "settings"})
    
    @pytest.mark.asyncio
    async def test_concurrent_processing(self, test_client: AurielAITestClient, sample_videos):
        """Test concurrent video processing"""
        videos = sample_videos["sample_videos"][:3]  # Process 3 videos concurrently
        
        # Start all uploads concurrently
        upload_tasks = [test_client.upload_video(video["path"]) for video in videos]
        upload_ids = await asyncio.gather(*upload_tasks)
        
        # Start all processing concurrently
        processing_settings = {
            "quality": "standard",
            "platform": "tiktok",
            "target_duration": 15
        }
        
        process_tasks = [
            test_client.process_video(upload_id, processing_settings) 
            for upload_id in upload_ids
        ]
        job_ids = await asyncio.gather(*process_tasks)
        
        # Wait for all to complete
        completion_tasks = [
            test_client.wait_for_completion(job_id) 
            for job_id in job_ids
        ]
        results = await asyncio.gather(*completion_tasks)
        
        # Verify all completed successfully
        for result in results:
            assert result["status"] == "completed"
            assert result["progress"] == 100


class TestServiceIntegration:
    """Test integration between AI services"""
    
    @pytest.mark.asyncio
    async def test_analysis_pipeline(self, test_client: AurielAITestClient):
        """Test analysis services working together"""
        # Test data for analysis pipeline
        test_video_path = "/fixtures/videos/sample_short.mp4"
        
        upload_id = await test_client.upload_video(test_video_path)
        
        # Test individual service integration
        analysis_request = {
            "video_id": upload_id,
            "services": ["scene-detector", "object-tracking", "face-emotion"]
        }
        
        response = await test_client.client.post(
            f"{test_client.base_url}/api/analysis/pipeline", 
            json=analysis_request
        )
        
        assert response.status_code == 200
        result = response.json()
        
        # Verify integrated analysis results
        assert "scene_segments" in result
        assert "tracked_objects" in result  
        assert "emotion_timeline" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])