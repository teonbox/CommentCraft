import boto3
import json
import base64
from typing import List, Dict, Optional
from app.config import config
from app.logger import logger


class AIService:
    def __init__(self):
        self.bedrock_client = boto3.client(
            service_name="bedrock-runtime",
            region_name=config.aws.region
        )
        self.model_id = config.aws.bedrock_model_id
        self.max_tokens = config.aws.max_tokens
        self.temperature = config.aws.temperature
    
    def _encode_image(self, image_path: str) -> Optional[Dict]:
        """Encode image to base64 for API"""
        try:
            with open(image_path, "rb") as f:
                image_data = f.read()
            
            # Detect image format
            if image_path.lower().endswith(('.jpg', '.jpeg')):
                media_type = "image/jpeg"
            elif image_path.lower().endswith('.png'):
                media_type = "image/png"
            elif image_path.lower().endswith('.gif'):
                media_type = "image/gif"
            elif image_path.lower().endswith('.webp'):
                media_type = "image/webp"
            else:
                media_type = "image/jpeg"  # default
            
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
    
    def _prepare_content(self, text: str, image_paths: List[str] = None) -> List[Dict]:
        """Prepare content with text and images"""
        content = []
        
        # Add images first
        if image_paths:
            for image_path in image_paths:
                encoded = self._encode_image(image_path)
                if encoded:
                    content.append(encoded)
        
        # Add text
        content.append({
            "type": "text",
            "text": text
        })
        
        return content
    
    def generate_response(
        self,
        prompt: str,
        image_paths: List[str] = None,
        conversation_history: List[Dict] = None
    ) -> Optional[str]:
        """Generate AI response using Claude"""
        try:
            messages = []
            
            # Add conversation history
            if conversation_history:
                for msg in conversation_history:
                    messages.append({
                        "role": msg["role"],
                        "content": [{"type": "text", "text": msg["content"]}]
                    })
            
            # Add current request
            content = self._prepare_content(prompt, image_paths)
            messages.append({
                "role": "user",
                "content": content
            })
            
            # Prepare request body
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "messages": messages
            }
            
            logger.info(f"Calling Bedrock API with model: {self.model_id}")
            
            # Call Bedrock API
            response = self.bedrock_client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            if response_body.get('content'):
                text_content = [item['text'] for item in response_body['content'] if item['type'] == 'text']
                result = ' '.join(text_content)
                logger.info("Successfully generated AI response")
                return result
            else:
                logger.error("No content in AI response")
                return None
                
        except Exception as e:
            logger.error(f"Failed to generate AI response: {e}")
            return None
    
    def generate_title(
        self,
        description: str,
        image_paths: List[str],
        platform: str
    ) -> Optional[str]:
        """Generate session title"""
        from app.models.database import db
        
        # Get title prompt template
        template = db.get_prompt_template(platform, "title")
        if not template:
            logger.error(f"No title template found for platform: {platform}")
            return None
        
        # Replace placeholders
        image_info = "无图片" if not image_paths else f"{len(image_paths)}张图片"
        prompt = template["content"].replace("{images}", image_info).replace("{description}", description)
        
        return self.generate_response(prompt, image_paths)
    
    def generate_comment(
        self,
        description: str,
        image_paths: List[str],
        platform: str,
        comment_type: str,
        conversation_history: List[Dict] = None
    ) -> Optional[str]:
        """Generate comment"""
        from app.models.database import db
        
        # Get comment prompt template
        template = db.get_prompt_template(platform, "comment")
        if not template:
            logger.error(f"No comment template found for platform: {platform}")
            return None
        
        # Replace placeholders
        image_info = "无图片" if not image_paths else f"{len(image_paths)}张图片"
        prompt = template["content"].replace("{images}", image_info).replace("{description}", description).replace("{comment_type}", "正面评价" if comment_type == "positive" else "负面评价")
        
        # For follow-up messages, use conversation history
        if conversation_history:
            # Last message should be user's feedback
            return self.generate_response(description, image_paths, conversation_history)
        else:
            return self.generate_response(prompt, image_paths)


ai_service = AIService()
