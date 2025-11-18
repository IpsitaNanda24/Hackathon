"""
Retrieve API Key from Google Secret Manager
Simple script to fetch the API key that's already stored in Secret Manager
"""

from google.cloud import secretmanager
import os


def get_api_key_from_secret_manager(project_id, secret_id="GOOGLE_API_KEY", version_id="latest"):
    """
    Retrieve API key from Google Secret Manager
    
    Args:
        project_id (str): Google Cloud Project ID
        secret_id (str): Name of the secret in Secret Manager
        version_id (str): Version of the secret (default: latest)
    
    Returns:
        str: The API key
    """
    try:
        # Create the Secret Manager client
        client = secretmanager.SecretManagerServiceClient()
        
        # Build the resource name of the secret version
        name = f"projects/{project_id}/secrets/{secret_id}/versions/{version_id}"
        
        print(f"📡 Accessing secret: {name}")
        
        # Access the secret version
        response = client.access_secret_version(request={"name": name})
        
        # Decode the secret payload
        api_key = response.payload.data.decode('UTF-8')
        
        print(f"✅ Successfully retrieved API key from Secret Manager")
        print(f"   API Key: {api_key[:15]}...{api_key[-10:]}")
        
        return api_key
        
    except Exception as e:
        print(f"❌ Error retrieving API key from Secret Manager: {str(e)}")
        print(f"   Make sure:")
        print(f"   1. The secret exists in Secret Manager")
        print(f"   2. You have the 'Secret Manager Secret Accessor' role")
        print(f"   3. You're authenticated with gcloud")
        raise


def main():
    """
    Main function to retrieve and display the API key
    """
    print("\n" + "=" * 80)
    print("🔐 Retrieving API Key from Google Secret Manager")
    print("=" * 80 + "\n")
    
    # Get project ID from environment or use default
    project_id = "173701449015"
    secret_id = "lfs-api"
    
    print(f"Project ID: {project_id}")
    print(f"Secret ID: {secret_id}\n")
    
    try:
        # Retrieve the API key
        api_key = get_api_key_from_secret_manager(project_id, secret_id)
        
        print("\n" + "=" * 80)
        print("✅ SUCCESS!")
        print("=" * 80)
        print(f"\nAPI Key retrieved successfully!")
        print(f"Full API Key: {api_key}")
        print(f"\nYou can now use this API key to initialize Google Generative AI")
        
        return api_key
        
    except Exception as e:
        print("\n" + "=" * 80)
        print("❌ FAILED")
        print("=" * 80)
        print(f"\nCould not retrieve API key: {str(e)}")
        return None


if __name__ == "__main__":
    main()
