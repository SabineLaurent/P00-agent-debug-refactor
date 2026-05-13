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
            answer = agent.invoke({"input": user_input})
            print(f"\nRéponse: {answer['output']}")
        except KeyboardInterrupt:
            print("\nÀ bientôt!")
            break


if __name__ == "__main__":
    main()
