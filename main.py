from rag import ask, get_engine


def main() -> None:
    print("Loading ASTU Study Companion...")
    try:
        get_engine()
    except ValueError as exc:
        print(f"Error: {exc}")
        return

    print("\nASTU Study Companion (Terminal) is ready!")
    print("Ask a question about your notes, or type 'exit' to quit.\n")

    while True:
        question = input("You: ").strip()

        if question.lower() == "exit":
            print("Goodbye! Happy studying.")
            break

        try:
            result = ask(question)
        except ValueError as exc:
            print(f"\nBlocked: {exc}\n")
            continue

        print(f"\nAnswer:\n{result['answer']}\n")

        print("Retrieved Sources:")
        if not result["sources"]:
            print("  (No chunks passed the similarity cutoff)")
        else:
            for i, src in enumerate(result["sources"], start=1):
                score = src["score"]
                score_text = f"{score:.4f}" if score is not None else "N/A"
                print(f"  {i}. [{src['file_name']}] (score: {score_text}) -> {src['text']}")
        print()


if __name__ == "__main__":
    main()
