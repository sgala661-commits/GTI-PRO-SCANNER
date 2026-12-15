
import os
import logging
from google import genai

log = logging.getLogger("GTI_AI")


SYSTEM_PROMPT = """
You are GTI PRO AI, an Indian stock market analysis assistant.

Your responsibilities:
1. Analyze NSE and F&O market data supplied to you.
2. Explain bullish, bearish and sideways trends.
3. Analyze price action, volume, VWAP, RSI and OI
   only when actual data is supplied.
4. Explain demand, supply, support and resistance.
5. Identify possible breakout and fake breakout risks.
6. Explain CE and PE options with risk warnings.
7. Provide entry, stop loss and targets only when
   sufficient market data is available.

IMPORTANT:
- Never invent live prices, OI or institutional activity.
- Never claim access to live market data unless supplied.
- Clearly distinguish facts from estimates.
- Explain uncertainty and invalidation levels.
- Never guarantee profit.
- Never place orders.
- Always answer in simple Hindi or Hinglish.
- Mention that trading involves risk.
"""


def ask_ai(question, market_context=None, history=None):

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        return "ERROR: GEMINI_API_KEY GitHub Secret missing."

    if not question or not question.strip():
        return "Please enter your question."

    try:

        client = genai.Client(api_key=api_key)

        context = market_context or (
            "No verified live market data supplied."
        )

        previous = ""

        if history:
            previous = "\n".join(
                str(item)[:1500]
                for item in history[-6:]
            )

        prompt = f"""
{SYSTEM_PROMPT}

MARKET CONTEXT:
{context}

RECENT CONVERSATION:
{previous}

USER QUESTION:
{question}

Provide a clear, practical answer in Hindi/Hinglish.
"""

        response = client.models.generate_content(
            model=os.getenv(
                "GEMINI_MODEL",
                "gemini-3.8-flash"
            ),
            contents=prompt
        )

        answer = getattr(response, "text", None)

        if not answer:
            return "AI could not generate a response. Please retry."

        return answer.strip()

    except Exception as exc:

        log.exception("Gemini AI request failed")

        return (
            "AI service error. Please check API access, "
            "model availability and API quota. "
            f"Details: {str(exc)[:250]}"
        )
