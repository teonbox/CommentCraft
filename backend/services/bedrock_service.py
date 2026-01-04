import base64
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class BedrockService:
    """Service for interacting with AWS Bedrock Claude models"""
    
    def __init__(self, region_name: str = "us-east-1"):
        self.region_name = region_name
        self.model_id = "anthropic.claude-3-5-sonnet-20241022-v2:0"
        try:
            self.client = boto3.client('bedrock-runtime', region_name=region_name)
            logger.info(f"BedrockService initialized with region {region_name} and model {self.model_id}")
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock client: {str(e)}")
            raise
    
    def _prepare_image_content(self, image_path: Path) -> Dict[str, Any]:
        """Prepare image content for Claude API"""
        try:
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # Determine media type from file extension
            extension = image_path.suffix.lower()
            media_type_map = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp'
            }
            media_type = media_type_map.get(extension, 'image/jpeg')
            
            return {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": image_base64
                }
            }
        except Exception as e:
            logger.error(f"Error preparing image {image_path}: {str(e)}")
            raise
    
    def generate_comment(
        self,
        prompt: str,
        image_paths: Optional[List[Path]] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7
    ) -> str:
        """Generate a comment using Claude"""
        try:
            content = []
            
            # Add images first if provided
            if image_paths:
                for image_path in image_paths:
                    content.append(self._prepare_image_content(image_path))
                logger.info(f"Added {len(image_paths)} images to the request")
            
            # Add text prompt
            content.append({
                "type": "text",
                "text": prompt
            })
            
            # Prepare the request body
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [
                    {
                        "role": "user",
                        "content": content
                    }
                ]
            }
            
            logger.info(f"Sending request to Bedrock with model {self.model_id}")
            
            # Make the API call
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            # Parse the response
            response_body = json.loads(response['body'].read())
            generated_text = response_body['content'][0]['text']
            
            logger.info(f"Successfully generated comment (length: {len(generated_text)})")
            return generated_text
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"AWS Bedrock ClientError: {error_code} - {error_message}")
            raise Exception(f"AWS Bedrock error: {error_message}")
        except Exception as e:
            logger.error(f"Error generating comment: {str(e)}")
            raise
    
    def generate_title(
        self,
        prompt: str,
        image_paths: Optional[List[Path]] = None,
        max_tokens: int = 100,
        temperature: float = 0.5
    ) -> str:
        """Generate a title using Claude"""
        try:
            content = []
            
            # Add images first if provided
            if image_paths:
                for image_path in image_paths:
                    content.append(self._prepare_image_content(image_path))
                logger.info(f"Added {len(image_paths)} images for title generation")
            
            # Add text prompt
            content.append({
                "type": "text",
                "text": prompt
            })
            
            # Prepare the request body
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [
                    {
                        "role": "user",
                        "content": content
                    }
                ]
            }
            
            logger.info(f"Sending title generation request to Bedrock")
            
            # Make the API call
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            # Parse the response
            response_body = json.loads(response['body'].read())
            generated_title = response_body['content'][0]['text'].strip()
            
            # Clean up the title (remove quotes if present)
            generated_title = generated_title.strip('"').strip("'").strip()
            
            # Limit title length
            if len(generated_title) > 30:
                generated_title = generated_title[:30]
            
            logger.info(f"Successfully generated title: {generated_title}")
            return generated_title
            
        except Exception as e:
            logger.error(f"Error generating title: {str(e)}")
            # Return a default title format on error
            from datetime import datetime
            return f"新评论 - {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}"
