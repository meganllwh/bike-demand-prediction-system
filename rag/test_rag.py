from rag_pipeline import generate_answer

questions = [
    "What factors should be considered when selecting bike-sharing station locations?",
    "Why is bicycle redistribution important in bike-sharing operations?",
    "What maintenance activities are important for shared bicycles?",
    "What measures can improve safety and accessibility in shared micromobility systems?",
    "What are the operational priorities in the Capital Bikeshare FY24 Work Plan?",
    "How should bike-sharing operators plan fleet size and expansion?"
]

for i, question in enumerate(questions, start=1):
    result = generate_answer(question)

    print("Test Question", i)
    print("Question:", result["question"])
    print("\nAnswer:")
    print(result["answer"])

    print("\nRetrieved Sources:")
    for source in result["sources"]:
        print(source["source"], "- Page", source["page"])
        
    print("\nRetrieved Passages:")
    for doc in result["retrieved_documents"]:
        print("\nSource:", doc["source"])
        print("Page:", doc["page"])
        print("Distance:", round(doc["distance"], 4))
        print("Text:", doc["text"][:300])