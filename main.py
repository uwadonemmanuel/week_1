import openai
from groq import Groq
from appconfig import env_config

class LLMApp:

    def __init__(self, api_key=None, model="llama-3.3-70b-versatile", openai_api_key=None):
        """
        Initialize the LLM application
        
        Args:
            api_key: Groq API key (if None, reads from GROQ_API_KEY env var)
            model: Model to use for completions
            openai_api_key: Optional OpenAI API key for OpenAI models
        """

        # self.api_key = api_key or env_config.groq_api_key
        self.api_key = api_key or env_config.api_key
        self.openai_api_key = openai_api_key or env_config.openai_api_key

        if not self.api_key:
            raise ValueError("Groq API key must be provided or set in `GROQ_API_KEY` environment variable")
        
        self.client = Groq(api_key=self.api_key)
        self.model = model
        self.conversation_history = []

        if self.openai_api_key:
            openai.api_key = self.openai_api_key

    def chat(self, user_message, system_prompt=None, temperature=0.5, max_tokens=1024):
        """
        Send a message and get a response from either Groq or OpenAI
        
        Args:
            user_message: The user's message
            system_prompt: Optional system prompt to set context
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens in response
            
        Returns:
            The assistant's response text
        """

        messages = []

        # Default System Prompt if not provided
        if system_prompt is None:
            system_prompt = f"You are GenAI Assistant, an AI that helps answer questions intelligently and politely."

        # Add system prompt to messages
        messages.append({"role": "system", "content": system_prompt})

        # Add conversation history
        if self.conversation_history:
            messages.extend(self.conversation_history)
        
        # Add current user's message
        messages.append({"role": "user", "content": user_message})

        # Check which model is selected and get response accordingly
        if "openai" in self.model:
            # OpenAI model
            response = openai.Completion.create(
                model=self.model,
                prompt=user_message,
                temperature=temperature,
                max_tokens=max_tokens
            )
            assistant_message = response.choices[0].text.strip()
        else:
            # Groq model
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            assistant_message = response.choices[0].message.content
        
        return assistant_message

if __name__=="__main__":

    # Initialize the app
    app = LLMApp()

    while True:
        message = input(f"What do you want to ask: ")
        response = app.chat(message)
        print(f"\nAssistant Response: {response}\n")
        prompt = input("You can type `quit` if done or enter to continue: ")
        if prompt=='quit':
            break
        else:
            continue
        