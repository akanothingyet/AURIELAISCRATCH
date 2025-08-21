"""
AurielAI Performance Benchmarks
Elite video transformation performance testing and optimization validation
"""

import time
import asyncio
import json
import statistics
from pathlib import Path
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor

import psutil
import GPUtil
import httpx


@dataclass
class BenchmarkResult:
    """Performance benchmark result"""
    service_name: str
    test_name: str
    duration: float
    cpu_usage: float
    memory_usage: float
    gpu_usage: float
    throughput: float
    success: bool
    error_message: str = ""


class PerformanceMonitor:
    """Monitor system performance during tests"""
    
    def __init__(self):
        self.monitoring = False
        self.metrics = []
    
    def start_monitoring(self):
        """Start monitoring system resources"""
        self.monitoring = True
        self.metrics = []
        asyncio.create_task(self._monitor_loop())
    
    def stop_monitoring(self) -> Dict[str, float]:
        """Stop monitoring and return average metrics"""
        self.monitoring = False
        
        if not self.metrics:
            return {"cpu": 0, "memory": 0, "gpu": 0}
        
        cpu_avg = statistics.mean([m["cpu"] for m in self.metrics])
        memory_avg = statistics.mean([m["memory"] for m in self.metrics])
        gpu_avg = statistics.mean([m["gpu"] for m in self.metrics])
        
        return {
            "cpu": cpu_avg,
            "memory": memory_avg, 
            "gpu": gpu_avg
        }
    
    async def _monitor_loop(self):
        """Monitor loop running every second"""
        while self.monitoring:
            cpu_percent = psutil.cpu_percent()
            memory_percent = psutil.virtual_memory().percent
            
            # GPU monitoring
            gpu_percent = 0
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    gpu_percent = sum(gpu.load * 100 for gpu in gpus) / len(gpus)
            except:
                pass
            
            self.metrics.append({
                "cpu": cpu_percent,
                "memory": memory_percent,
                "gpu": gpu_percent
            })
            
            await asyncio.sleep(1)


