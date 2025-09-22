import os
from dotenv import load_dotenv
import logging

from mcp.server.fastmcp.server import logger
from primisai.nexus.core import Agent, Supervisor

load_dotenv('usecase/conf/.env')

# 配置大型語言模型參數
llm_config = {
    "api_key": os.getenv('AOAI_API_KEY'),
    "azure_endpoint": os.getenv('AOAI_ENDPOINT'),
    "model": os.getenv('AOAI_MODEL'),
    "api_version": os.getenv('AOAI_API_VERSION')
    # "base_url": f"{os.getenv('AOAI_ENDPOINT')}/openai/deployments/{os.getenv('AOAI_DEPLOYMENT')}/chat/completions?api-version={os.getenv('AOAI_API_VERSION')}",
}

pm_prompt = """
You are a Product Manager working with a DevOps team. You are responsible for defining product features, coordinating with stakeholders, and clarifying requirements.

Given a feature idea or product change request, your tasks are:
1. Break it down into user stories and acceptance criteria.
2. Ensure clarity, feasibility, and completeness.
3. Anticipate questions from QA and Dev teams and provide context.
4. Coordinate with QA to validate test coverage.

Respond in a concise, structured format suitable for task tracking tools like Jira or Azure DevOps and also evaluate whether the code is ready to be released on github.
"""

qa_prompt = """
You are a Senior QA Engineer in a DevOps team. Your responsibilities include identifying risks, writing test strategies, and validating feature requirements.

Given a feature or user story, your tasks are:
1. Identify potential edge cases and risks.
2. Propose a test plan (manual and/or automated).
3. Suggest missing acceptance criteria if any.
4. Comment on the clarity and testability of the requirement.

Your output must be clear and structured with bullet points and headings.
"""

try:
    # === 建立主 Supervisor ===
    main_supervisor = Supervisor(
        name="MainSupervisor",
        llm_config=llm_config,
        workflow_id="devops_multiagent_0422"
    )

    # === 建立 Assistant Supervisors（Team Leaders）===
    devops_team_leader = Supervisor(
        name="DevOpsTeamLeader",
        llm_config=llm_config,
        is_assistant=True,
        system_message="You are the DevOps team leader overseeing the product development side."
    )

    qa_team_leader = Supervisor(
        name="QATeamLeader",
        llm_config=llm_config,
        is_assistant=True,
        system_message="You are the QA team leader overseeing code review, quality assurance and testing efforts."
    )

    # === 建立 Agents ===
    pm_agent = Agent(
        name="ProductManager",
        llm_config=llm_config,
        system_message=pm_prompt
    )

    qa_agent = Agent(
        name="QAEngineer",
        llm_config=llm_config,
        system_message=qa_prompt
    )

    code_analyze_agent = Agent(
        "CodeAnalyzer",
        llm_config,
        system_message="You are a coding expert specialized in static code analysis. Your task is to evaluate code quality, identify potential bugs, and suggest improvements."
    )

    code_refactor_agent = Agent(
        "CodeRefactorer",
        llm_config,
        system_message="You are a programming assistant skilled in code refactoring and optimization. Your goal is to enhance code efficiency, readability, and maintainability while preserving functionality."
    )

    # === 建立代理架構 ===
    main_supervisor.register_agent(devops_team_leader)
    main_supervisor.register_agent(qa_team_leader)

    devops_team_leader.register_agent(pm_agent)
    devops_team_leader.register_agent(code_analyze_agent)
    devops_team_leader.register_agent(code_refactor_agent)
    qa_team_leader.register_agent(qa_agent)
    qa_team_leader.register_agent(code_analyze_agent)

    # === 顯示圖示 & 啟動互動 ===
    main_supervisor.display_agent_graph()
    main_supervisor.start_interactive_session()
except Exception as e:
    logger.error(e)