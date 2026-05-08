import sys, json
from agent import answer

def main():
    if len(sys.argv) < 2:
        print("Usage: python cli.py \"Your question here\"")
        sys.exit(1)
    q = sys.argv[1]
    result = answer(q)
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
