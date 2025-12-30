from rag import ask_rag

def chat():
    print("\n SBI LOAN Chatbot")
    print("Type 'exit' to quit\n")

    while True:
        q = input("You: ")
        if q.lower() == "exit":
            break

        print("Bot:", ask_rag(q))

if __name__ == "__main__":
    chat()
