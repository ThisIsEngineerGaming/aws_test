import mimetypes

import boto3
from boto3.exceptions import Boto3Error
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render

AWS_ERRORS = (Boto3Error, BotoCoreError, ClientError)


def s3_client():
    return boto3.client(
        "s3",
        region_name=settings.AWS_REGION,
        endpoint_url=f"https://s3.{settings.AWS_REGION}.amazonaws.com",
        config=Config(signature_version="s3v4"),
    )


def index(request):
    """Upload files (POST) and list what is in the bucket."""
    files = []
    error = None

    if not settings.AWS_BUCKET_NAME:
        error = "Set AWS_BUCKET_NAME in the .env file, then restart the server."
        return render(request, "index.html", {"files": files, "error": error})

    try:
        s3 = s3_client()

        if request.method == "POST":
            for file in request.FILES.getlist("files"):
                content_type = mimetypes.guess_type(file.name)[0]
                s3.upload_fileobj(
                    file,
                    settings.AWS_BUCKET_NAME,
                    file.name,
                    ExtraArgs={"ContentType": content_type or "application/octet-stream"},
                )
            # Redirect so that refreshing the page does not upload again.
            return redirect("index")

        pages = s3.get_paginator("list_objects_v2").paginate(Bucket=settings.AWS_BUCKET_NAME)
        files = [item["Key"] for page in pages for item in page.get("Contents", [])]
    except AWS_ERRORS as exc:
        error = str(exc)

    return render(request, "index.html", {"files": files, "error": error})


def open_file(request):
    """Redirect to a temporary link, so the bucket can stay private."""
    key = request.GET.get("key")
    if not key or not settings.AWS_BUCKET_NAME:
        raise Http404("File not found")

    url = s3_client().generate_presigned_url(
        "get_object",
        Params={
            "Bucket": settings.AWS_BUCKET_NAME,
            "Key": key,
            "ResponseContentDisposition": "inline",
        },
        ExpiresIn=300,
    )
    return redirect(url)
