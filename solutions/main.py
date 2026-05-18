"""Point d'entrée — orchestre la boucle de conversation."""

from agent.builder import build_agent
from config import assert_config


def main() -> None:
    assert_config()
    agent = build_agent()
    print("Assistant prêt. Posez une question (Ctrl+C pour quitter).")
    while True:
        try:
            user_input = input("\nQuestion: ").strip()
            if not user_input:
                continue
            result = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
            print(f"\nRéponse: {result['messages'][-1].content}")
        except KeyboardInterrupt:
            print("\nÀ bientôt!")
            break


if __name__ == "__main__":
    main()
