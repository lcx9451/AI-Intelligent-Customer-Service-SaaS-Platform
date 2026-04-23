"""视频分析服务。

处理视频内容分析：
- 视频帧提取
- 内容分析
- 文字提取
"""

from typing import Optional
from app.core.config import get_settings
from app.services.ai_service import ai_service

from app.core.logging import get_logger
logger = get_logger()


class VideoAnalysisService:
    """Handles video content analysis using AI vision models."""

    async def analyze_video(
        self,
        video_url: str,
        analysis_type: str = "general",
    ) -> dict:
        """Analyze video content and extract insights."""
        try:
            frames = await self._extract_key_frames(video_url)
            analyses = []
            for frame_url in frames[:5]:
                frame_analysis = await ai_service.analyze_image(
                    image_url=frame_url,
                    prompt=self._build_video_prompt(analysis_type),
                )
                analyses.append(frame_analysis)

            return {
                "video_url": video_url,
                "analysis_type": analysis_type,
                "frames_analyzed": len(analyses),
                "analyses": analyses,
                "summary": self._generate_summary(analyses, analysis_type),
                "model_used": "qwen-vl",
            }
        except Exception as exc:
            logger.error("Video analysis failed: %s", exc)
            return self._fallback_analysis(video_url, analysis_type)

    async def _extract_key_frames(self, video_url: str) -> list[str]:
        """Extract key frames from video."""
        try:
            import httpx
            import tempfile
            import os

            async with httpx.AsyncClient() as client:
                resp = await client.get(video_url, timeout=60)
                resp.raise_for_status()

            with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp:
                tmp.write(resp.content)
                tmp_path = tmp.name

            try:
                import cv2
                cap = cv2.VideoCapture(tmp_path)
                frames = []
                frame_count = 0
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    if frame_count % 30 == 0:
                        import base64
                        _, buffer = cv2.imencode('.jpg', frame)
                        frame_b64 = base64.b64encode(buffer).decode()
                        frames.append(f"data:image/jpeg;base64,{frame_b64}")
                    frame_count += 1
                    if len(frames) >= 10:
                        break
                cap.release()
                return frames
            except ImportError:
                logger.warning("OpenCV not available, using single frame extraction")
                return [video_url]
            finally:
                os.unlink(tmp_path)
        except Exception as exc:
            logger.error("Frame extraction failed: %s", exc)
            return [video_url]

    def _build_video_prompt(self, analysis_type: str) -> str:
        """Build analysis prompt based on type."""
        prompts = {
            "general": "Describe this video frame in detail. What objects, people, text, and scenes are visible?",
            "product": "Identify any products in this frame. Describe their condition, packaging, and visible details.",
            "document": "Extract all visible text from this frame. Identify document type and key information.",
            "safety": "Identify any safety hazards, inappropriate content, or policy violations in this frame.",
            "emotion": "Analyze the emotional state of people visible in this frame. Describe facial expressions and body language.",
        }
        return prompts.get(analysis_type, prompts["general"])

    def _generate_summary(self, analyses: list[dict], analysis_type: str) -> str:
        """Generate summary from multiple frame analyses."""
        if not analyses:
            return "No frames available for analysis"
        
        descriptions = [a.get("description", "") for a in analyses if a.get("description")]
        if not descriptions:
            return "Analysis unavailable"
        
        return f"Analyzed {len(descriptions)} frames. Key observations: {'; '.join(descriptions[:3])}"

    async def _fallback_analysis(self, video_url: str, analysis_type: str) -> dict:
        """Return fallback analysis when full analysis fails."""
        return {
            "video_url": video_url,
            "analysis_type": analysis_type,
            "frames_analyzed": 0,
            "analyses": [],
            "summary": "Video analysis unavailable - processing error",
            "model_used": "fallback",
        }


video_analysis_service = VideoAnalysisService()
