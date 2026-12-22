"""Export the shared schemas at build time without starting a web server."""

import json

from fastapi.openapi.utils import get_openapi

from postal_hub.host import router

if __name__ == "__main__":
    contract = get_openapi(
        title="Postal demo hub", version="0.1.0", routes=router.routes
    )
    print(json.dumps(contract))
