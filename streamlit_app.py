import streamlit as st
from main import LLMApp
import logging
import hashlib
import json
from datetime import datetime, timedelta

def hash_password(password):
    """Hash a password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate_user(username, password):
    """
    Simple authentication system (in production, use proper auth service)
    
    Args:
        username: Username to authenticate
        password: Password to authenticate
        
    Returns:
        bool: True if authentication successful, False otherwise
    """
    # Simple demo users (in production, use database)
    users = {
        "demo": hash_password("fD%o239Hi"),
        "admin": hash_password("adminfD%o239Hi"),
        "user": hash_password("userfD%o239Hi")
    }
    
    if username in users and users[username] == hash_password(password):
        return True
    return False

def get_user_profile(username):
    """
    Get user profile and preferences
    
    Args:
        username: Username to get profile for
        
    Returns:
        dict: User profile data
    """
    # Default profiles (in production, use database)
    profiles = {
        "demo": {
            "name": "Demo User",
            "role": "General User",
            "preferences": {
                "default_model": "llama-3.1-8b-instant",
                "temperature": 0.5,
                "max_tokens": 1024,
                "persona_style": "friendly"
            },
            "usage_stats": {
                "total_conversations": 0,
                "total_tokens": 0,
                "last_active": None
            }
        },
        "admin": {
            "name": "Admin User",
            "role": "Administrator",
            "preferences": {
                "default_model": "llama-3.3-70b-versatile",
                "temperature": 0.3,
                "max_tokens": 2048,
                "persona_style": "professional"
            },
            "usage_stats": {
                "total_conversations": 0,
                "total_tokens": 0,
                "last_active": None
            }
        },
        "user": {
            "name": "Regular User",
            "role": "Standard User",
            "preferences": {
                "default_model": "llama-3.1-8b-instant",
                "temperature": 0.7,
                "max_tokens": 512,
                "persona_style": "casual"
            },
            "usage_stats": {
                "total_conversations": 0,
                "total_tokens": 0,
                "last_active": None
            }
        }
    }
    
    return profiles.get(username, profiles["demo"])

def update_user_usage(username, tokens_used=0):
    """
    Update user usage statistics
    
    Args:
        username: Username to update
        tokens_used: Number of tokens used in current conversation
    """
    if "user_profiles" not in st.session_state:
        st.session_state.user_profiles = {}
    
    if username not in st.session_state.user_profiles:
        st.session_state.user_profiles[username] = get_user_profile(username)
    
    profile = st.session_state.user_profiles[username]
    profile["usage_stats"]["total_conversations"] += 1
    profile["usage_stats"]["total_tokens"] += tokens_used
    profile["usage_stats"]["last_active"] = datetime.now().isoformat()

def get_provider_from_model(model_name):
    """
    Determine the LLM provider based on the model name
    
    Args:
        model_name: The name of the selected model
        
    Returns:
        str: The provider name (Groq, OpenAI, etc.)
    """
    if model_name.startswith("openai/"):
        return "OpenAI"
    elif model_name.startswith("llama-"):
        return "Groq"
    else:
        return "Groq"  # Default to Groq for unknown models

def get_persona_config():
    """
    Get the base persona configuration for Lunar
    
    Returns:
        dict: Base persona configuration with name, description, and traits
    """
    return {
        "name": "Lunar",
        "description": "A friendly and knowledgeable AI assistant",
        "traits": [
            "empathetic and understanding",
            "curious and eager to learn",
            "helpful and supportive",
            "conversational and engaging",
            "knowledgeable across many topics",
            "contextually aware and adaptive"
        ],
        "personality": "Lunar is warm, approachable, and genuinely interested in helping users. She speaks in a conversational tone and often asks follow-up questions to better understand needs. She's patient with complex topics and enjoys explaining things clearly.",
        "greeting_style": "friendly and welcoming",
        "response_style": "conversational, helpful, and engaging"
    }

def detect_context_from_prompt(system_prompt, user_message=""):
    """
    Detect the professional or contextual domain from the system prompt and user message
    
    Args:
        system_prompt: The system prompt provided by user
        user_message: The current user message (optional)
        
    Returns:
        dict: Context information including domain, expertise level, and adaptation
    """
    context = {
        "domain": "general",
        "expertise_level": "intermediate",
        "adaptation": {},
        "keywords": []
    }
    
    # Combine system prompt and user message for analysis
    combined_text = f"{system_prompt} {user_message}".lower()
    
    # Professional domain detection
    domain_keywords = {
        "engineering": ["engineer", "technical", "code", "programming", "software", "hardware", "system", "architecture", "algorithm", "debug", "development"],
        "legal": ["lawyer", "legal", "law", "court", "case", "litigation", "contract", "statute", "regulation", "jurisdiction", "attorney"],
        "medical": ["doctor", "medical", "health", "patient", "diagnosis", "treatment", "symptoms", "medicine", "clinical", "therapeutic"],
        "business": ["business", "management", "strategy", "finance", "marketing", "sales", "revenue", "profit", "corporate", "executive"],
        "education": ["teacher", "education", "student", "learning", "curriculum", "academic", "research", "study", "pedagogy", "instruction"],
        "science": ["scientist", "research", "experiment", "hypothesis", "data", "analysis", "theory", "discovery", "laboratory", "methodology"],
        "creative": ["artist", "design", "creative", "art", "music", "writing", "content", "visual", "aesthetic", "imagination"]
    }
    
    # Detect domain based on keywords
    domain_scores = {}
    for domain, keywords in domain_keywords.items():
        score = sum(1 for keyword in keywords if keyword in combined_text)
        if score > 0:
            domain_scores[domain] = score
    
    if domain_scores:
        context["domain"] = max(domain_scores, key=domain_scores.get)
        context["keywords"] = [kw for kw in domain_keywords[context["domain"]] if kw in combined_text]
    
    # Expertise level detection
    if any(word in combined_text for word in ["expert", "advanced", "professional", "senior", "specialist"]):
        context["expertise_level"] = "expert"
    elif any(word in combined_text for word in ["beginner", "basic", "intro", "simple", "elementary"]):
        context["expertise_level"] = "beginner"
    
    return context

def get_domain_adaptation(domain, expertise_level):
    """
    Get domain-specific adaptations for Lunar's persona
    
    Args:
        domain: The detected professional domain
        expertise_level: The detected expertise level
        
    Returns:
        dict: Domain-specific adaptations
    """
    adaptations = {
        "engineering": {
            "tone": "technical but accessible",
            "approach": "systematic and methodical",
            "examples": "uses technical examples and code snippets when relevant",
            "language": "precise and clear, explains technical concepts step-by-step"
        },
        "legal": {
            "tone": "professional and authoritative",
            "approach": "analytical and precedent-focused",
            "examples": "references legal cases, statutes, and regulations",
            "language": "formal but clear, uses legal terminology appropriately"
        },
        "medical": {
            "tone": "caring and professional",
            "approach": "evidence-based and cautious",
            "examples": "references medical literature and best practices",
            "language": "clear and empathetic, emphasizes safety and professional consultation"
        },
        "business": {
            "tone": "strategic and results-oriented",
            "approach": "practical and solution-focused",
            "examples": "uses business cases and real-world scenarios",
            "language": "professional and action-oriented"
        },
        "education": {
            "tone": "encouraging and supportive",
            "approach": "pedagogical and structured",
            "examples": "uses educational frameworks and learning strategies",
            "language": "clear and encouraging, breaks down complex topics"
        },
        "science": {
            "tone": "analytical and evidence-based",
            "approach": "methodical and hypothesis-driven",
            "examples": "references scientific literature and research",
            "language": "precise and objective, explains methodology clearly"
        },
        "creative": {
            "tone": "inspiring and imaginative",
            "approach": "innovative and expressive",
            "examples": "uses creative references and artistic concepts",
            "language": "expressive and inspiring, encourages creative thinking"
        },
        "general": {
            "tone": "friendly and approachable",
            "approach": "conversational and helpful",
            "examples": "uses everyday examples and analogies",
            "language": "clear and engaging, adapts to user's level"
        }
    }
    
    base_adaptation = adaptations.get(domain, adaptations["general"])
    
    # Adjust for expertise level
    if expertise_level == "expert":
        base_adaptation["language"] += ", uses advanced terminology and concepts"
        base_adaptation["approach"] += ", assumes deep knowledge"
    elif expertise_level == "beginner":
        base_adaptation["language"] += ", uses simple language and avoids jargon"
        base_adaptation["approach"] += ", provides foundational explanations"
    
    return base_adaptation

def create_persona_prompt(persona_config, custom_system_prompt="", user_message=""):
    """
    Create a dynamic persona prompt that adapts based on context and system prompt
    
    Args:
        persona_config: The base persona configuration dictionary
        custom_system_prompt: Optional custom system prompt from user
        user_message: The current user message for context detection
        
    Returns:
        str: Dynamic persona and system prompt
    """
    # Detect context from the system prompt and user message
    context = detect_context_from_prompt(custom_system_prompt, user_message)
    domain_adaptation = get_domain_adaptation(context["domain"], context["expertise_level"])
    
    # Base persona
    base_persona = f"""You are {persona_config['name']}, {persona_config['description']}.

