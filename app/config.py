import os

INSTANCE_NAME = os.getenv("INSTANCE_NAME", "api-unknown")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/ecommerce"
)