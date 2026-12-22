import platform
import sys
from datetime import datetime, timezone

print("git connection smoke test ok")
print("utc:", datetime.now(timezone.utc).isoformat())
print("python:", sys.version.split()[0])
print("platform:", platform.platform())
