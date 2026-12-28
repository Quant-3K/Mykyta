"""Trusted subprocess. Accept one JSON public packet."""
import json
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    packet = json.load(sys.stdin)
    if "review" in packet:
        from src.mykyta.strategy import propose
    elif packet.get("rule") in ("fixed","contingent"):
        from src.mykyta.exploration import propose
    elif "self_model" in packet:
        from src.mykyta.causal import propose
    elif "fee" in packet:
        from src.mykyta.hypotheses import propose
    elif "experience" in packet:
        from src.mykyta.upkeep import propose
    elif "beliefs" in packet:
        from src.mykyta.individuate import propose
    else:
        from src.mykyta.mind import propose
    print(json.dumps(propose(packet)))
