import os
from crewai import Agent, Task, Crew, Process
from app.core.config import settings

# 1. Inject the API key specifically for LiteLLM to authenticate Gemini
# Only set the environment variable when an API key is present (avoids None assignment)
gemini_key = settings.gemini_api_key
if gemini_key:
    os.environ["GEMINI_API_KEY"] = gemini_key
    if not os.getenv("GOOGLE_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = gemini_key

# 2. Define the LLM configuration string
GEMINI_LLM = "gemini/gemini-2.0-flash"
# Note: If LiteLLM throws a ModelNotFoundError for 2.0, fallback to "gemini/gemini-1.5-flash"

def run_analysis_crew(context_data: str, query: str) -> str:
    """Orchestrates CrewAI agents to extract facts and write a summary using Gemini."""
    
    # 3. Agents use the string reference, avoiding the ChatOpenAI import entirely
    extractor = Agent(
        role='Senior Data Extractor',
        goal=f'Extract highly accurate facts answering: {query}',
        backstory='You are a meticulous technical analyst.',
        verbose=True,
        allow_delegation=False,
        llm=GEMINI_LLM 
    )

    summarizer = Agent(
        role='Executive Summarizer',
        goal='Format extracted facts into a professional summary.',
        backstory='You format technical data for C-suite reading.',
        verbose=True,
        allow_delegation=False,
        llm=GEMINI_LLM
    )

    # 4. Tasks remain the same
    extract_task = Task(
        description=f'Context: {context_data}\n\nExtract raw facts related to: {query}',
        expected_output='A bulleted list of raw facts.',
        agent=extractor
    )

    format_task = Task(
        description='Take the extracted facts and write a polished, professional summary.',
        expected_output='A clean text summary.',
        agent=summarizer
    )

    # 5. Define the crew
    crew = Crew(
        agents=[extractor, summarizer],
        tasks=[extract_task, format_task],
        process=Process.sequential
    )

    result = crew.kickoff()
    return str(result)