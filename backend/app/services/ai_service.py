"""
AI service for AWS Bedrock integration.
"""
import logging
import json
import base64
from typing import List, Optional, Dict, Any
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

from app.core.config import config

logger = logging.getLogger(__name__)


class AIService:
    """Service for AI generation using AWS Bedrock."""
    
    def __init__(self):
        """Initialize AI service."""
        self.bedrock_runtime = None
        self._init_bedrock_client()
    
    def _init_bedrock_client(self):
        """Initialize Bedrock runtime client."""
        try:
            self.bedrock_runtime = boto3.client(
                service_name='bedrock-runtime',
                region_name=config.aws_region
            )
            logger.info(f"Initialized Bedrock client for region: {config.aws_region}")
        except Exception as e:
            logger.error(f"Error initializing Bedrock client: {e}")
            raise
    
    def _encode_image(self, image_path: str) -> Optional[str]:
        """
        Encode image to base64.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Base64 encoded image or None if error
        """
        try:
            with open(image_path, 'rb') as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            logger.error(f"Error encoding image {image_path}: {e}")
            return None
    
    def _get_image_format(self, image_path: str) -> str:
        """
        Get image format from file extension.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Image format (jpeg, png, gif, webp)
        """
        ext = Path(image_path).suffix.lower().lstrip('.')
        if ext == 'jpg':
            return 'jpeg'
        return ext
    
    def _prepare_messages(
        self,
        prompt: str,
        image_paths: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Prepare messages for Claude API.
        
        Args:
            prompt: Text prompt
            image_paths: List of image file paths
            
        Returns:
            List of message content blocks
        """
        content = []
        
        # Add images if provided
        if image_paths:
            for image_path in image_paths:
                encoded_image = self._encode_image(image_path)
                if encoded_image:
                    image_format = self._get_image_format(image_path)
                    content.append({
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": f"image/{image_format}",
                            "data": encoded_image
                        }
                    })
        
        # Add text prompt
        content.append({
            "type": "text",
            "text": prompt
        })
        
        return [{"role": "user", "content": content}]
    
    def _call_bedrock(
        self,
        messages: List[Dict[str, Any]],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> str:
        """
        Call Bedrock API.
        
        Args:
            messages: List of messages
            max_tokens: Maximum tokens to generate
            temperature: Temperature for generation
            
        Returns:
            Generated text
        """
        try:
            # Prepare request body
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens or config.bedrock_max_tokens,
                "temperature": temperature or config.bedrock_temperature,
                "messages": messages
            }
            
            # Call Bedrock API
            response = self.bedrock_runtime.invoke_model(
                modelId=config.bedrock_model_id,
                body=json.dumps(body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            # Extract text from response
            if 'content' in response_body and len(response_body['content']) > 0:
                return response_body['content'][0]['text']
            
            logger.warning("No content in Bedrock response")
            return ""
            
        except ClientError as e:
            logger.error(f"Bedrock API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error calling Bedrock: {e}")
            raise
    
    def generate_title(
        self,
        prompt_template: str,
        description: str,
        image_paths: Optional[List[str]] = None
    ) -> str:
        """
        Generate title using AI.
        
        Args:
            prompt_template: Prompt template with placeholders
            description: User description
            image_paths: List of image file paths
            
        Returns:
            Generated title
        """
        try:
            # Replace placeholders
            prompt = prompt_template.replace("{description}", description)
            
            if image_paths:
                prompt = prompt.replace("{images}", f"共{len(image_paths)}张图片")
            else:
                prompt = prompt.replace("{images}", "无图片")
            
            logger.info(f"Generating title with {len(image_paths or [])} images")
            
            # Prepare messages
            messages = self._prepare_messages(prompt, image_paths)
            
            # Call Bedrock with shorter max_tokens for title
            title = self._call_bedrock(messages, max_tokens=100)
            
            logger.info(f"Generated title: {title}")
            return title.strip()
            
        except Exception as e:
            logger.error(f"Error generating title: {e}")
            raise
    
    def generate_comment(
        self,
        prompt_template: str,
        description: str,
        image_paths: Optional[List[str]] = None,
        conversation_history: Optional[List[Dict[str, Any]]] = None
    ) -> str:
        """
        Generate comment using AI.
        
        Args:
            prompt_template: Prompt template with placeholders
            description: User description
            image_paths: List of image file paths
            conversation_history: Previous conversation messages
            
        Returns:
            Generated comment
        """
        try:
            # Replace placeholders
            prompt = prompt_template.replace("{description}", description)
            
            if image_paths:
                prompt = prompt.replace("{images}", f"共{len(image_paths)}张图片")
            else:
                prompt = prompt.replace("{images}", "无图片")
            
            logger.info(f"Generating comment with {len(image_paths or [])} images")
            
            # If we have conversation history, use it for multi-turn
            if conversation_history:
                # Build conversation with history
                messages = conversation_history.copy()
                messages.append({
                    "role": "user",
                    "content": [{"type": "text", "text": description}]
                })
            else:
                # First turn, include images
                messages = self._prepare_messages(prompt, image_paths)
            
            # Call Bedrock
            comment = self._call_bedrock(messages)
            
            logger.info(f"Generated comment (length: {len(comment)})")
            return comment.strip()
            
        except Exception as e:
            logger.error(f"Error generating comment: {e}")
            raise
    
    def optimize_comment(
        self,
        feedback: str,
        conversation_history: List[Dict[str, Any]]
    ) -> str:
        """
        Optimize comment based on user feedback.
        
        Args:
            feedback: User feedback
            conversation_history: Previous conversation messages
            
        Returns:
            Optimized comment
        """
        try:
            logger.info("Optimizing comment based on feedback")
            
            # Add feedback to conversation
            messages = conversation_history.copy()
            messages.append({
                "role": "user",
                "content": [{"type": "text", "text": feedback}]
            })
            
            # Call Bedrock
            optimized_comment = self._call_bedrock(messages)
            
            logger.info(f"Generated optimized comment (length: {len(optimized_comment)})")
            return optimized_comment.strip()
            
        except Exception as e:
            logger.error(f"Error optimizing comment: {e}")
            raise


# Global AI service instance
ai_service = AIService()
