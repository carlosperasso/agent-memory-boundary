import argparse
import json
from .core import classify_memory


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify a candidate agent memory.")
    parser.add_argument("text")
    parser.add_argument("--explicit-persist", action="store_true")
    args = parser.parse_args()
    print(json.dumps(classify_memory(args.text, args.explicit_persist).to_dict(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
