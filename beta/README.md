# Nachik Python review beta

From the repository root with Python 3.11 or newer, run
`python beta/server.py` and open http://127.0.0.1:8765 in your browser.
Stop with Ctrl+C. No account, model download or dependencies are needed.

Try the preloaded example. The original creates a new list when the caller
passes an empty list. The proposed change preserves that list. Check the
intended behavior before copying a diff. Some functions rely on that fallback.

This local demo uses the published pilot's fixed rule for simple Python
functions. It does not train, save snippets or apply edits. Only selected
single-line expressions are supported. Use it on trusted snippets locally.
The local HTTP service is intended for a single user on loopback.

POST /api/review accepts a JSON object containing a source string and returns
a patch string. An empty patch means no matching suggestion. Invalid input
returns an error. No hosted API or credentials are required.
