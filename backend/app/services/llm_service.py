"""LLM service using Groq API via LangChain."""

from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, SystemMessage

from app.config import settings
from app.core.exceptions import LLMException
from app.core.logging import logger


class LLMService:
    """Service for LLM operations using Groq."""
    
    def __init__(self):
        """Initialize Groq LLM client."""
        try:
            self.llm = ChatGroq(
                groq_api_key=settings.GROQ_API_KEY,
                model_name=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS
            )
            logger.info(f"Initialized Groq LLM: {settings.LLM_MODEL}")
        except Exception as e:
            logger.error(f"Failed to initialize Groq LLM: {str(e)}")
            raise LLMException(
                operation="initialization",
                error=str(e)
            )
    
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate text using the LLM.
        
        Args:
            system_prompt: System instructions
            user_prompt: User query
            
        Returns:
            Generated text
            
        Raises:
            LLMException: If generation fails
        """
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            return response.content
            
        except Exception as e:
            logger.error(f"LLM generation failed: {str(e)}")
            raise LLMException(
                operation="generate",
                error=str(e)
            )


# Global LLM service instance
llm_service = LLMService()
