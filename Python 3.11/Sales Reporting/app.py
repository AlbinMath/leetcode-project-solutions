import os
from support import Context, server

if __name__ == "__main__":
    context = Context(os.environ.get("SERVICE_DATA", "data"))
    context.initialize()
    server(context, int(os.environ.get("PORT", "8000"))).serve_forever()
