"""
Sputnik Interactive Terminal Chatbot CLI
Command-line interface for testing and querying the Sputnik Campus Companion.

Usage:
    python -m src.sputnik.chatbot.cli
    python -m src.sputnik.chatbot.cli --svm
"""

from __future__ import annotations

import argparse
import sys
from src.sputnik.chatbot.engine import SputnikChatbot


def main() -> None:
    parser = argparse.ArgumentParser(description="Sputnik Campus Companion CLI")
    parser.add_argument("--svm", action="store_true", help="Use Support Vector Machine for routing")
    args = parser.parse_args()

    print("=" * 65)
    print("🛰️  Sputnik: ABV-IIITM Gwalior Campus Companion")
    print("   Machine Learning Query Routing & Knowledge Retrieval System")
    print("=" * 65)
    print("Loading models and indexing 1,780 campus knowledge documents...")

    bot = SputnikChatbot(use_svm=args.svm).initialize()

    print("\n✅ Sputnik is ready! Ask any question about:")
    print("   • Academics & Syllabus")
    print("   • Hostels & Dining Mess")
    print("   • Admissions & Cutoffs")
    print("   • Events, Fests & Calendar")
    print("   • Administration & Faculty")
    print("\n(Type 'exit' or 'quit' to leave)\n")

    while True:
        try:
            query = input("Student 🎓 > ").strip()
            if not query:
                continue
            if query.lower() in ("exit", "quit", "q"):
                print("👋 Thank you for using Sputnik. Good luck with your studies!")
                break

            response = bot.ask(query)
            print("\nSputnik 🛰️ :")
            print(f"[{response['category']} | Confidence: {response['confidence']*100:.1f}%]")
            print("-" * 55)
            print(response["answer"])
            if response["sources"]:
                print("-" * 55)
                print("🔗 Source Citation(s):")
                for s in response["sources"]:
                    print(f"   • {s}")
            print("\n" + "=" * 65 + "\n")

        except (KeyboardInterrupt, EOFError):
            print("\nSession ended.")
            break


if __name__ == "__main__":
    main()
