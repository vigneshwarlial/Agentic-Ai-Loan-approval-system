"""Base agent class for all specialized agents."""
import anthropic
import json
from typing import Optional, Dict, Any
from backend.config import config


class BaseAgent:
    """Base class for all loan analysis agents."""

    def __init__(self, agent_name: str, model: Optional[str] = None):
        """Initialize agent.

        Args:
            agent_name: Name of the agent for logging
            model: Claude model to use (defaults to ANTHROPIC_MODEL_SPECIALIST)
        """
        self.agent_name = agent_name
        self.model = model or config.ANTHROPIC_MODEL_SPECIALIST
        self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    def _create_prompt(self, context: str, instructions: str) -> str:
        """Create analysis prompt for Claude.

        Args:
            context: Application context data
            instructions: Specific analysis instructions

        Returns:
            Formatted prompt string
        """
        return f"""{context}

{instructions}

Provide your response in valid JSON format only, with no additional text."""

    def analyze(self, application_data: Dict[str, Any], context: str = "") -> Dict[str, Any]:
        """Analyze application data using Claude.

        Args:
            application_data: Loan application details
            context: Additional context for analysis

        Returns:
            Analysis result as dictionary
        """
        raise NotImplementedError("Subclasses must implement analyze()")

    def _call_claude(self, prompt: str, max_tokens: int = 1024) -> str:
        """Call Claude API with prompt.

        Args:
            prompt: Prompt to send to Claude
            max_tokens: Maximum tokens in response

        Returns:
            Claude's text response
        """
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text

        except anthropic.APIError as e:
            raise Exception(f"{self.agent_name} API Error: {str(e)}")

    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON from Claude response with error handling.

        Args:
            response: Claude's text response

        Returns:
            Parsed JSON as dictionary
        """
        try:
            # Extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1

            if json_start < 0 or json_end <= json_start:
                # Try with array instead
                json_start = response.find('[')
                json_end = response.rfind(']') + 1
                if json_start < 0 or json_end <= json_start:
                    raise ValueError("No JSON found in response")

            json_str = response[json_start:json_end]

            # Try to parse with strict JSON first
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                # Try to fix common issues
                # Replace control characters and newlines
                json_str_fixed = json_str.replace('\n', ' ').replace('\r', '')
                # Try again
                return json.loads(json_str_fixed)

        except (json.JSONDecodeError, ValueError) as e:
            # Return a structured error response
            print(f"⚠️ {self.agent_name} JSON Parse Error: {str(e)}")
            print(f"Response: {response[:200]}")
            return {
                "error": str(e),
                "agent": self.agent_name,
                "raw_response": response[:500]
            }

    def _format_application_context(self, app_data: Dict[str, Any]) -> str:
        """Format application data as context for analysis.

        Args:
            app_data: Loan application details

        Returns:
            Formatted context string
        """
        return f"""
APPLICATION DETAILS:
- Application ID: {app_data.get('application_id', 'N/A')}
- Age: {app_data.get('age')} years
- Income: ${app_data.get('income', 0):,.2f}
- Employment: {app_data.get('employment_type', 'N/A')}
- Credit Score: {app_data.get('credit_score', 0)}
- Loan Amount: ${app_data.get('loan_amount', 0):,.2f}
- Tenure: {app_data.get('tenure_months', 0)} months
- Liabilities: ${app_data.get('existing_liabilities', 0):,.2f}
- Location: {app_data.get('location', 'Unknown')}
"""
