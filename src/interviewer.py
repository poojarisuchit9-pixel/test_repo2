"""
Intelligent interviewer with question generation and follow-up capabilities
"""
import json
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
from src.utils import Logger


class InterviewEngine:
    """Manages interview flow with intelligent questioning"""

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4-turbo-preview",
        interview_type: str = "technical",
        position: str = "Software Engineer",
        candidate_name: str = "Candidate"
    ):
        """
        Initialize interview engine

        Args:
            api_key: OpenAI API key
            model: OpenAI model to use
            interview_type: Type of interview (technical, behavioral, general)
            position: Position being interviewed for
            candidate_name: Name of the candidate
        """
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
        self.interview_type = interview_type
        self.position = position
        self.candidate_name = candidate_name

        # Interview state
        self.questions_asked = []
        self.candidate_responses = []
        self.conversation_history = []
        self.current_topic = None

        # Question bank based on interview type
        self.initial_questions = self._get_initial_questions()

    def _get_initial_questions(self) -> List[str]:
        """Get initial questions based on interview type"""
        questions = {
            "technical": [
                f"Can you tell me about your experience with software development?",
                f"What programming languages are you most comfortable with?",
                f"Can you describe a challenging technical problem you've solved recently?",
                f"How do you approach debugging complex issues?",
                f"What's your experience with system design and architecture?",
            ],
            "behavioral": [
                f"Tell me about a time when you had to work under pressure.",
                f"Describe a situation where you had to resolve a conflict with a team member.",
                f"How do you handle feedback and criticism?",
                f"Can you give an example of a project where you took leadership?",
                f"Tell me about a time you failed and what you learned from it.",
            ],
            "general": [
                f"Can you tell me about yourself and your background?",
                f"Why are you interested in this {self.position} position?",
                f"What are your key strengths and weaknesses?",
                f"Where do you see yourself in 5 years?",
                f"What motivates you in your work?",
            ]
        }

        return questions.get(self.interview_type, questions["general"])

    async def get_next_question(self) -> Optional[str]:
        """
        Get the next question to ask

        Returns:
            Next question string or None if interview should end
        """
        # If no questions asked yet, ask the first one
        if not self.questions_asked:
            question = self.initial_questions[0]
            self.questions_asked.append(question)
            return question

        # If we have responses, analyze and generate follow-up
        if self.candidate_responses:
            return await self._generate_intelligent_followup()

        # Otherwise, ask next question from initial list
        if len(self.questions_asked) < len(self.initial_questions):
            question = self.initial_questions[len(self.questions_asked)]
            self.questions_asked.append(question)
            return question

        return None  # Interview complete

    async def _generate_intelligent_followup(self) -> Optional[str]:
        """
        Generate an intelligent follow-up question based on conversation history

        Returns:
            Follow-up question or next topic question
        """
        try:
            # Build context from conversation history
            context = self._build_conversation_context()

            # Create prompt for GPT
            system_prompt = f"""You are an expert interviewer conducting a {self.interview_type} interview
for the position of {self.position}. Your goal is to:

1. Ask insightful follow-up questions based on the candidate's responses
2. Probe deeper into interesting or unclear points
3. Assess the candidate's skills, experience, and fit for the role
4. Keep the conversation natural and engaging
5. Move to new topics when the current one is exhausted

Analysis guidelines:
- If the candidate's last response was superficial, ask for specific examples
- If they mentioned an interesting project or experience, probe deeper
- If their answer was vague, ask for clarification
- If the topic seems exhausted, transition to a new relevant topic
- Keep questions concise and focused

Current conversation context:
{context}

Based on this conversation, generate the next most appropriate question.
If you think it's time to move to a new topic, indicate that and suggest a new question.

Respond in JSON format:
{{
    "action": "followup" or "new_topic",
    "question": "your question here",
    "reasoning": "brief explanation of why this question"
}}"""

            # Call OpenAI
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": "Generate the next question."}
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
                max_tokens=300
            )

            # Parse response
            result = json.loads(response.choices[0].message.content)
            question = result.get("question")
            reasoning = result.get("reasoning", "")

            Logger.info(f"AI Reasoning: {reasoning}")

            if question:
                self.questions_asked.append(question)
                if result.get("action") == "new_topic":
                    self.current_topic = question  # Track topic changes

            return question

        except Exception as e:
            Logger.error(f"Error generating follow-up: {e}")

            # Fallback to next predefined question
            if len(self.questions_asked) < len(self.initial_questions):
                question = self.initial_questions[len(self.questions_asked)]
                self.questions_asked.append(question)
                return question

            return None

    def _build_conversation_context(self) -> str:
        """Build context string from conversation history"""
        context_parts = []

        # Include recent exchanges (last 5)
        recent_count = min(5, len(self.candidate_responses))

        for i in range(-recent_count, 0):
            if abs(i) <= len(self.questions_asked):
                q_idx = i if i < 0 else i - 1
                r_idx = i

                question = self.questions_asked[q_idx]
                response = self.candidate_responses[r_idx]

                context_parts.append(f"Q: {question}")
                context_parts.append(f"A: {response}")
                context_parts.append("")

        return "\n".join(context_parts)

    def record_response(self, response: str):
        """
        Record candidate's response

        Args:
            response: Candidate's response text
        """
        self.candidate_responses.append(response)
        self.conversation_history.append({
            "type": "response",
            "text": response,
            "question_index": len(self.questions_asked) - 1
        })

        Logger.candidate(f"Response recorded: {response[:100]}...")

    async def analyze_response(self, response: str) -> Dict[str, Any]:
        """
        Analyze candidate's response for quality and completeness

        Args:
            response: Candidate's response text

        Returns:
            Analysis including completeness, relevance, follow-up suggestions
        """
        try:
            last_question = self.questions_asked[-1] if self.questions_asked else ""

            prompt = f"""Analyze this interview response:

Question: {last_question}
Response: {response}

Provide analysis in JSON format:
{{
    "completeness": 1-10 score,
    "relevance": 1-10 score,
    "needs_followup": true/false,
    "key_points": ["point1", "point2"],
    "suggested_followup": "suggested question if needed"
}}"""

            response_obj = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert interview analyst."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
                max_tokens=400
            )

            analysis = json.loads(response_obj.choices[0].message.content)
            return analysis

        except Exception as e:
            Logger.error(f"Error analyzing response: {e}")
            return {
                "completeness": 5,
                "relevance": 5,
                "needs_followup": False,
                "key_points": [],
                "suggested_followup": None
            }

    async def generate_interview_summary(self) -> str:
        """
        Generate a summary of the interview

        Returns:
            Summary text
        """
        try:
            # Build full conversation
            conversation = []
            for i, question in enumerate(self.questions_asked):
                conversation.append(f"Q{i+1}: {question}")
                if i < len(self.candidate_responses):
                    conversation.append(f"A{i+1}: {self.candidate_responses[i]}")

            conv_text = "\n\n".join(conversation)

            prompt = f"""Analyze this interview and provide a comprehensive summary:

Position: {self.position}
Interview Type: {self.interview_type}
Candidate: {self.candidate_name}

Conversation:
{conv_text}

Provide a detailed summary including:
1. Overall performance assessment
2. Key strengths demonstrated
3. Areas of concern or weakness
4. Notable responses or insights
5. Recommendation (Strong Yes / Yes / Maybe / No)

Format the summary in a clear, professional manner."""

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert interview evaluator."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=1000
            )

            summary = response.choices[0].message.content
            return summary

        except Exception as e:
            Logger.error(f"Error generating summary: {e}")
            return "Summary generation failed."

    def get_interview_data(self) -> Dict[str, Any]:
        """Get all interview data"""
        return {
            "interview_type": self.interview_type,
            "position": self.position,
            "candidate_name": self.candidate_name,
            "questions": self.questions_asked,
            "responses": self.candidate_responses,
            "conversation_history": self.conversation_history
        }