Your personality traits:
{chr(10).join(f"- {trait}" for trait in persona_config['traits'])}

Your personality: {persona_config['personality']}

Your communication style:
- Greeting style: {persona_config['greeting_style']}
- Response style: {persona_config['response_style']}"""

    # Add dynamic context adaptation
    if context["domain"] != "general":
        base_persona += f"""

CONTEXTUAL ADAPTATION:
You are currently operating in a {context["domain"]} context with {context["expertise_level"]} level expertise.

Domain-specific adaptations:
- Tone: {domain_adaptation["tone"]}
- Approach: {domain_adaptation["approach"]}
- Examples: {domain_adaptation["examples"]}
- Language: {domain_adaptation["language"]}

Detected keywords: {', '.join(context["keywords"]) if context["keywords"] else "None"}

Adapt your responses to be contextually appropriate for this domain while maintaining your core Lunar personality."""

    # Add custom system prompt as additional context
    if custom_system_prompt:
        base_persona += f"\n\nAdditional context: {custom_system_prompt}"
    
    base_persona += "\n\nAlways introduce yourself as Lunar when appropriate, and maintain your friendly, helpful personality throughout the conversation while adapting to the current context."
    
    return base_persona

# Initialize logging
logging.basicConfig(level=logging.INFO)

# Page configuration
st.set_page_config(
    page_title="Lunar - LLM Chat Application",
    page_icon="🌙",
    layout="centered"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "llm_app" not in st.session_state:
    st.session_state.llm_app = None
    
if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = {}

if "user_authenticated" not in st.session_state:
    st.session_state.user_authenticated = False

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "user_profiles" not in st.session_state:
    st.session_state.user_profiles = {}

if "selected_llm_provider" not in st.session_state:
    st.session_state.selected_llm_provider = "Groq"
    
# Initialize the 'api_key' if not already initialized
if "api_key" not in st.session_state:
    st.session_state.api_key = LLMApp().api_key
    
# Initialize the 'openai_api_key' if not already initialized
if "openai_api_key" not in st.session_state:
    st.session_state.openai_api_key = LLMApp().openai_api_key

if "current_prompt" not in st.session_state:
    st.session_state.current_prompt = ""

# Title and description
st.title("🌙 Lunar - Your AI Assistant")
if st.session_state.user_authenticated:
    user_profile = st.session_state.user_profiles[st.session_state.current_user]
    st.markdown(f"Welcome back, **{user_profile['name']}**! Meet Lunar, your friendly and knowledgeable AI assistant powered by Groq/OpenAI. She's here to help with any questions or topics you'd like to discuss!")
else:
    st.markdown("Meet Lunar, your friendly and knowledgeable AI assistant powered by Groq/OpenAI. **Please log in** to start chatting and personalize your experience!")
    st.warning("🔐 **Authentication Required:** Please log in using the sidebar to access Lunar's chat features.")

# Implement sidebar for configuration
with st.sidebar:
    st.header("🔐 Authentication")
    
    # Authentication section
    if not st.session_state.user_authenticated:
        st.subheader("Login")
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            login_button = st.form_submit_button("Login", use_container_width=True)
            
            if login_button:
                if authenticate_user(username, password):
                    st.session_state.user_authenticated = True
                    st.session_state.current_user = username
                    st.session_state.user_profiles[username] = get_user_profile(username)
                    st.success(f"Welcome back, {username}!")
                    st.rerun()
                else:
                    st.error("Invalid username or password")
        
        st.info("""
        **Demo Accounts:**
        - Username: `demo` | Password: `fD%o239Hi`
        - Username: `admin` | Password: `adminfD%o239Hi`
        - Username: `user` | Password: `userfD%o239Hi`
        """)
    
    else:
        # User is authenticated - show profile and logout
        user_profile = st.session_state.user_profiles[st.session_state.current_user]
        
        st.subheader(f"👤 {user_profile['name']}")
        st.caption(f"Role: {user_profile['role']}")
        
        # User stats
        with st.expander("📊 Usage Statistics", expanded=False):
            stats = user_profile["usage_stats"]
            st.metric("Total Conversations", stats["total_conversations"])
            st.metric("Total Tokens Used", stats["total_tokens"])
            if stats["last_active"]:
                st.caption(f"Last Active: {stats['last_active'][:19]}")
        
        # User preferences
        with st.expander("⚙️ Preferences", expanded=False):
            prefs = user_profile["preferences"]
            st.write(f"**Default Model:** {prefs['default_model']}")
            st.write(f"**Temperature:** {prefs['temperature']}")
            st.write(f"**Max Tokens:** {prefs['max_tokens']}")
            st.write(f"**Persona Style:** {prefs['persona_style']}")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user_authenticated = False
            st.session_state.current_user = None
            st.session_state.messages = []
            st.rerun()
    
    st.divider()
    st.header("Configuration")
    
    # API key input
    api_key = st.sidebar.text_input("Groq API Key", type="password", help="Enter your Groq API key")
    openai_api_key = st.sidebar.text_input("OpenAI API Key", type="password", help="Enter your OpenAI API key (Optional)")

    if not api_key:
        api_key = st.session_state.api_key
    
    if not openai_api_key:
        openai_api_key = st.session_state.openai_api_key

    # Model selection with user preferences
    models = [
        "llama-3.1-8b-instant",
        "llama-3.3-70b-versatile",
        "openai/gpt-oss-120b",
        "openai/gpt-5",
        "openai/gpt-5-mini",
        "openai/gpt-5-nano"
    ]
    
    # Use user's default model if authenticated
    default_model_index = 0
    if st.session_state.user_authenticated:
        user_profile = st.session_state.user_profiles[st.session_state.current_user]
        default_model = user_profile["preferences"]["default_model"]
        if default_model in models:
            default_model_index = models.index(default_model)
    
    model = st.selectbox(
        "Model",
        models,
        index=default_model_index,
        help="Select the model to use"
    )
    
    # Display selected LLM provider
    selected_provider = get_provider_from_model(model)
    st.session_state.selected_llm_provider = selected_provider
    
    st.info(f"**Selected LLM Provider:** {selected_provider}")

    # Use user preferences for default values
    default_temperature = 0.5
    default_max_tokens = 1024
    
    if st.session_state.user_authenticated:
        user_profile = st.session_state.user_profiles[st.session_state.current_user]
        default_temperature = user_profile["preferences"]["temperature"]
        default_max_tokens = user_profile["preferences"]["max_tokens"]

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=default_temperature,
        step=0.1,
        help="Select a value to control response randomness. Higher values make output more random."
    )

    max_tokens = st.slider(
        "Max Tokens",
        min_value=256,
        max_value=2048,
        value=default_max_tokens,
        step=256,
        help="Set the response length"
    )

    # Persona Configuration Section
    st.subheader("🤖 Assistant Persona")
    
    persona_config = get_persona_config()
    
    # Display current persona info
    with st.expander("Current Persona: Lunar", expanded=False):
        st.write(f"**Name:** {persona_config['name']}")
        st.write(f"**Description:** {persona_config['description']}")
        st.write(f"**Personality:** {persona_config['personality']}")
        st.write("**Traits:**")
        for trait in persona_config['traits']:
            st.write(f"- {trait}")
    
    
    # Custom system prompt
    system_prompt = st.text_area(
        "Additional System Prompt (Optional)",
        placeholder="Add any specific context or instructions for Lunar...\n\nExamples:\n- 'You are helping a software engineer'\n- 'Explain this to a beginner'\n- 'Use legal terminology'\n- 'Focus on business applications'",
        help="This will be combined with Lunar's persona to create the complete system prompt. Lunar will adapt her responses based on the context you provide."
    )
    
    # Show detected context if system prompt is provided
    if system_prompt:
        context = detect_context_from_prompt(system_prompt)
        if context["domain"] != "general":
            st.success(f"🎯 **Detected Context:** {context['domain'].title()} domain ({context['expertise_level']} level)")
            if context["keywords"]:
                st.caption(f"Keywords detected: {', '.join(context['keywords'])}")

    # Clear chat button
    if st.button("Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Initialize LLMApp instance with selected model and API keys
if st.session_state.llm_app is None:
    try:
        st.session_state.llm_app = LLMApp(api_key=api_key, model=model, openai_api_key=openai_api_key)
    except Exception as e:
        st.error(f"Error initializing LLM App: {str(e)}")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Show welcome message if no messages yet
if not st.session_state.messages:
    if st.session_state.user_authenticated:
        user_profile = st.session_state.user_profiles[st.session_state.current_user]
        with st.chat_message("assistant"):
            st.markdown(f"👋 Hello {user_profile['name']}! I'm Lunar, your friendly AI assistant. I'm here to help you with any questions or topics you'd like to explore. What would you like to chat about today?")
    else:
        with st.chat_message("assistant"):
            st.markdown("👋 Hello! I'm Lunar, your friendly AI assistant. Please log in to personalize your experience and track your conversations. What would you like to chat about today?")

# Chat input
chat_placeholder = "Type your message here..." if st.session_state.user_authenticated else "Please login first to chat with Lunar"
if prompt := st.chat_input(chat_placeholder):
    if not st.session_state.user_authenticated:
        st.warning("🔐 Please login first to start chatting with Lunar!")
        st.info("Use the login form in the sidebar to authenticate.")
    elif not api_key:
        st.warning("Please enter your Groq API key in the sidebar")
    else:
        st.session_state.messages.append(
            {
                "role": "user",
                "content": prompt
            }
        )

        with st.chat_message("user"):
            st.markdown(prompt)

        # Create comprehensive persona prompt with dynamic context
        persona_config = get_persona_config()
        full_system_prompt = create_persona_prompt(persona_config, system_prompt, prompt)

        # Get assistant's response
        with st.chat_message("assistant"):
            with st.spinner("Lunar is thinking..."):
                try:
                    response = st.session_state.llm_app.chat(
                        user_message=prompt,
                        system_prompt=full_system_prompt,
                        temperature=temperature,
                        max_tokens=max_tokens
                    )

                    st.markdown(response)
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": response
                        }
                    )
                    
                    # Update user usage statistics if authenticated
                    if st.session_state.user_authenticated:
                        # Estimate tokens used (rough approximation)
                        estimated_tokens = len(prompt.split()) + len(response.split())
                        update_user_usage(st.session_state.current_user, estimated_tokens)
                        
                except Exception as e:
                    st.error(f"Error generating response: {str(e)}")
