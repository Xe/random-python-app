import os
from datetime import datetime, timezone
from pathlib import Path

import boto3
import uuid_utils
from dotenv import load_dotenv
from fasthtml.common import *

load_dotenv()

BUCKET = os.environ["TIGRIS_BUCKET"]
PRESIGN_TTL = int(os.environ.get("TIGRIS_PRESIGN_TTL", "3600"))
ALLOWED_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp", "image/avif", "image/svg+xml"}
EXT_BY_TYPE = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/gif": ".gif",
    "image/webp": ".webp",
    "image/avif": ".avif",
    "image/svg+xml": ".svg",
}

s3 = boto3.client("s3")

db = database("data.db")
images = db.t.images
if images not in db.t:
    images.create(
        id=str,
        key=str,
        original_filename=str,
        content_type=str,
        size=int,
        uploaded_at=str,
        pk="id",
    )
Image = images.dataclass()

app, rt = fast_app()


def thumb(img):
    return A(
        Img(
            src=f"/raw/{img.id}",
            alt=img.original_filename,
            style="width:100%;height:200px;object-fit:cover;border-radius:6px;",
        ),
        href=f"/i/{img.id}",
        style="text-decoration:none;",
    )


@rt
def index():
    recent = images(order_by="uploaded_at desc", limit=24)
    gallery = (
        Div(
            *[thumb(i) for i in recent],
            style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:1rem;",
        )
        if recent
        else P(I("No uploads yet."))
    )
    return Titled(
        "Imgur Clone",
        Form(
            Input(type="file", name="file", accept="image/*", required=True),
            Button("Upload", type="submit"),
            action="/upload",
            method="post",
            enctype="multipart/form-data",
        ),
        H2("Recent uploads"),
        gallery,
    )


@rt("/upload", methods=["POST"])
async def upload(file: UploadFile):
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_TYPES:
        return Titled(
            "Upload rejected",
            P(f"Unsupported content type: {content_type or 'unknown'}"),
            P(A("Back", href="/")),
        )

    data = await file.read()
    img_id = str(uuid_utils.uuid7())
    ext = EXT_BY_TYPE.get(content_type) or Path(file.filename or "").suffix.lower() or ""
    key = f"{img_id}{ext}"

    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=data,
        ContentType=content_type,
    )
    images.insert(
        Image(
            id=img_id,
            key=key,
            original_filename=file.filename or "",
            content_type=content_type,
            size=len(data),
            uploaded_at=datetime.now(timezone.utc).isoformat(),
        )
    )
    return RedirectResponse(f"/i/{img_id}", status_code=303)


@rt("/i/{img_id}")
def view(img_id: str):
    try:
        img = images[img_id]
    except NotFoundError:
        return Titled("Not found", P("No such image."), P(A("Back", href="/")))
    return Titled(
        img.original_filename or img.id,
        Img(
            src=f"/raw/{img.id}",
            alt=img.original_filename,
            style="max-width:100%;height:auto;",
        ),
        Dl(
            Dt("Filename"), Dd(img.original_filename or "(none)"),
            Dt("Type"), Dd(img.content_type),
            Dt("Size"), Dd(f"{img.size} bytes"),
            Dt("Uploaded"), Dd(img.uploaded_at),
            Dt("Direct"), Dd(A(f"/raw/{img.id}", href=f"/raw/{img.id}")),
        ),
        P(A("← Back", href="/")),
    )


@rt("/raw/{img_id}")
def raw(img_id: str):
    try:
        img = images[img_id]
    except NotFoundError:
        return Response("Not found", status_code=404)
    url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": BUCKET, "Key": img.key},
        ExpiresIn=PRESIGN_TTL,
    )
    return RedirectResponse(url, status_code=302)


serve()
