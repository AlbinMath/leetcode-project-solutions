import json
import sys
from dataclasses import asdict

from json_parser import parse
from policy import evaluate


def main():
    for line in sys.stdin.buffer:
        try:
            text = line.decode("ascii")
        except UnicodeDecodeError:
            result = {"error": "invalid_json"}
        else:
            try:
                result = asdict(evaluate(parse(text)))
            except ValueError as error:
                result = {"error": str(error)}
        print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
