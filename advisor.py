import os
from data_store import load_purchases


def spending_context(purchases):
    """Rows arrive in ascending timestamp and ID order."""
    recent = purchases[-5:]
    total = sum(p["price"] for p in recent)
    needs = sum(p["need_or_want"] == "Need" for p in purchases)
    wants = sum(p["need_or_want"] == "Want" for p in purchases)
    return (f"Last {len(recent)} purchases: ₹{total:.2f}. "
            f"All purchases: {needs} needs, {wants} wants.")


def ask_advisor(user_input):
    from dotenv import load_dotenv
    load_dotenv()
    key = os.getenv("GOOGLE_API_KEY")
    model = os.getenv("GEMINI_MODEL")
    if not key or not model:
        return "Set GOOGLE_API_KEY and GEMINI_MODEL to enable the advisor."
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.messages import HumanMessage

    context = spending_context(load_purchases())
    prompt = (f"{context}\nPurchase under consideration: {user_input}\n"
              "Explain the trade-offs of buying now or waiting.")
    llm = ChatGoogleGenerativeAI(google_api_key=key, model=model, temperature=0.6)
    return llm.invoke([HumanMessage(content=prompt)]).content
