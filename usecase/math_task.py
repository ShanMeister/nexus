import os, sys
from dotenv import load_dotenv
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from primisai.nexus.config import load_yaml_config, AgentFactory

# Load environment variables
load_dotenv("usecase/conf/.env")

# Load and process the YAML configuration
config = load_yaml_config('usecase/yaml/math.yaml')

# Create the agent structure from YAML
factory = AgentFactory()
context_manager = factory.create_from_config(config)

def chat_with_agents(query: str):
    response = context_manager.chat(query)
    print(f"Context Manager: {response}")

if __name__ == "__main__":
    print("Welcome to the Context-Aware Task Management System!")
    print("\nAvailable agents:")
    context_manager.display_agent_graph()
    print("\nType 'exit' to quit.")

    while True:
        user_input = input("\nYou: ")
        if user_input.lower() == 'exit':
            break
        chat_with_agents(user_input)