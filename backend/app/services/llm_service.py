import asyncio
from typing import Dict, Any, List
from openai import AsyncOpenAI
from loguru import logger

from app.core.config import settings
from app.models.schemas import TaskCreate, ChatRequest

class LLMService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def decompose_task(self, task_request: TaskCreate) -> Dict[str, Any]:
        """Decompose a task into subtasks using LLM"""
        prompt = f"""You are a Task Decomposer. Given a goal, output a structured task breakdown.

Goal: {task_request.title}
Description: {task_request.goal}
Constraints: {task_request.constraints}

Create a hierarchical task breakdown with:
1. Main nodes (maximum 5-7 top-level tasks)
2. Each node should have: title, description, estimated duration, prerequisites, success criteria
3. Define dependencies between nodes
4. Include materials/resources needed
5. Set up checkpoints for verification

Return a JSON structure with:
- nodes: array of task nodes
- dependencies: array of dependencies between nodes
- materials: array of required materials
- checkpoints: array of verification checkpoints

Make it practical and actionable."""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at breaking down complex goals into manageable, structured tasks. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=2000,
            )

            return {
                "content": response.choices[0].message.content,
                "usage": response.usage.dict() if response.usage else {}
            }
        except Exception as error:
            logger.error(f"Task decomposition error: {error}")
            raise error

    async def node_coach(self, chat_request: ChatRequest, context_pack: Dict[str, Any]) -> Dict[str, Any]:
        """Handle conversation within a node context"""
        system_prompt = f"""You are a Node Coach working ONLY within the provided Context Pack.
        
Current node context:
- Facts: {context_pack.get('facts', [])}
- Materials: {context_pack.get('materials', [])}
- Checkpoints: {context_pack.get('checkpoints', [])}
- Decisions: {context_pack.get('decisions', [])}
- Constraints: {context_pack.get('constraints', [])}

Rules:
1. Base all responses on the provided context
2. If information is missing, ask for it or mark as OUT-OF-SCOPE
3. Update checkpoints when progress is made
4. Generate keyframes when significant progress occurs
5. Flag any external inferences for user confirmation"""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": chat_request.message
                    }
                ],
                temperature=0.7,
                max_tokens=1000,
            )

            return {
                "content": response.choices[0].message.content,
                "usage": response.usage.dict() if response.usage else {}
            }
        except Exception as error:
            logger.error(f"Node coach error: {error}")
            raise error

    async def generate_summary(self, conversation_history: List[Dict[str, Any]]) -> str:
        """Generate a summary of conversation history"""
        prompt = f"""Summarize the following conversation into key points, decisions, and next steps:

{chr(10).join([f"User: {turn.get('user_message', '')}\nAssistant: {turn.get('assistant_response', '')}" for turn in conversation_history])}

Provide:
1. TL;DR summary
2. Key decisions made
3. Important facts discovered
4. Next steps
5. Any risks or blockers identified"""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at summarizing task-oriented conversations."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=500,
            )

            return response.choices[0].message.content or ""
        except Exception as error:
            logger.error(f"Summary generation error: {error}")
            raise error

    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embeddings for text"""
        try:
            response = await self.client.embeddings.create(
                model="text-embedding-ada-002",
                input=text,
            )

            return response.data[0].embedding
        except Exception as error:
            logger.error(f"Embedding generation error: {error}")
            raise error

    async def fact_check(self, content: str, facts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check content against known facts"""
        prompt = f"""Check the following content against the provided facts for consistency:

Content: {content}

Facts:
{chr(10).join([f"- {fact.get('content', '')} (confidence: {fact.get('confidence', 1.0)})" for fact in facts])}

Identify any inconsistencies or external inferences not supported by the facts.
Respond with JSON format:
{{
    "consistent": true/false,
    "issues": ["list of issues found"],
    "external_inferences": ["claims not supported by facts"]
}}"""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a fact-checking assistant. Identify inconsistencies and unsupported claims. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=300,
            )

            # Parse response to extract consistency check
            result_text = response.choices[0].message.content or ""
            
            # Simple fallback parsing if JSON parsing fails
            try:
                import json
                result = json.loads(result_text)
            except:
                result = {
                    "consistent": "inconsistent" not in result_text.lower(),
                    "issues": [],
                    "external_inferences": []
                }
            
            return result
        except Exception as error:
            logger.error(f"Fact check error: {error}")
            return {"consistent": True, "issues": [], "external_inferences": []}
