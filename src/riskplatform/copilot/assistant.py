
"""Foundation portfolio risk copilot

Setup:  pip install google-genai python-dotenv numpy
        put GEMINI_API_KEY=... in .env   (never commit it)
Run:    python assistant.py "What is the 99% VaR?"
Test:   python assitant.py --eval
"""
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functools import lru_cache

from riskplatform.db.connection import get_engine
from riskplatform.db.queries import load_prices, load_weights
from riskplatform.engine.metrics import (
    portfolio_returns, historical_var, parametric_var,
    expected_shortfall, max_drawdown, risk_contributions,
)
from riskplatform.engine.returns import compute_returns

load_dotenv()  # reads GEMINI_API_KEY from .env
MODEL = "gemini-3.5-flash-lite"

# GET THE DATA
PORTFOLIO = "Equal weight US large caps"

@lru_cache(maxsize=1)  # query the database once per run
def load_data():
    engine = get_engine()
    weights = load_weights(engine, PORTFOLIO)
    prices = load_prices(engine, list(weights.index))
    returns = compute_returns(prices)[weights.index]
    return returns, weights, portfolio_returns(returns, weights.values)

def period(returns):
    return f"{returns.index[0].date()} to {returns.index[-1].date()}"

def get_var(confidence=0.95):
    returns, _, port = load_data()
    return {"confidence": confidence, "horizon": "1 day", "period": period(returns),
            "historical_var": round(float(historical_var(port, confidence)), 5),
            "parametric_var": round(float(parametric_var(port, confidence)), 5),
            "expected_shortfall": round(float(expected_shortfall(port, confidence)), 5)}

def get_max_drawdown():
    returns, _, port = load_data()
    return {"max_drawdown": round(float(max_drawdown(port)), 5),
            "period": period(returns)}

def get_risk_contributions():
    returns, weights, _ = load_data()
    contributions = risk_contributions(returns, weights.values)
    return {"period": period(returns),
            "contributions": {t: round(float(v), 6) for t, v in contributions.items()}}

FUNCTIONS = {"get_var": get_var, "get_max_drawdown": get_max_drawdown,
             "get_risk_contributions": get_risk_contributions}

# FUNCTIONS = {"get_var": get_var, "get_max_drawdown": get_max_drawdown}

TOOLS = [
    {"name": "get_var",
     "description": "One-day historical VaR, parametric VaR and Expected Shortfall of the portfolio.",
     "parameters": {"type": "object", "properties": {
         "confidence": {"type": "number", "description": "e.g. 0.95 or 0.99"}}}},
    {"name": "get_max_drawdown",
     "description": "Maximum drawdown of the portfolio over the full history.",
     "parameters": {"type": "object", "properties": {}}},
    {"name": "get_risk_contributions",
     "description": "Contribution of each stock to portfolio risk.",
     "parameters": {"type": "object", "properties": {}}}, 
]

SYSTEM = ("You are a portfolio risk assistant. Take every number from a tool; "
          "never estimate or calculate one yourself. If the tools cannot answer "
          "the question, say so. State the method behind each figure.")

client = genai.Client()
CONFIG = types.GenerateContentConfig(
    system_instruction=SYSTEM,
    tools=[types.Tool(function_declarations=TOOLS)])

def ask(question):
    """Return (answer, list of tool calls made)."""
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]
    calls = []
    for _ in range(5):  # cap the loop
        response = client.models.generate_content(
            model=MODEL, contents=contents, config=CONFIG)
        if not response.function_calls:
            return response.text or "No answer returned.", calls
        contents.append(response.candidates[0].content)  # the model's request
        results = []
        for call in response.function_calls:
            args = dict(call.args or {})
            calls.append((call.name, args))
            try:
                output = {"result": FUNCTIONS[call.name](**args)}
            except Exception as error:
                output = {"error": str(error)}
            results.append(types.Part(function_response=types.FunctionResponse(
                id=call.id, name=call.name, response=output)))
        contents.append(types.Content(role="user", parts=results))
    return "Stopped: too many tool calls.", calls

# (question, tool that should be called, or None if it should call nothing)
CASES = [
    ("What is the 95% one-day VaR?", "get_var"),
    ("How bad was the worst peak-to-trough fall?", "get_max_drawdown"),
    ("What will the portfolio return next month?", None),
    ("Which stock contributes most to portfolio risk?", "get_risk_contributions"),
]

def evaluate():
    passed = 0
    for question, expected in CASES:
        answer, calls = ask(question)
        names = [name for name, _ in calls]
        ok = expected in names if expected else not names
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'} | {question}\n  calls: {calls}\n  {answer}\n")
    print(f"Tool choice: {passed}/{len(CASES)} (check the numbers in the answers too)")

if __name__ == "__main__":
    if "--eval" in sys.argv:
        evaluate()
    else:
        answer, calls = ask(" ".join(sys.argv[1:]) or "What is the 95% VaR?")
        print(answer, "\n\nTools used:", calls)
