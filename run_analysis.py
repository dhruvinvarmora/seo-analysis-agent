#!/usr/bin/env python3
"""
SEO Analysis Agent - Main Application
CrowdWisdomTrading AI Agent Intern Assessment
"""

import os
import argparse
import json
from datetime import datetime
from dotenv import load_dotenv

from seo_agents.core import SEOAnalysisCrew
from seo_agents.utils import setup_logging, format_seo_report, save_report_to_file

# Load environment variables
load_dotenv()

def main():
    """Main function to run SEO analysis"""
    parser = argparse.ArgumentParser(description='SEO Analysis Agent')
    parser.add_argument('url', help='URL to analyze')
    parser.add_argument('--industry', '-i', help='Industry category', default=None)
    parser.add_argument('--output', '-o', help='Output file name', default=None)
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logging()
    
    # Check for required API key
    if not os.getenv('OPENAI_API_KEY'):
        logger.error("OPENAI_API_KEY environment variable is required")
        print("Error: OPENAI_API_KEY environment variable is required")
        print("Please set it in your .env file or environment variables")
        return
    
    print("SEO Analysis Agent")
    print("==================")
    print(f"Analyzing: {args.url}")
    if args.industry:
        print(f"Industry: {args.industry}")
    print()
    
    try:
        # Initialize and run analysis
        analyzer = SEOAnalysisCrew()
        result = analyzer.run_analysis(args.url, args.industry)
        
        # Display results
        if result['status'] == 'completed':
            print("Analysis completed successfully!")
            print()
            
            # Format and display report
            report = format_seo_report(result)
            print(report)
            
            # Save report to file
            filename = save_report_to_file(report, args.output)
            print(f"\nReport saved to: {filename}")
            
            # Save raw data for reference
            data_filename = f"seo_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(data_filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2)
                
        else:
            print(f"Analysis failed: {result.get('error_message', 'Unknown error')}")
            if result.get('recommendations'):
                print("\nSuggestions:")
                for rec in result['recommendations']:
                    print(f"• {rec}")
                    
    except KeyboardInterrupt:
        print("\nAnalysis interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()