import os
import subprocess
from dotenv import load_dotenv

def setup_aws_profile():
    load_dotenv()
    
    profile_name = "smart-alarm"
    
    print(f"--- AWS Profile Setup: {profile_name} ---")
    
    # Check if we have credentials in .env
    env_access_key = os.getenv('AWS_ACCESS_KEY_ID')
    env_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    env_region = os.getenv('AWS_REGION', 'ap-south-1')
    
    print(f"Found credentials in .env for Region: {env_region}")
    
    use_env = input("Use credentials from .env? (y/n): ").lower().strip() == 'y'
    
    if use_env:
        access_key = env_access_key
        secret_key = env_secret_key
        region = env_region
    else:
        access_key = input("Enter AWS Access Key ID: ").strip()
        secret_key = input("Enter AWS Secret Access Key: ").strip()
        region = input("Enter AWS Region (e.g., ap-south-1): ").strip() or "ap-south-1"

    if not access_key or not secret_key:
        print("Error: Access Key and Secret Key are required.")
        return

    try:
        # Run aws configure commands
        subprocess.run(['aws', 'configure', 'set', f'aws_access_key_id', access_key, '--profile', profile_name], check=True)
        subprocess.run(['aws', 'configure', 'set', f'aws_secret_access_key', secret_key, '--profile', profile_name], check=True)
        subprocess.run(['aws', 'configure', 'set', f'region', region, '--profile', profile_name], check=True)
        
        print(f"\n✅ Successfully configured AWS profile: {profile_name}")
        print(f"Try running: aws s3 ls --profile {profile_name}")
        
    except FileNotFoundError:
        print("\n❌ Error: AWS CLI not found. Please ensure it is installed and in your PATH.")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error configuring AWS: {e}")

if __name__ == "__main__":
    setup_aws_profile()
