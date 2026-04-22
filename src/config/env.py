import os
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent.parent


envParser = environ.Env(
    NODE_ENV=(str, "development"),
    DEBUG=(bool, True),
    PORT=(int, 8000),
    HOST=(str, "127.0.0.1"),
    ALLOWED_HOSTS=(list, ["127.0.0.1", "localhost"]),
    CORS_ORIGIN=(list, []),
    DATABASE_URL=(str, ""),
    SECRET_KEY=(str, ""),
)

environ.Env.read_env(os.path.join(BASE_DIR, ".env"))


class Env:
    NODE_ENV = envParser("NODE_ENV")
    DEBUG = envParser("DEBUG")
    PORT = envParser("PORT")
    HOST = envParser("HOST")
    ALLOWED_HOSTS = envParser("ALLOWED_HOSTS")
    CORS_ORIGIN = envParser.list("CORS_ORIGIN", default=[])
    DATABASE_URL = envParser.db_url("DATABASE_URL")
    SECRET_KEY = envParser.str("SECRET_KEY")

    if NODE_ENV not in ["production", "development", "test"]:
        raise EnvironmentError(  # noqa: UP024
            "NODE_ENV: Specify a valid NODE_ENV, must be production, development or test"
        )

    if DEBUG and NODE_ENV == "production":
        raise EnvironmentError("DEBUG: Debugging should be disabled in production.")  # noqa: UP024

    if len(SECRET_KEY) < 32:
        raise EnvironmentError(  # noqa: UP024
            "SECRET_KEY: The secret key must have at least 32 characters."
        )


env = Env()
