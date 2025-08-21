import os
from litellm import completion

def get_llm_config():
    """Get properly formatted LLM configuration for CrewAI"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is required")
    
    # Test the connection first
    try:
        # Test a simple completion to verify the API key works
        test_response = completion(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello"}],
            api_key=api_key,
            max_tokens=5
        )
        print("✅ OpenAI API connection successful")
    except Exception as e:
        print(f"❌ OpenAI API connection failed: {e}")
        raise
    
    # Return configuration in the format CrewAI expects
    return {
        "config": {
            "model": "gpt-4",
            "api_key": api_key,
            "temperature": 0.1,
            "max_tokens": 4000
        }
    }

# Alternative approach using a class
class LLMConfig:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
    
    @property
    def config(self):
        return {
            "model": "gpt-4",
            "api_key": self.api_key,
            "temperature": 0.1,
            "max_tokens": 4000
        }