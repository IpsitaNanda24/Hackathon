"""
LLM Integration Module
Handles communication with Google's Generative AI using API key from Secret Manager
"""

import os
from google.cloud import secretmanager
from google.generativeai import configure, GenerativeModel
import google.generativeai as genai


class LLMClient:
    """
    LLM Client for interacting with Google's Generative AI
    Retrieves API key from Google Secret Manager
    """
    
    def __init__(self, project_id=None, secret_id="lfs-api", secret_version="latest"):
        """
        Initialize LLM Client
        
        Args:
            project_id (str): Google Cloud Project ID
            secret_id (str): Secret Manager secret ID
            secret_version (str): Version of the secret (default: latest)
        """
        self.project_id = project_id or os.getenv('GOOGLE_CLOUD_PROJECT_ID', '173701449015')
        self.secret_id = secret_id
        self.secret_version = secret_version
        self.api_key = None
        self.model = None
        
    def get_api_key_from_secret_manager(self):
        """
        Retrieve API key from Google Secret Manager
        
        Returns:
            str: The API key from Secret Manager
        """
        try:
            # Create the Secret Manager client
            client = secretmanager.SecretManagerServiceClient()
            
            # Build the resource name of the secret version
            name = f"projects/{self.project_id}/secrets/{self.secret_id}/versions/{self.secret_version}"
            
            print(f"📡 Accessing secret: {name}")
            
            # Access the secret version
            response = client.access_secret_version(request={"name": name})
            
            # Decode the secret payload
            api_key = response.payload.data.decode('UTF-8')
            
            print(f"✓ Successfully retrieved API key from Secret Manager")
            return api_key
            
        except Exception as e:
            print(f"❌ Error retrieving API key from Secret Manager: {str(e)}")
            raise Exception(f"Failed to retrieve API key: {str(e)}")
    
    def initialize(self, model_name="gemini-1.5-flash"):
        """
        Initialize the LLM with API key and model
        
        Args:
            model_name (str): Name of the model to use
        """
        try:
            # Get API key from Secret Manager
            self.api_key = self.get_api_key_from_secret_manager()
            
            # Configure the generative AI with the API key
            genai.configure(api_key=self.api_key)
            
            # Initialize the model
            self.model = genai.GenerativeModel(model_name)
            
            print(f"✓ LLM initialized with model: {model_name}")
            return True
            
        except Exception as e:
            print(f"❌ Error initializing LLM: {str(e)}")
            return False
    
    def generate_content(self, prompt, **kwargs):
        """
        Generate content using the LLM
        
        Args:
            prompt (str): The prompt to send to the model
            **kwargs: Additional parameters for generation
            
        Returns:
            str: Generated content from the model
        """
        if not self.model:
            raise Exception("LLM not initialized. Call initialize() first.")
        
        try:
            response = self.model.generate_content(prompt, **kwargs)
            return response.text
            
        except Exception as e:
            print(f"❌ Error generating content: {str(e)}")
            raise
    
    def chat(self, messages):
        """
        Start a chat session with the LLM
        
        Args:
            messages (list): List of message strings
            
        Returns:
            str: Response from the model
        """
        if not self.model:
            raise Exception("LLM not initialized. Call initialize() first.")
        
        try:
            chat = self.model.start_chat(history=[])
            response = chat.send_message(messages[-1] if isinstance(messages, list) else messages)
            return response.text
            
        except Exception as e:
            print(f"❌ Error in chat: {str(e)}")
            raise


def main():
    """
    Example usage of the LLM Client
    """
    print("🚀 Testing LLM Client with Secret Manager\n")
    
    # Initialize the client
    llm_client = LLMClient(
        project_id="173701449015",
        secret_id="lfs-api"
    )
    
    # Initialize the model
    if llm_client.initialize():
        print("\n📝 Testing content generation...\n")
        
        # Test prompt
        prompt = "Explain what is Agent-to-Agent (A2A) communication in AI systems in 2-3 sentences."
        
        try:
            response = llm_client.generate_content(prompt)
            print(f"Prompt: {prompt}\n")
            print(f"Response:\n{response}\n")
            print("✅ Test successful!")
            
        except Exception as e:
            print(f"❌ Test failed: {str(e)}")
    else:
        print("❌ Failed to initialize LLM client")


if __name__ == "__main__":
    main()
