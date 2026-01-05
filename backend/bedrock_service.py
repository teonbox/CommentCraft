"""
AWS Bedrock integration for AI-powered comment generation.
"""
import boto3
import json
import base64
import logging
from typing import List, Optional
from pathlib import Path
from config import config

logger = logging.getLogger(__name__)


class BedrockService:
    """Service for interacting with AWS Bedrock."""
    
    def __init__(self):
        self.client = boto3.client(
            service_name='bedrock-runtime',
            region_name=config.aws_region
        )
        self.model_id = config.aws_model_id
        self.max_tokens = config.aws_max_tokens
        self.temperature = config.aws_temperature
        logger.info(f"Initialized Bedrock service with model: {self.model_id}")
    
    def _encode_image(self, image_path: str) -> Optional[dict]:
        """Encode image to base64 for Bedrock API."""
        try:
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Determine media type from file extension
            ext = Path(image_path).suffix.lower()
            media_type_map = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp'
            }
            media_type = media_type_map.get(ext, 'image/jpeg')
            
            return {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": base64.b64encode(image_data).decode('utf-8')
                }
            }
        except Exception as e:
            logger.error(f"Failed to encode image {image_path}: {e}")
            return None
    
    def _prepare_content(self, text: str, image_paths: List[str] = None) -> List[dict]:
        """Prepare content for Bedrock API with text and optional images."""
        content = []
        
        # Add images first if provided
        if image_paths:
            for image_path in image_paths:
                encoded_image = self._encode_image(image_path)
                if encoded_image:
                    content.append(encoded_image)
        
        # Add text content
        content.append({
            "type": "text",
            "text": text
        })
        
        return content
    
    def generate(
        self,
        prompt: str,
        image_paths: List[str] = None,
        conversation_history: List[dict] = None
    ) -> str:
        """
        Generate text using AWS Bedrock Claude model.
        
        Args:
            prompt: The prompt text
            image_paths: Optional list of image file paths
            conversation_history: Optional conversation history
            
        Returns:
            Generated text response
        """
        try:
            # Prepare messages
            messages = []
            
            # Add conversation history if provided
            if conversation_history:
                messages.extend(conversation_history)
            
            # Add current message with text and images
            content = self._prepare_content(prompt, image_paths)
            messages.append({
                "role": "user",
                "content": content
            })
            
            # Prepare request body
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "messages": messages
            }
            
            logger.info(f"Sending request to Bedrock model: {self.model_id}")
            logger.debug(f"Request body: {json.dumps({k: v for k, v in request_body.items() if k != 'messages'})}")
            
            # Call Bedrock API
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            # Extract text from response
            if 'content' in response_body and len(response_body['content']) > 0:
                text = response_body['content'][0].get('text', '')
                logger.info(f"Successfully generated text (length: {len(text)})")
                return text
            else:
                logger.error("No content in Bedrock response")
                raise ValueError("No content in Bedrock response")
                
        except Exception as e:
            logger.error(f"Bedrock generation failed: {e}")
            raise
    
    def generate_title(
        self,
        description: str,
        image_paths: List[str] = None,
        platform: str = None
    ) -> str:
        """
        Generate session title based on description and images.
        
        Args:
            description: User's description text
            image_paths: Optional list of image file paths
            platform: Platform name for context
            
        Returns:
            Generated title
        """
        platform_text = f"平台：{platform}" if platform else ""
        prompt = f"""请根据以下描述和图片（如果有），生成一个简短的标题（不超过20个字）。
标题应该概括主要内容，简洁明了。
只返回标题文本，不要有其他内容。

{platform_text}
描述：{description}
"""
        
        try:
            title = self.generate(prompt, image_paths)
            # Clean up title
            title = title.strip().strip('"').strip("'")
            # Limit length
            if len(title) > 30:
                title = title[:30]
            return title
        except Exception as e:
            logger.error(f"Title generation failed: {e}")
            raise


# Global service instance
bedrock_service = BedrockService()
