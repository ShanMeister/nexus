import os
from dotenv import load_dotenv
from mcp.server.fastmcp.server import logger
from primisai.nexus.core import Agent, Supervisor

load_dotenv('usecase/conf/.env')

# 配置大型語言模型參數
llm_config = {
    "api_key": os.getenv('AOAI_API_KEY'),
    "azure_endpoint": os.getenv('AOAI_ENDPOINT'),
    "model": os.getenv('AOAI_MODEL'),
    "api_version": os.getenv('AOAI_API_VERSION')
}

# 創建名為 "ProgrammingTaskCoordinator" 的根監督者
try:
    coordinator = Supervisor(
        name="ProgrammingTaskCoordinator",
        llm_config=llm_config,
        workflow_id="coder_multiagent_0423"
    )

    code_generator = Agent(
        name="CoderAgent",
        llm_config=llm_config,
        system_message="""
            You are a code engineer. Your task is to write and execute code to solve specific tasks assigned to you.
            
            You will be provided with a problem description.
            1. First, write code in Python to solve it.
            
            Ensure the code is safe, self-contained, and does not access external systems.
            Always print the output at the end of your script for easy inspection.
            """
    )

    code_reviewer = Agent(
        name="ReviewerAgent",
        llm_config=llm_config,
        system_message="You are a coding expert specialized in static code analysis. Your task is Analyze the code and report back the outcome."
    )

    code_verifier = Agent(
        name="VerificationAgent",
        llm_config=llm_config,
        system_message="You are a programming assistant skilled in code refactoring and optimization. Your goal is to enhance code efficiency, readability, and maintainability while preserving functionality."
    )

    coordinator.register_agent(code_generator)
    coordinator.register_agent(code_reviewer)
    coordinator.register_agent(code_verifier)

    coordinator.display_agent_graph()

    coordinator.start_interactive_session()
except Exception as e:
    logger.error(e)
