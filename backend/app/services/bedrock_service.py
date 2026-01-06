"""AWS Bedrock service for AI generation."""
import base64
import logging
import json
from typing import List, Optional
from pathlib import Path
import boto3
from app.core.config import config

logger = logging.getLogger(__name__)

class BedrockService:
    """Service for interacting with AWS Bedrock."""
    
    def __init__(self):
        """Initialize Bedrock service."""
        self.client = boto3.client(
            service_name='bedrock-runtime',
            region_name=config.aws_region
        )
        self.model_id = config.aws_model_id
        self.max_tokens = config.aws_max_tokens
        self.temperature = config.aws_temperature
        logger.info(f"Bedrock service initialized with model: {self.model_id}")
    
    def _encode_image(self, image_path: str) -> Optional[dict]:
        """Encode image to base64 and determine media type."""
        try:
            path = Path(image_path)
            if not path.exists():
                logger.error(f"Image file not found: {image_path}")
                return None
            
            # Determine media type
            ext = path.suffix.lower()
            media_type_map = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp'
            }
            media_type = media_type_map.get(ext, 'image/jpeg')
            
            # Read and encode image
            with open(path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')
            
            return {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": image_data
                }
            }
        except Exception as e:
            logger.error(f"Error encoding image {image_path}: {e}")
            return None
    
    def generate_response(self, prompt: str, images: Optional[List[str]] = None, system_prompt: Optional[str] = None) -> Optional[str]:
        """Generate a response using Claude via Bedrock."""
        try:
            # Build message content
            content = []
            
            # Add images if provided
            if images:
                for image_path in images:
                    image_content = self._encode_image(image_path)
                    if image_content:
                        content.append(image_content)
            
            # Add text prompt
            content.append({
                "type": "text",
                "text": prompt
            })
            
            # Build messages
            messages = [
                {
                    "role": "user",
                    "content": content
                }
            ]
            
            # Build request body
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "messages": messages
            }
            
            # Add system prompt if provided
            if system_prompt:
                body["system"] = system_prompt
            
            logger.info(f"Calling Bedrock API with {len(images) if images else 0} images")
            
            # Call Bedrock API
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            # Extract text from response
            if 'content' in response_body and len(response_body['content']) > 0:
                text = response_body['content'][0].get('text', '')
                logger.info("Bedrock API call successful")
                return text
            else:
                logger.error("No content in Bedrock response")
                return None
                
        except Exception as e:
            logger.error(f"Error calling Bedrock API: {e}")
            return None
    
    def generate_title(self, template: str, text: str, images: Optional[List[str]] = None) -> Optional[str]:
        """Generate a session title."""
        try:
            # Replace placeholders
            if images:
                images_text = f"用户上传了 {len(images)} 张图片"
            else:
                images_text = "无图片"
            
            prompt = template.replace('{text}', text).replace('{images}', images_text)
            
            result = self.generate_response(prompt, images)
            if result:
                # Clean up the title (remove quotes, extra whitespace, etc.)
                result = result.strip().strip('"\'')
                # Limit title length
                if len(result) > 50:
                    result = result[:50] + "..."
            return result
        except Exception as e:
            logger.error(f"Error generating title: {e}")
            return None
    
    def generate_comment(self, template: str, text: str, images: Optional[List[str]] = None) -> Optional[str]:
        """Generate a comment."""
        try:
            # Replace placeholders
            if images:
                images_text = f"用户上传了 {len(images)} 张图片，请参考图片内容进行评论"
            else:
                images_text = "无图片"
            
            prompt = template.replace('{text}', text).replace('{images}', images_text)
            
            result = self.generate_response(prompt, images)
            return result
        except Exception as e:
            logger.error(f"Error generating comment: {e}")
            return None

# Global Bedrock service instance
bedrock_service = BedrockService()
