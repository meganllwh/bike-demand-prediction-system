from agent.agent_pipeline import run_agent

question = (
    "What factors should operators consider when selecting bike-sharing station locations?"
)

answer = run_agent(question)

print("\nAGENT RESPONSE:")
print(answer)
