# config/env.py

import os

ENV = os.getenv("ENVIRONMENT", "dev")  # default to dev
DEBUG_LOGGING = ENV == "dev"
