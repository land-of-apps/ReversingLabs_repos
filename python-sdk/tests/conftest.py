import os

# Record outgoing HTTP while AppMap is recording, so the requests the SDK
# sends (and the headers on them) appear in the recordings.
if os.environ.get("APPMAP") == "true":
    import appmap.http  # noqa: F401
