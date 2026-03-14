COST_PER_1K = {
    "gpt-4o":                      {"input": 0.005,   "output": 0.015},
    "gpt-4o-mini":                 {"input": 0.00015, "output": 0.0006},
    "gpt-3.5-turbo":               {"input": 0.0005,  "output": 0.0015},
    "claude-3-5-sonnet-20241022":  {"input": 0.003,   "output": 0.015},
    "claude-3-haiku-20240307":     {"input": 0.00025, "output": 0.00125},
    "claude-sonnet-4-6":           {"input": 0.003,   "output": 0.015},
    "llama-3.1-70b-versatile":     {"input": 0.00059, "output": 0.00079},
}


def calculate_cost(model: str, tokens_in: int, tokens_out: int) -> float:
    rates = COST_PER_1K.get(model, {"input": 0, "output": 0})
    return round((tokens_in / 1000) * rates["input"] + (tokens_out / 1000) * rates["output"], 8)
