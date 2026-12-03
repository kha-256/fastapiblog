import uuid                        
from io import BytesIO            
from pathlib import Path           
from PIL import Image, ImageOps

PROFILE_PICS_DIR = Path("media/profile_pics")



## Process Image Function
def process_profile_image(content: bytes) -> str:
    with Image.open(BytesIO(content)) as original:    #receiving bytes of original image
        img = ImageOps.exif_transpose(original)       # fix orientation issue

        img = ImageOps.fit(img, (300, 300), method=Image.Resampling.LANCZOS)  # resize image

        if img.mode in ("RGBA", "LA", "P"):   # convert image in rgb
            img = img.convert("RGB")

        filename = f"{uuid.uuid4().hex}.jpg" # create our file a new name
        filepath = PROFILE_PICS_DIR / filename   # give new file a path

        PROFILE_PICS_DIR.mkdir(parents=True, exist_ok=True)   # create directories

        img.save(filepath, "JPEG", quality=85, optimize=True)

    return filename





## Delete Profile Image Function
def delete_profile_image(filename: str | None) -> None:
    if filename is None:
        return

    filepath = PROFILE_PICS_DIR / filename
    if filepath.exists():
        filepath.unlink()