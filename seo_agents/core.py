import os
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from crewai import Agent, Task, Crew, Process
from litellm import completion

from .tools import BrightDataSEOTool, MultiModalAnalysisTool, YouTubeRAGTool
from .utils import setup_logging, format_seo_report, ErrorHandler

logger = setup_logging()

class LLMConfig:
    """LLM configuration handler"""
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        # Test the connection
        self._test_connection()
    
    def _test_connection(self):
        """Test OpenAI API connection"""
        try:
            response = completion(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Test connection"}],
                api_key=self.api_key,
                max_tokens=5
            )
            logger.info("✅ OpenAI API connection successful")
        except Exception as e:
            logger.error(f"❌ OpenAI API connection failed: {e}")
            raise
    
    @property
    def config(self):
        """Get LLM configuration"""
        return {
            "model": "gpt-4",  # Try with GPT-4, fallback to 3.5 if needed
            "api_key": self.api_key,
            "temperature": 0.1,
            "max_tokens": 4000
        }
    
    @property
    def config_gpt35(self):
        """Get GPT-3.5 configuration (fallback)"""
        return {
            "model": "gpt-3.5-turbo",
            "api_key": self.api_key,
            "temperature": 0.1,
            "max_tokens": 2000
        }

class SEOAnalysisCrew:
    def __init__(self):
        try:
            self.llm_config = LLMConfig().config
        except Exception as e:
            logger.warning(f"Falling back to GPT-3.5-turbo: {e}")
            self.llm_config = LLMConfig().config_gpt35
            
        self.tools = self._setup_tools()
        self.agents = self._create_agents()
        
    def _setup_tools(self) -> Dict[str, Any]:
        """Initialize all available tools"""
        tools = {}
        
        # Core SEO tools
        tools['brightdata_seo'] = BrightDataSEOTool()
        tools['multimodal_analysis'] = MultiModalAnalysisTool()
        tools['youtube_rag'] = YouTubeRAGTool()
        
        # Optional tools based on API availability
        if os.getenv('SERPER_API_KEY'):
            from crewai_tools import SerperDevTool
            tools['search'] = SerperDevTool()
            
        if os.getenv('YOUTUBE_API_KEY'):
            from crewai_tools import YoutubeVideoSearchTool
            tools['youtube_search'] = YoutubeVideoSearchTool()
            
        logger.info(f"Tools initialized: {list(tools.keys())}")
        return tools
    
    def _create_agents(self) -> Dict[str, Agent]:
        """Create specialized agents for SEO analysis"""
        agents = {}
        
        # Research Agent
        agents['researcher'] = Agent(
            role='Senior Web Research Specialist',
            goal='Gather comprehensive information about websites and their SEO performance',
            backstory="""You are an expert web researcher with extensive experience in 
            analyzing websites, understanding market positioning, and identifying 
            competitive landscapes. You excel at finding relevant SEO information and 
            presenting it in a structured manner.""",
            tools=[self.tools['brightdata_seo'], self.tools['multimodal_analysis']],
            verbose=True,
            llm_config=self.llm_config
        )
        
        # Technical SEO Agent
        agents['technical_seo'] = Agent(
            role='Technical SEO Expert',
            goal='Analyze technical SEO aspects and identify optimization opportunities',
            backstory="""You are a seasoned SEO professional with expertise in technical SEO, 
            site architecture, performance optimization, and crawlability analysis. 
            You have helped numerous websites improve their search engine rankings 
            through technical improvements.""",
            verbose=True,
            llm_config=self.llm_config
        )
        
        # Content Strategy Agent
        agents['content_strategist'] = Agent(
            role='Content Strategy Analyst',
            goal='Develop content recommendations based on SEO analysis',
            backstory="""You are a content marketing specialist who understands how to 
            create engaging, SEO-friendly content that ranks well and converts visitors. 
            You excel at identifying content gaps and opportunities based on thorough analysis.""",
            verbose=True,
            llm_config=self.llm_config
        )
        
        # Competitive Analysis Agent
        agents['competition_analyst'] = Agent(
            role='Competitive Intelligence Specialist',
            goal='Analyze competitor strategies and identify competitive advantages',
            backstory="""You are a specialist in competitive analysis and market positioning 
            with a focus on SEO. You understand how to benchmark websites against competitors 
            and identify opportunities for improvement.""",
            tools=[self.tools.get('search')] if self.tools.get('search') else [],
            verbose=True,
            llm_config=self.llm_config
        )
        
        # YouTube/Social Media Analyst
        agents['social_analyst'] = Agent(
            role='Social Media and Video Content Analyst',
            goal='Analyze video content and social media presence for SEO insights',
            backstory="""You specialize in analyzing video content and social media presence 
            for SEO opportunities. You understand how multimedia content can impact 
            search rankings and user engagement.""",
            tools=[self.tools['youtube_rag']],
            verbose=True,
            llm_config=self.llm_config
        )
        
        # Report Generation Agent
        agents['report_generator'] = Agent(
            role='Senior Report Analyst',
            goal='Compile comprehensive SEO analysis reports with actionable recommendations',
            backstory="""You are an expert at synthesizing complex information into 
            clear, actionable reports. You have a talent for presenting technical 
            SEO information in an accessible way for various stakeholders.""",
            verbose=True,
            llm_config=self.llm_config
        )
        
        logger.info(f"Agents created: {list(agents.keys())}")
        return agents
    
    def create_analysis_tasks(self, url: str, industry: str = None) -> List[Task]:
        """Create tasks for the SEO analysis crew"""
        tasks = []
        
        # Research Task
        tasks.append(Task(
            description=f"""Conduct comprehensive research on the website {url}.
            Gather information about:
            1. Website structure and technical setup
            2. Current SEO performance indicators
            3. Content quality and relevance
            4. Multimedia content analysis
            
            Use the available tools to collect detailed data about the website.
            Focus on gathering information that will help with technical and content analysis.
            
            Target URL: {url}
            Industry: {industry or 'Not specified'}""",
            agent=self.agents['researcher'],
            expected_output="Comprehensive research report with detailed findings about the website"
        ))
        
        # Technical SEO Analysis Task
        tasks.append(Task(
            description=f"""Analyze the technical SEO aspects of {url}.
            Evaluate:
            1. Site structure and architecture
            2. Page speed and performance metrics
            3. Mobile responsiveness
            4. Crawlability and indexation issues
            5. URL structure and internal linking
            6. Schema markup implementation
            
            Provide specific, actionable technical recommendations.
            
            Target URL: {url}
            Industry: {industry or 'Not specified'}""",
            agent=self.agents['technical_seo'],
            expected_output="Detailed technical SEO analysis with specific recommendations"
        ))
        
        # Content Analysis Task
        tasks.append(Task(
            description=f"""Analyze content strategy and quality for {url}.
            Evaluate:
            1. Content relevance and quality
            2. Keyword optimization and density
            3. Content freshness and update frequency
            4. Content gaps and opportunities
            5. User engagement signals
            
            Develop content optimization strategy based on your findings.
            
            Target URL: {url}
            Industry: {industry or 'Not specified'}""",
            agent=self.agents['content_strategist'],
            expected_output="Content analysis and optimization strategy"
        ))
        
        # Competitive Analysis Task (if search tool is available)
        if self.tools.get('search'):
            tasks.append(Task(
                description=f"""Analyze competitors and market positioning for {url}.
                Evaluate:
                1. Competitor strengths and weaknesses
                2. Market gaps and opportunities
                3. Competitive advantages
                4. Benchmark against industry standards
                
                Use search tools to find relevant competitor information.
                
                Target URL: {url}
                Industry: {industry or 'Not specified'}""",
                agent=self.agents['competition_analyst'],
                expected_output="Competitive analysis report with market insights"
            ))
        
        # YouTube/Social Media Analysis Task
        tasks.append(Task(
            description=f"""Analyze video content and social media presence for {url}.
            Research:
            1. Relevant YouTube content in the industry
            2. Social media presence and engagement
            3. Video content optimization opportunities
            4. Multimedia SEO strategies
            
            Use YouTube RAG tool to find and analyze relevant video content.
            
            Target URL: {url}
            Industry: {industry or 'Not specified'}""",
            agent=self.agents['social_analyst'],
            expected_output="Multimedia content analysis with video SEO recommendations"
        ))
        
        # Report Generation Task
        tasks.append(Task(
            description=f"""Compile a comprehensive SEO analysis report for {url}.
            The report should include:
            1. Executive summary
            2. Current state analysis
            3. Detailed findings from all analyses
            4. Specific, actionable recommendations
            5. Priority ranking for implementation
            6. Expected outcomes and metrics for success
            
            Synthesize information from all previous analyses into a cohesive report.
            Make the report professional, clear, and actionable for both technical 
            and non-technical audiences.
            
            Target URL: {url}
            Industry: {industry or 'Not specified'}""",
            agent=self.agents['report_generator'],
            expected_output="Professional SEO analysis report in markdown format"
        ))
        
        logger.info(f"Created {len(tasks)} analysis tasks")
        return tasks
    
    def run_analysis(self, url: str, industry: str = None) -> Dict[str, Any]:
        """Run comprehensive SEO analysis"""
        logger.info(f"Starting SEO analysis for: {url}")
        
        try:
            # Validate input
            errors = ErrorHandler.validate_analysis_input(url, industry)
            if errors:
                return ErrorHandler.handle_analysis_error(
                    Exception("; ".join(errors)), url
                )
            
            # Create tasks
            tasks = self.create_analysis_tasks(url, industry)
            
            # Create and run crew
            crew = Crew(
                agents=list(self.agents.values()),
                tasks=tasks,
                process=Process.sequential,
                verbose=True
            )
            
            # Execute analysis
            result = crew.kickoff()
            
            # Compile final report
            final_report = {
                'url': url,
                'industry': industry,
                'timestamp': datetime.now().isoformat(),
                'analysis_report': str(result),
                'status': 'completed',
                'recommendations': self._extract_recommendations(str(result))
            }
            
            logger.info(f"SEO analysis completed for: {url}")
            return final_report
            
        except Exception as e:
            logger.error(f"Error in SEO analysis: {str(e)}")
            return ErrorHandler.handle_analysis_error(e, url)
    
    def _extract_recommendations(self, report_text: str) -> List[str]:
        """Extract actionable recommendations from report text"""
        import re
        
        recommendations = []
        lines = report_text.split('\n')
        
        # Look for recommendation patterns
        for line in lines:
            line = line.strip()
            # Match numbered recommendations
            if re.match(r'^\d+[\.\)]', line) and len(line) > 10:
                recommendations.append(line)
            # Match bullet points
            elif line.startswith('•') or line.startswith('-') and len(line) > 10:
                recommendations.append(line)
            # Match recommendation lines
            elif any(keyword in line.lower() for keyword in 
                    ['recommend', 'suggest', 'should', 'implement', 'improve']):
                if len(line) > 20:
                    recommendations.append(line)
        
        return recommendations[:10]  # Return top 10 recommendations