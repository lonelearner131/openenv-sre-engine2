import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM

# Import the tools
from tools import (
    query_simulator_logs, 
    inspect_simulator_config, 
    submit_resolution, 
    web_search, 
    post_to_slack
)

load_dotenv()

# Define the High-Reasoning Brain for the Manager and Specialists
# We use the explicit base_url to ensure Groq is utilized
# Explicitly force CrewAI to use the Hugging Face OpenAI-compatible router
best_llm = LLM(
    model="openai/meta-llama/Llama-3.1-8B-Instruct",
    api_key=os.getenv("HUGGINGFACE_API_KEY"),  # <-- Swapped to HF Key
    base_url="https://router.huggingface.co/v1",
    temperature=0.1
)

def run_incident_response(issue_description: str):
    """
    Kicks off a Hierarchical Autonomous Crew.
    The Manager oversees the specialists and ensures tool execution.
    """

    # 1. THE SPECIALISTS
    investigator = Agent(
        role="Infrastructure Investigator",
        goal="Identify the exact root cause in the logs/configs. You MUST provide the specific error string.",
        backstory="Expert SRE with 20 years of experience in distributed systems debugging.",
        tools=[query_simulator_logs, inspect_simulator_config],
        llm=best_llm,
        verbose=True,
        allow_delegation=False
    )

    threat_intel = Agent(
        role="Threat Intel Specialist",
        goal="Find real-world fixes for the errors identified by the investigator.",
        backstory="Cybersecurity and systems researcher who scours technical docs and forums.",
        tools=[web_search],
        llm=best_llm,
        verbose=True,
        allow_delegation=False
    )

    remediation_engineer = Agent(
        role="Remediation Engineer",
        goal="Apply the fix to the simulator and notify the team via Slack.",
        backstory="DevOps engineer who specializes in automated patching and communication.",
        tools=[submit_resolution, post_to_slack],
        llm=best_llm,
        verbose=True,
        allow_delegation=False
    )

    # 2. THE TASKS (Simplified for the Manager to delegate)
    investigate_task = Task(
        description=f"Analyze the alert '{issue_description}' and find the root cause in the simulator logs.",
        expected_output="The exact error found and the file it was found in.",
        agent=investigator
    )

    research_task = Task(
        description="Search for the best practices to resolve the specific error found during investigation.",
        expected_output="A summary of the verified fix for this type of outage.",
        agent=threat_intel
    )

    remediate_task = Task(
        description="Execute the 'Submit Simulator Resolution' tool AND the 'Post to Slack' tool. Do not finish until both return success.",
        expected_output="Verification that the fix was applied and Slack was notified.",
        agent=remediation_engineer
    )

    # 3. THE CREW (Hierarchical)
    # By setting process=Process.hierarchical and providing a manager_llm,
    # CrewAI creates a 'virtual' manager that validates task completion.
    sre_crew = Crew(
        agents=[investigator, threat_intel, remediation_engineer],
        tasks=[investigate_task, research_task, remediate_task],
        process=Process.hierarchical,
        manager_llm=best_llm,
        verbose=True
    )
    
    print("\n🚀 Kicking off Hierarchical SRE Pipeline...")
    return sre_crew.kickoff()