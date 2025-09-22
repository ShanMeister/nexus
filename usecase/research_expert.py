import os
from dotenv import load_dotenv
from primisai.nexus.core import Agent, Supervisor
from primisai.nexus.utils.debugger import Debugger
from googlesearch import search

# Load environment variables
load_dotenv('usecase/conf/.env')

# LLM Configuration
llm_config = {
    "api_key": os.getenv('AOAI_API_KEY'),
    "azure_endpoint": os.getenv('AOAI_ENDPOINT'),
    "model": os.getenv('AOAI_MODEL'),
    "api_version": os.getenv('AOAI_API_VERSION')
}

# Dynamic input

# Prompt templates
research_prompt = (
    "You analyze questions and find research papers to solve these questions.\n"
    "Task: Identify the 10 most-cited academic papers related to the question\n"
    "Return the output in JSON format as a list under the key 'papers'.\n"
    "Each paper must include:\n"
    "- Title\n- Authors\n- Publication year\n- Journal or conference\n- Citation count\n- DOI or link (if available)\n- Summary of contribution\n\n"
    "Filters: Publication year: 2018 and later"
)

summary_agent_prompt = (
    "You are an expert research summarizer.\n"
    "You will be given a list of academic papers in JSON format under the key 'papers'.\n"
    "Each paper includes title, authors, year, journal, citation count, DOI, and summary.\n\n"
    "Your job is to:\n"
    "1. Summarize the overall trends and key findings across all papers.\n"
    "2. Highlight the most influential papers and explain why.\n"
    "3. Identify any common methods, datasets, or challenges.\n"
    "4. Write a concise research report suitable for meeting notes.\n\n"
    "Structure your output using headings or bullet points."
)

# def fetch_top_search_results(query):
#     search_results = search(query, num_results=30)
#     return search_results
#
# tools = [
#     {
#         "type": "function",
#         "metadata": {
#             "function":{
#                 "name": "google_search_tool",
#                 "description": "Searches the internet for information",
#                 "parameters": {
#                     "type": "object",
#                     "properties": {
#                         "query": {"type": "string", "description": "The question"},
#                     },
#                     "required": ["query"]
#                 }
#             }
#         },
#         "tool": fetch_top_search_results
#     }
# ]

# Initialize Supervisors
main_supervisor = Supervisor(
    name="MainSupervisor",
    llm_config=llm_config,
    workflow_id="custom_workflow_0422"
)

assistant_supervisor = Supervisor(
    name="ResearchManager",
    llm_config=llm_config,
    is_assistant=True,
    system_message="You manage research analysis tasks."
)

# Inject prompts
research_agent = Agent(
    name="ResearchAnalyst",
    llm_config=llm_config,
    system_message=research_prompt
)

summarizer_agent = Agent(
    name="Summarizer",
    llm_config=llm_config,
    system_message=summary_agent_prompt
)

# Register supervisors and agents
main_supervisor.register_agent(assistant_supervisor)
assistant_supervisor.register_agent(research_agent)
assistant_supervisor.register_agent(summarizer_agent)

# Display agent graph
main_supervisor.display_agent_graph()

# Execute research agent
main_supervisor.start_interactive_session()


