import os
import logging
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from typing import List, Dict, Any, Optional
from PIL import Image
import io
import json
from crewai.tools import BaseTool

from crewai_tools import (
    ScrapeWebsiteTool, 
    SerperDevTool,
    YoutubeVideoSearchTool,
    WebsiteSearchTool
)

print("All tools imported successfully!")




logger = logging.getLogger(__name__)

class BrightDataSEOTool(BaseTool):
    name: str = "BrightData SEO Analysis Tool"
    description: str = "Specialized tool for SEO analysis using BrightData infrastructure"

    def _run(self, url: str) -> str:
        """Run SEO analysis using BrightData-like functionality"""
        try:
            # Simulate BrightData SEO analysis
            # In a real implementation, you would use the actual BrightData API
            logger.info(f"Analyzing {url} with BrightData SEO tool")
            
            # Basic implementation - in production, integrate with actual BrightData API
            analysis_data = {
                "url": url,
                "crawl_status": "completed",
                "pages_crawled": 1,
                "seo_score": self._calculate_seo_score(url),
                "issues_found": self._find_seo_issues(url),
                "recommendations": self._generate_recommendations(url)
            }
            
            return json.dumps(analysis_data, indent=2)
            
        except Exception as e:
            logger.error(f"Error in BrightData SEO analysis: {str(e)}")
            return f"Error analyzing {url}: {str(e)}"

    def _calculate_seo_score(self, url: str) -> int:
        """Calculate a simulated SEO score (0-100)"""
        # This is a simplified implementation
        # In production, use actual SEO metrics
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return 75  # Base score
            return 50
        except:
            return 30

    def _find_seo_issues(self, url: str) -> List[str]:
        """Find common SEO issues"""
        issues = []
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Check for common issues
            if not soup.find('title'):
                issues.append("Missing title tag")
            
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if not meta_desc or not meta_desc.get('content'):
                issues.append("Missing or empty meta description")
            
            if not soup.find('h1'):
                issues.append("Missing H1 tag")
                
            # Check for images without alt text
            images = soup.find_all('img')
            for img in images:
                if not img.get('alt'):
                    issues.append(f"Image without alt text: {img.get('src', 'unknown')}")
                    
        except Exception as e:
            issues.append(f"Error analyzing page: {str(e)}")
            
        return issues

    def _generate_recommendations(self, url: str) -> List[str]:
        """Generate SEO recommendations"""
        return [
            "Optimize page title with primary keywords",
            "Improve meta description to increase CTR",
            "Add structured data markup",
            "Improve internal linking structure",
            "Optimize images with descriptive alt text"
        ]


