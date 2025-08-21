import unittest
from unittest.mock import patch, MagicMock
from seo_agents.core import SEOAnalysisCrew
from seo_agents.utils import validate_url, ErrorHandler

class TestSEOAnalysis(unittest.TestCase):
    
    def setUp(self):
        self.analyzer = SEOAnalysisCrew()
    
    def test_url_validation(self):
        self.assertTrue(validate_url("https://example.com"))
        self.assertTrue(validate_url("http://example.com/path"))
        self.assertFalse(validate_url("not-a-url"))
        self.assertFalse(validate_url("example.com"))
    
    def test_error_handler(self):
        error = Exception("Test error")
        result = ErrorHandler.handle_analysis_error(error, "https://example.com")
        
        self.assertEqual(result['status'], 'error')
        self.assertEqual(result['url'], 'https://example.com')
        self.assertIn('error_message', result)
        self.assertIn('recommendations', result)
    
    def test_input_validation(self):
        errors = ErrorHandler.validate_analysis_input("", "Test Industry")
        self.assertIn("URL is required", errors)
        
        errors = ErrorHandler.validate_analysis_input("not-a-url", "Test Industry")
        self.assertIn("Invalid URL format", errors)
        
        errors = ErrorHandler.validate_analysis_input(
            "https://example.com", 
            "A" * 150  # Too long industry name
        )
        self.assertIn("Industry description is too long", errors)
    
    @patch('seo_agents.core.Crew.kickoff')
    def test_analysis_flow(self, mock_kickoff):
        mock_kickoff.return_value = "Mock analysis result"
        
        result = self.analyzer.run_analysis("https://example.com", "Technology")
        
        self.assertEqual(result['status'], 'completed')
        self.assertEqual(result['url'], 'https://example.com')
        self.assertEqual(result['industry'], 'Technology')
        self.assertIn('analysis_report', result)

if __name__ == '__main__':
    unittest.main()