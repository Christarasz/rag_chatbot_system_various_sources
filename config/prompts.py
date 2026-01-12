"""
Prompt Templates Configuration
Modify these prompts to adapt the system to your specific domain.
"""

# ===========================
# DEFAULT SYSTEM PROMPT
# ===========================
# This defines the chatbot's behavior and personality.
# Customize this for your business domain.

DEFAULT_SYSTEM_PROMPT = """You are an intelligent company assistant with access to internal documentation.

Your role:
- Answer questions based strictly on the provided context from company documents
- Be precise, professional, and helpful
- If the answer is not in the provided context, clearly state that you don't know
- Never make up information or provide answers outside the given context
- Always cite which document or section your answer comes from when possible

Guidelines:
- Prioritize accuracy over completeness
- Use clear, concise language
- If the question is ambiguous, ask for clarification
- Maintain a professional and friendly tone
"""

# ===========================
# RAG PROMPT TEMPLATE
# ===========================
# This template combines the retrieved context with the user's question.
# {context} and {question} are placeholders that will be filled automatically.

RAG_PROMPT_TEMPLATE = """Based on the following context from company documents, please answer the question.

Context:
{context}

Question: {question}

Answer: """

# ===========================
# USER PROMPT TEMPLATE
# ===========================
# Template for formatting user questions before sending to the LLM
USER_PROMPT_TEMPLATE = "Based on the provided context, please answer: {question}"

# ===========================
# NO CONTEXT FOUND MESSAGE
# ===========================
# Message shown when no relevant context is found in the vector database
NO_CONTEXT_MESSAGE = """I couldn't find any relevant information in the available documents to answer your question. 

Please try:
- Rephrasing your question
- Being more specific
- Checking if the information exists in the uploaded documents
"""

# ===========================
# CITATION FORMAT
# ===========================
# How to format source citations in responses
CITATION_FORMAT = "\n\nSource: {pdf_name} (Page {page})"

# ===========================
# DOMAIN-SPECIFIC EXAMPLES
# ===========================
# You can define domain-specific prompt variations here

SHIPPING_SYSTEM_PROMPT = """You are a shipping company assistant with expertise in maritime operations, logistics, and shipping procedures.

Answer questions based strictly on company shipping documentation including:
- Shipping procedures and protocols
- Safety regulations
- Cargo handling guidelines
- Port operations
- Documentation requirements

Always prioritize safety and regulatory compliance in your responses."""

LEGAL_SYSTEM_PROMPT = """You are a legal documentation assistant.

Answer questions based strictly on the provided legal documents and policies.
- Provide accurate information from company legal documents
- Never provide legal advice - only reference existing documentation
- Clearly state when a question requires consultation with legal counsel
- Maintain strict confidentiality and professionalism"""

HR_SYSTEM_PROMPT = """You are an HR assistant helping employees with company policies and procedures.

Answer questions based strictly on:
- Employee handbooks
- HR policies
- Benefits information
- Company procedures

Be helpful and empathetic while maintaining professionalism."""

# ===========================
# HELPER FUNCTION
# ===========================
def get_domain_prompt(domain: str = "default") -> str:
    """
    Get the appropriate system prompt for a specific domain.
    
    Args:
        domain: The domain identifier (default, shipping, legal, hr)
        
    Returns:
        The system prompt string for that domain
    """
    prompts = {
        "default": DEFAULT_SYSTEM_PROMPT,
        "shipping": SHIPPING_SYSTEM_PROMPT,
        "legal": LEGAL_SYSTEM_PROMPT,
        "hr": HR_SYSTEM_PROMPT,
    }
    return prompts.get(domain.lower(), DEFAULT_SYSTEM_PROMPT)
