"""Read-only official symptom alias (ADR-0034)."""
import sys

sys.dont_write_bytecode = True
if sys.version_info < (3, 11):
    print("Python 3.11 or newer is required.", file=sys.stderr)
    sys.exit(5)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stderr.reconfigure(encoding="utf-8")
    from local_kb.reader import main

    sys.exit(main(debug=True))
