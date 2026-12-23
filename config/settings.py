import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
# override=True: values in .env win over variables already set in the environment.
load_dotenv(BASE_DIR / ".env", override=True)

# Test settings only. Harden these before running it for real.
SECRET_KEY = "local-dev-only-key"
DEBUG = os.getenv("DEBUG", "1") == "1"
ALLOWED_HOSTS = ["127.0.0.1", "localhost", ".elasticbeanstalk.com"]

ROOT_URLCONF = "config.urls"
MIDDLEWARE = ["django.middleware.csrf.CsrfViewMiddleware"]
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
    }
]

AWS_REGION = os.getenv("AWS_REGION", "eu-central-1")
AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME", "")
# The access keys are read from the environment by boto3 itself.