class MultiModalAnalysisTool(BaseTool):
    name: str = "Multi-Modal Content Analysis Tool"
    description: str = "Analyzes both text and images for SEO optimization"

    def _run(self, url: str) -> str:
        """Analyze both text and visual content"""
        try:
            logger.info(f"Performing multi-modal analysis of {url}")
            
            # Get page content
            response = requests.get(url, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Analyze text content
            text_analysis = self._analyze_text_content(soup)
            
            # Analyze images
            image_analysis = self._analyze_images(soup, url)
            
            # Combine results
            result = {
                "text_analysis": text_analysis,
                "image_analysis": image_analysis,
                "multimodal_score": self._calculate_multimodal_score(text_analysis, image_analysis)
            }
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            logger.error(f"Error in multi-modal analysis: {str(e)}")
            return f"Error analyzing {url}: {str(e)}"

    def _analyze_text_content(self, soup) -> Dict[str, Any]:
        """Analyze textual content for SEO"""
        text = soup.get_text()
        words = text.split()
        
        return {
            "word_count": len(words),
            "readability_score": self._calculate_readability(text),
            "keyword_density": self._analyze_keyword_density(text),
            "content_quality": "Good" if len(words) > 300 else "Needs improvement"
        }

    def _analyze_images(self, soup, base_url: str) -> List[Dict[str, Any]]:
        """Analyze images on the page"""
        images = []
        for img in soup.find_all('img'):
            try:
                src = img.get('src', '')
                if not src.startswith(('http://', 'https://')):
                    src = urljoin(base_url, src)
                
                image_data = {
                    "src": src,
                    "alt": img.get('alt', ''),
                    "has_alt": bool(img.get('alt')),
                    "file_size": self._get_image_size(src),
                    "seo_status": "Good" if img.get('alt') else "Needs alt text"
                }
                images.append(image_data)
            except Exception as e:
                logger.warning(f"Could not analyze image {src}: {str(e)}")
                
        return images

    def _get_image_size(self, image_url: str) -> Optional[str]:
        """Get image file size"""
        try:
            response = requests.get(image_url, stream=True, timeout=10)
            if response.status_code == 200:
                return f"{len(response.content) / 1024:.1f} KB"
        except:
            pass
        return "Unknown"

    def _calculate_readability(self, text: str) -> float:
        """Calculate readability score (simplified)"""
        sentences = text.split('.')
        words = text.split()
        if sentences and words:
            words_per_sentence = len(words) / len(sentences)
            return max(0, min(100, 100 - (words_per_sentence * 0.5)))
        return 50

    def _analyze_keyword_density(self, text: str) -> Dict[str, float]:
        """Analyze keyword density (simplified)"""
        words = text.lower().split()
        if not words:
            return {}
            
        word_count = len(words)
        common_words = ['seo', 'website', 'content', 'digital', 'marketing']
        density = {}
        
        for word in common_words:
            count = words.count(word)
            density[word] = (count / word_count) * 100 if word_count > 0 else 0
            
        return density

    def _calculate_multimodal_score(self, text_analysis: Dict, image_analysis: List) -> int:
        """Calculate overall multimodal score"""
        base_score = 70
        
        # Adjust based on text quality
        if text_analysis['word_count'] > 500:
            base_score += 10
        elif text_analysis['word_count'] < 200:
            base_score -= 15
            
        # Adjust based on images
        if image_analysis:
            images_with_alt = sum(1 for img in image_analysis if img['has_alt'])
            alt_percentage = (images_with_alt / len(image_analysis)) * 100
            base_score += (alt_percentage / 100) * 10
            
        return min(100, max(0, base_score))


class YouTubeRAGTool(BaseTool):
    name: str = "YouTube RAG Analysis Tool"
    description: str = "Extracts and analyzes YouTube video content for SEO insights"

    def _run(self, query: str) -> str:
        """Search for and analyze YouTube videos related to SEO"""
        try:
            logger.info(f"Searching YouTube for: {query}")
            
            # Simulate YouTube search and analysis
            # In production, use YouTube Data API
            videos = self._search_youtube_videos(query)
            analysis = self._analyze_videos(videos)
            
            return json.dumps({
                "search_query": query,
                "videos_found": len(videos),
                "videos": videos,
                "analysis": analysis
            }, indent=2)
            
        except Exception as e:
            logger.error(f"Error in YouTube RAG analysis: {str(e)}")
            return f"Error analyzing YouTube content: {str(e)}"

    def _search_youtube_videos(self, query: str) -> List[Dict[str, Any]]:
        """Search for YouTube videos (simulated)"""
        # This is a simplified implementation
        # In production, use the YouTube Data API
        sample_videos = [
            {
                "title": "SEO Tutorial for Beginners",
                "channel": "SEO Master",
                "views": "1.2M",
                "published_date": "2023-05-15",
                "relevance_score": 0.95
            },
            {
                "title": "Advanced SEO Techniques 2024",
                "channel": "Digital Marketing Pro",
                "views": "850K",
                "published_date": "2024-01-20",
                "relevance_score": 0.88
            },
            {
                "title": "How to Do Keyword Research",
                "channel": "SEO Simplified",
                "views": "500K",
                "published_date": "2023-11-10",
                "relevance_score": 0.82
            }
        ]
        
        return sample_videos

    def _analyze_videos(self, videos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze YouTube videos for SEO insights"""
        if not videos:
            return {"message": "No videos found for analysis"}
            
        total_views = sum(int(v['views'].replace('K', '000').replace('M', '000000').replace('.', '')) 
                         for v in videos if 'views' in v)
        avg_relevance = sum(v.get('relevance_score', 0) for v in videos) / len(videos)
        
        return {
            "total_views_analyzed": total_views,
            "average_relevance_score": avg_relevance,
            "content_trends": self._extract_content_trends(videos),
            "recommended_topics": self._suggest_topics(videos)
        }

    def _extract_content_trends(self, videos: List[Dict[str, Any]]) -> List[str]:
        """Extract content trends from video titles"""
        trends = []
        for video in videos:
            title = video.get('title', '').lower()
            if '2024' in title:
                trends.append("Focus on current year trends")
            if 'tutorial' in title or 'guide' in title:
                trends.append("Educational content popular")
            if 'ai' in title or 'artificial intelligence' in title:
                trends.append("AI integration in SEO")
                
        return list(set(trends))

    def _suggest_topics(self, videos: List[Dict[str, Any]]) -> List[str]:
        """Suggest content topics based on video analysis"""
        return [
            "Latest SEO algorithm updates",
            "Voice search optimization",
            "Video SEO strategies",
            "Local SEO techniques",
            "E-A-T (Expertise, Authoritativeness, Trustworthiness) implementation"
        ]