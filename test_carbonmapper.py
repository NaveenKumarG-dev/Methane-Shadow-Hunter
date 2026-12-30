"""The credentialed smoke test is suspended during Phase 1.

Importing this module must never load credentials, perform I/O or exit discovery.
"""

if __name__ == "__main__":
    raise SystemExit("Live catalog verification is suspended during the evidence hold.")