class AurielAIBenchmark:
    """Performance benchmark suite for AurielAI services"""
    
    def __init__(self, api_base_url: str = "http://localhost:8000"):
        self.api_base_url = api_base_url
        self.client = httpx.AsyncClient(timeout=300)
        self.monitor = PerformanceMonitor()
        self.results: List[BenchmarkResult] = []
    
    async def benchmark_service(
        self, 
        service_name: str, 
        endpoint: str, 
        payload: Dict[str, Any],
        test_name: str = "default",
        iterations: int = 5
    ) -> BenchmarkResult:
        """Benchmark a single service"""
        
        durations = []
        success_count = 0
        error_message = ""
        
        for i in range(iterations):
            self.monitor.start_monitoring()
            start_time = time.time()
            
            try:
                response = await self.client.post(f"{self.api_base_url}{endpoint}", json=payload)
                response.raise_for_status()
                success_count += 1
            except Exception as e:
                error_message = str(e)
            
            duration = time.time() - start_time
            durations.append(duration)
            
            # Brief pause between iterations
            await asyncio.sleep(1)
        
        metrics = self.monitor.stop_monitoring()
        
        avg_duration = statistics.mean(durations)
        throughput = 1.0 / avg_duration if avg_duration > 0 else 0
        success_rate = success_count / iterations
        
        result = BenchmarkResult(
            service_name=service_name,
            test_name=test_name,
            duration=avg_duration,
            cpu_usage=metrics["cpu"],
            memory_usage=metrics["memory"],
            gpu_usage=metrics["gpu"],
            throughput=throughput,
            success=success_rate >= 0.8,  # 80% success rate required
            error_message=error_message
        )
        
        self.results.append(result)
        return result
    
    async def benchmark_analysis_services(self) -> List[BenchmarkResult]:
        """Benchmark all analysis services"""
        test_payload = {
            "video_path": "/fixtures/videos/sample_short.mp4",
            "config": {"batch_size": 1}
        }
        
        services = [
            ("scene-detector", "/api/services/analysis/scene-detector/analyze"),
            ("object-tracking", "/api/services/analysis/object-tracking/track"),
            ("face-emotion", "/api/services/analysis/face-emotion/analyze"),
            ("motion-analysis", "/api/services/analysis/motion-analysis/analyze"),
            ("quality-assessment", "/api/services/analysis/quality-assessment/assess"),
        ]
        
        results = []
        for service_name, endpoint in services:
            print(f"Benchmarking {service_name}...")
            result = await self.benchmark_service(service_name, endpoint, test_payload)
            results.append(result)
            print(f"  Duration: {result.duration:.2f}s, CPU: {result.cpu_usage:.1f}%, Success: {result.success}")
        
        return results
    
    async def benchmark_audio_services(self) -> List[BenchmarkResult]:
        """Benchmark audio processing services"""
        test_payload = {
            "audio_path": "/fixtures/audio/sample_audio.wav",
            "config": {"sample_rate": 16000}
        }
        
        services = [
            ("speech-to-text", "/api/services/audio/speech-to-text/transcribe"),
            ("music-detection", "/api/services/audio/music-detection/detect"),
            ("voice-emotion", "/api/services/audio/voice-emotion/analyze"),
            ("audio-quality", "/api/services/audio/audio-quality/assess"),
        ]
        
        results = []
        for service_name, endpoint in services:
            print(f"Benchmarking {service_name}...")
            result = await self.benchmark_service(service_name, endpoint, test_payload)
            results.append(result)
            print(f"  Duration: {result.duration:.2f}s, CPU: {result.cpu_usage:.1f}%, Success: {result.success}")
        
        return results
    
    async def benchmark_generation_services(self) -> List[BenchmarkResult]:
        """Benchmark content generation services"""
        test_payload = {
            "video_path": "/fixtures/videos/sample_short.mp4",
            "style": "engaging",
            "platform": "tiktok"
        }
        
        services = [
            ("thumbnail-creator", "/api/services/generation/thumbnail-creator/create"),
            ("title-generator", "/api/services/generation/title-generator/generate"),
            ("caption-writer", "/api/services/generation/caption-writer/write"),
        ]
        
        results = []
        for service_name, endpoint in services:
            print(f"Benchmarking {service_name}...")
            result = await self.benchmark_service(service_name, endpoint, test_payload)
            results.append(result)
            print(f"  Duration: {result.duration:.2f}s, CPU: {result.cpu_usage:.1f}%, Success: {result.success}")
        
        return results
    
    async def benchmark_end_to_end_pipeline(self) -> BenchmarkResult:
        """Benchmark complete video processing pipeline"""
        pipeline_payload = {
            "video_path": "/fixtures/videos/sample_medium.mp4",
            "platform": "tiktok",
            "quality": "premium",
            "target_duration": 15
        }
        
        print("Benchmarking end-to-end pipeline...")
        result = await self.benchmark_service(
            "end-to-end-pipeline", 
            "/api/videos/process", 
            pipeline_payload,
            "complete_processing",
            iterations=3  # Fewer iterations for long-running test
        )
        
        print(f"  Duration: {result.duration:.2f}s, Success: {result.success}")
        return result
    
    async def benchmark_concurrent_load(self, concurrent_requests: int = 5) -> List[BenchmarkResult]:
        """Test performance under concurrent load"""
        test_payload = {
            "video_path": "/fixtures/videos/sample_short.mp4",
            "config": {"batch_size": 1}
        }
        
        print(f"Benchmarking concurrent load ({concurrent_requests} requests)...")
        
        async def single_request():
            return await self.benchmark_service(
                "scene-detector",
                "/api/services/analysis/scene-detector/analyze",
                test_payload,
                f"concurrent_load_{concurrent_requests}",
                iterations=1
            )
        
        # Run concurrent requests
        tasks = [single_request() for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        
        # Calculate aggregate metrics
        avg_duration = statistics.mean([r.duration for r in results])
        success_rate = sum(1 for r in results if r.success) / len(results)
        
        print(f"  Avg Duration: {avg_duration:.2f}s, Success Rate: {success_rate:.1%}")
        return results
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        if not self.results:
            return {"error": "No benchmark results available"}
        
        # Group results by service
        service_results = {}
        for result in self.results:
            if result.service_name not in service_results:
                service_results[result.service_name] = []
            service_results[result.service_name].append(result)
        
        # Calculate summary statistics
        summary = {
            "total_tests": len(self.results),
            "successful_tests": sum(1 for r in self.results if r.success),
            "average_duration": statistics.mean([r.duration for r in self.results]),
            "average_cpu_usage": statistics.mean([r.cpu_usage for r in self.results]),
            "average_memory_usage": statistics.mean([r.memory_usage for r in self.results]),
            "average_gpu_usage": statistics.mean([r.gpu_usage for r in self.results]),
        }
        
        # Service-specific performance
        service_performance = {}
        for service, results in service_results.items():
            service_performance[service] = {
                "average_duration": statistics.mean([r.duration for r in results]),
                "success_rate": sum(1 for r in results if r.success) / len(results),
                "throughput": statistics.mean([r.throughput for r in results]),
                "resource_usage": {
                    "cpu": statistics.mean([r.cpu_usage for r in results]),
                    "memory": statistics.mean([r.memory_usage for r in results]),
                    "gpu": statistics.mean([r.gpu_usage for r in results]),
                }
            }
        
        # Performance targets for elite service
        targets = {
            "scene_detection_max_duration": 5.0,  # seconds
            "speech_to_text_max_duration": 10.0,
            "thumbnail_generation_max_duration": 3.0,
            "end_to_end_max_duration": 300.0,  # 5 minutes
            "min_success_rate": 0.95,
            "max_cpu_usage": 80.0,  # percent
            "max_memory_usage": 85.0,  # percent
        }
        
        return {
            "summary": summary,
            "service_performance": service_performance,
            "performance_targets": targets,
            "detailed_results": [
                {
                    "service": r.service_name,
                    "test": r.test_name,
                    "duration": r.duration,
                    "success": r.success,
                    "throughput": r.throughput,
                    "resources": {
                        "cpu": r.cpu_usage,
                        "memory": r.memory_usage,
                        "gpu": r.gpu_usage
                    }
                }
                for r in self.results
            ]
        }
    
    def save_report(self, output_path: str):
        """Save performance report to file"""
        report = self.generate_report()
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"Performance report saved to {output_path}")


async def main():
    """Run complete benchmark suite"""
    benchmark = AurielAIBenchmark()
    
    print("🚀 AurielAI Performance Benchmark Suite")
    print("=" * 50)
    
    # Run benchmarks
    await benchmark.benchmark_analysis_services()
    await benchmark.benchmark_audio_services() 
    await benchmark.benchmark_generation_services()
    await benchmark.benchmark_end_to_end_pipeline()
    await benchmark.benchmark_concurrent_load()
    
    # Generate and save report
    report_path = f"performance_report_{int(time.time())}.json"
    benchmark.save_report(report_path)
    
    # Print summary
    report = benchmark.generate_report()
    print("\n📊 Performance Summary:")
    print(f"  Total Tests: {report['summary']['total_tests']}")
    print(f"  Success Rate: {report['summary']['successful_tests'] / report['summary']['total_tests']:.1%}")
    print(f"  Average Duration: {report['summary']['average_duration']:.2f}s")
    print(f"  Average CPU Usage: {report['summary']['average_cpu_usage']:.1f}%")
    print(f"  Average GPU Usage: {report['summary']['average_gpu_usage']:.1f}%")


if __name__ == "__main__":
    asyncio.run(main())