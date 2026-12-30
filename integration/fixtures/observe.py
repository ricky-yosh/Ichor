"""Pass observations from the Python agent benchmark to its Blood tests."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_api import call


if __name__ == "__main__":
    path = Path(sys.argv[1])
    group, operation = sys.argv[2].split(".", 1)
    if group != "agent":
        raise KeyError(group)
    try:
        value = {"result": call(operation, json.loads(path.read_bytes()), path.parent)}
    except (ValueError, FileExistsError, AssertionError) as error:
        value = {"exception": type(error).__name__, "message": str(error)}
    print(json.dumps(value, allow_nan=False, separators=(",", ":")))
