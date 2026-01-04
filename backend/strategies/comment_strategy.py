from abc import ABC, abstractmethod
from typing import List, Dict, Any


class CommentStrategy(ABC):
    """Base class for platform-specific comment generation strategies"""
    
    @abstractmethod
    def get_platform_name(self) -> str:
        """Return the platform name"""
        pass
    
    @abstractmethod
    def get_comment_prompt(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> str:
        """Generate the prompt for comment generation"""
        pass
    
    @abstractmethod
    def get_title_prompt(self, user_message: str) -> str:
        """Generate the prompt for title generation"""
        pass


class DianpingStrategy(CommentStrategy):
    """Strategy for 大众点评 (Dianping) - Food review platform"""
    
    def get_platform_name(self) -> str:
        return "大众点评"
    
    def get_comment_prompt(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> str:
        if len(conversation_history) > 2:
            return f"""Based on the previous conversation and feedback, please improve the restaurant review comment.

User's feedback: {user_message}

Requirements:
- Maintain focus on food taste, atmosphere, and service quality
- Use a casual and warm tone
- Keep the length between 100-300 characters
- Include dish recommendations, average cost, and dining scenarios when applicable
- Incorporate the user's feedback to refine the comment

Please generate an improved version of the comment."""
        else:
            return f"""Please generate a restaurant review comment for 大众点评 (Dianping) platform based on the user's description and images.

User's description: {user_message}

Requirements:
- Focus on food taste, atmosphere, and service quality
- Use a casual and warm tone
- Length should be 100-300 characters
- Include dish recommendations, average cost, and dining scenarios when applicable
- Be authentic and detailed based on the provided information

Please generate the comment directly without any preamble."""
    
    def get_title_prompt(self, user_message: str) -> str:
        return f"""Based on the following restaurant visit description, generate a concise title (maximum 20 characters) that captures the essence of the dining experience.

Description: {user_message}

Generate only the title text, without any explanation or quotation marks."""


class CtripTravelStrategy(CommentStrategy):
    """Strategy for 携程旅游 (Ctrip Travel) - Travel review platform"""
    
    def get_platform_name(self) -> str:
        return "携程旅游"
    
    def get_comment_prompt(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> str:
        if len(conversation_history) > 2:
            return f"""Based on the previous conversation and feedback, please improve the travel review comment.

User's feedback: {user_message}

Requirements:
- Maintain focus on attractions, travel experience, and practical information
- Use a detailed and guide-like tone
- Keep the length between 150-400 characters
- Include transportation, duration, best time to visit, and practical tips when applicable
- Incorporate the user's feedback to refine the comment

Please generate an improved version of the comment."""
        else:
            return f"""Please generate a travel review comment for 携程旅游 (Ctrip Travel) platform based on the user's description and images.

User's description: {user_message}

Requirements:
- Highlight attractions, travel experience, and practical information
- Use a detailed and guide-like tone
- Length should be 150-400 characters
- Include transportation, duration, best time to visit, and practical tips when applicable
- Be helpful and informative based on the provided information

Please generate the comment directly without any preamble."""
    
    def get_title_prompt(self, user_message: str) -> str:
        return f"""Based on the following travel experience description, generate a concise title (maximum 20 characters) that captures the essence of the trip.

Description: {user_message}

Generate only the title text, without any explanation or quotation marks."""


class JDTaobaoStrategy(CommentStrategy):
    """Strategy for 京东淘宝 (JD/Taobao) - E-commerce review platform"""
    
    def get_platform_name(self) -> str:
        return "京东淘宝"
    
    def get_comment_prompt(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> str:
        if len(conversation_history) > 2:
            return f"""Based on the previous conversation and feedback, please improve the product review comment.

User's feedback: {user_message}

Requirements:
- Maintain focus on product quality, logistics, and value for money
- Use an objective and detailed tone
- Keep the length between 50-200 characters
- Include product appearance, usage experience, seller service, and logistics when applicable
- Incorporate the user's feedback to refine the comment

Please generate an improved version of the comment."""
        else:
            return f"""Please generate a product review comment for 京东淘宝 (JD/Taobao) platform based on the user's description and images.

User's description: {user_message}

Requirements:
- Focus on product quality, logistics, and value for money
- Use an objective and detailed tone
- Length should be 50-200 characters
- Include product appearance, usage experience, seller service, and logistics when applicable
- Be honest and helpful based on the provided information

Please generate the comment directly without any preamble."""
    
    def get_title_prompt(self, user_message: str) -> str:
        return f"""Based on the following product review description, generate a concise title (maximum 20 characters) that captures the main point.

Description: {user_message}

Generate only the title text, without any explanation or quotation marks."""


def get_strategy(platform: str) -> CommentStrategy:
    """Factory function to get the appropriate strategy based on platform"""
    strategies = {
        "大众点评": DianpingStrategy(),
        "携程旅游": CtripTravelStrategy(),
        "京东淘宝": JDTaobaoStrategy(),
    }
    
    strategy = strategies.get(platform)
    if not strategy:
        raise ValueError(f"Unknown platform: {platform}")
    
    return strategy
