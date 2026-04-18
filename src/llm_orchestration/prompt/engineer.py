"""
Prompt engineering pipeline for optimizing prompts
"""
from typing import Dict, List, Optional, Any
from enum import Enum
import structlog
from pydantic import BaseModel
from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage


class PromptStrategy(str, Enum):
    """Prompt engineering strategies"""
    BASIC = "basic"
    CHAIN_OF_THOUGHT = "chain_of_thought"
    ZERO_SHOT = "zero_shot"
    FEW_SHOT = "few_shot"
    SELF_REFLECTIVE = "self_reflective"


class PromptOptimization(BaseModel):
    """Prompt optimization result"""
    original_prompt: str
    optimized_prompt: str
    strategy: PromptStrategy
    tokens_reduced: int = 0
    quality_score: float = 0.0


class PromptEngineer:
    """Manages prompt engineering and optimization"""
    
    def __init__(self):
        """Initialize prompt engineer"""
        self.logger = structlog.get_logger(__name__)
        self.templates: Dict[str, PromptTemplate] = {}
        self._initialize_templates()
    
    def _initialize_templates(self):
        """Initialize default prompt templates"""
        # Basic template
        self.templates["basic"] = PromptTemplate(
            input_variables=["query"],
            template="Answer the following question:\n{query}"
        )
        
        # Chain of thought template
        self.templates["chain_of_thought"] = PromptTemplate(
            input_variables=["query"],
            template="""Let's think through this step by step.

Question: {query}

Let me break this down:
1. First, I'll identify the key components
2. Then, I'll analyze each component
3. Finally, I'll synthesize the answer

Answer:"""
        )
        
        # Few-shot template
        self.templates["few_shot"] = PromptTemplate(
            input_variables=["examples", "query"],
            template="""Here are some examples:
{examples}

Now, please answer this question following the same pattern:
{query}"""
        )
    
    def create_prompt_template(self, name: str, template: str, 
                               variables: List[str]) -> PromptTemplate:
        """
        Create custom prompt template
        
        Args:
            name: Template name
            template: Template string
            variables: Input variables
            
        Returns:
            PromptTemplate instance
        """
        prompt = PromptTemplate(
            input_variables=variables,
            template=template
        )
        self.templates[name] = prompt
        self.logger.info("template_created", name=name, variables=variables)
        return prompt
    
    def format_prompt(self, template_name: str, **kwargs) -> str:
        """
        Format prompt using template
        
        Args:
            template_name: Name of template
            **kwargs: Template variables
            
        Returns:
            Formatted prompt string
        """
        if template_name not in self.templates:
            raise ValueError(f"Template not found: {template_name}")
        
        template = self.templates[template_name]
        return template.format(**kwargs)
    
    def apply_chain_of_thought(self, query: str) -> str:
        """
        Apply chain of thought prompting
        
        Args:
            query: Original query
            
        Returns:
            Enhanced prompt with chain of thought
        """
        return self.format_prompt("chain_of_thought", query=query)
    
    def apply_few_shot(self, query: str, examples: List[Dict[str, str]]) -> str:
        """
        Apply few-shot prompting
        
        Args:
            query: Original query
            examples: List of examples
            
        Returns:
            Enhanced prompt with examples
        """
        examples_text = "\n".join([
            f"Q: {ex.get('question', '')}\nA: {ex.get('answer', '')}"
            for ex in examples
        ])
        return self.format_prompt("few_shot", examples=examples_text, query=query)
    
    def optimize_prompt(self, prompt: str, strategy: PromptStrategy = PromptStrategy.BASIC,
                       context: Optional[Dict[str, Any]] = None) -> PromptOptimization:
        """
        Optimize prompt based on strategy
        
        Args:
            prompt: Original prompt
            strategy: Optimization strategy
            context: Optional context for optimization
            
        Returns:
            PromptOptimization result
        """
        optimized = prompt
        
        if strategy == PromptStrategy.CHAIN_OF_THOUGHT:
            optimized = self.apply_chain_of_thought(prompt)
        elif strategy == PromptStrategy.FEW_SHOT and context and "examples" in context:
            optimized = self.apply_few_shot(prompt, context["examples"])
        elif strategy == PromptStrategy.SELF_REFLECTIVE:
            optimized = self._add_reflection(prompt)
        
        # Calculate metrics
        tokens_reduced = max(0, len(prompt.split()) - len(optimized.split()))
        quality_score = self._calculate_quality_score(optimized)
        
        result = PromptOptimization(
            original_prompt=prompt,
            optimized_prompt=optimized,
            strategy=strategy,
            tokens_reduced=tokens_reduced,
            quality_score=quality_score,
        )
        
        self.logger.info(
            "prompt_optimized",
            strategy=strategy,
            tokens_reduced=tokens_reduced,
            quality_score=quality_score
        )
        
        return result
    
    def _add_reflection(self, prompt: str) -> str:
        """Add self-reflection to prompt"""
        return f"""{prompt}

After considering this question, let me reflect:
- What is the core issue?
- What are my assumptions?
- Am I missing anything?
- Let me revise my answer:"""
    
    def _calculate_quality_score(self, prompt: str) -> float:
        """Calculate quality score of prompt"""
        score = 0.0
        
        # Check for clarity indicators
        if "?" in prompt:
            score += 0.2
        if "step by step" in prompt.lower():
            score += 0.2
        if "explain" in prompt.lower():
            score += 0.2
        if "example" in prompt.lower():
            score += 0.2
        if len(prompt.split()) >= 10:
            score += 0.2
        
        return min(score, 1.0)
    
    def get_template(self, name: str) -> Optional[PromptTemplate]:
        """Get template by name"""
        return self.templates.get(name)
    
    def list_templates(self) -> List[str]:
        """List all available templates"""
        return list(self.templates.keys())
    
    def create_system_prompt(self, role: str, instructions: str) -> str:
        """
        Create system prompt for consistent behavior
        
        Args:
            role: Role description
            instructions: Specific instructions
            
        Returns:
            System prompt
        """
        return f"""You are {role}.

Instructions:
{instructions}

Please follow these instructions carefully and provide accurate, helpful responses."""
