import os
from dotenv import load_dotenv
load_dotenv()

APP_PORT   = int(os.getenv("APP_PORT", "8000"))
EMBED_DIM  = int(os.getenv("EMBED_DIM", "384"))
TOP_K      = int(os.getenv("TOP_K", "12"))
FRONT_CARDS= int(os.getenv("FRONT_CARDS", "3"))
EPSILON    = float(os.getenv("EPSILON", "0.15"))

# NEW
USE_QDRANT_CLOUD = os.getenv("USE_QDRANT_CLOUD", "false").lower()=="true"
QDRANT_URL  = os.getenv("QDRANT_URL", "")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "")
