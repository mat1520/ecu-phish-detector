import argparse
import sys
from .model import predict


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ecu-phish")
    sub = parser.add_subparsers(dest="command", required=True)

    classify = sub.add_parser("classify", help="Classify a URL as phishing or legit")
    classify.add_argument("url", help="URL to classify")

    args = parser.parse_args(argv or sys.argv[1:])

    if args.command == "classify":
        result = predict(args.url)
        verdict = "PHISHING" if result["phishing"] else "LEGIT"
        print(f"{verdict}  ({result['confidence']:.1%} confidence)")
        sys.exit(1 if result["phishing"] else 0)


if __name__ == "__main__":
    main()
