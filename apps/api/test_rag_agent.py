from rag_agent import agent

def test_agent():
    query = "Compare the AI strategy of Apple and Microsoft."
    print(f"Testing Query: {query}")
    
    # This should trigger decomposition
    response = agent.run(query)
    
    print("\n--- Final Answer ---")
    print(response.answer)
    
    print("\n--- Citations ---")
    for c in response.citations:
        print(f"- {c['source']}")

if __name__ == "__main__":
    test_agent()
