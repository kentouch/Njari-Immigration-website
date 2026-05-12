import os
import sys
import zipfile
from pathlib import Path

import django

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ConsultancyProject.settings")
django.setup()

from django.conf import settings
from njari.models import TeamMember


DOCX_PATH = PROJECT_ROOT / "Njari_consultancy_data.docx"
STATIC_BRANDING_DIR = PROJECT_ROOT / "static" / "branding"
MEDIA_TEAM_DIR = Path(settings.MEDIA_ROOT) / "team"


IMAGE_MAP = {
    "word/media/image1.png": ("static", "branding", "njari-logo.png"),
    "word/media/image3.png": ("media", "team", "jean_njari.png"),
    "word/media/image4.jpeg": ("media", "team", "edouard_ntirenganya.jpeg"),
    "word/media/image5.jpg": ("media", "team", "denise_dushimirimana.jpg"),
}


def extract_files() -> None:
    STATIC_BRANDING_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA_TEAM_DIR.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(DOCX_PATH) as archive:
        for src, target in IMAGE_MAP.items():
            data = archive.read(src)
            scope, folder, filename = target
            if scope == "static":
                out_path = PROJECT_ROOT / "static" / folder / filename
            else:
                out_path = Path(settings.MEDIA_ROOT) / folder / filename
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(data)


def assign_team_images() -> None:
    mappings = {
        "Jean Njari": "team/jean_njari.png",
        "Edouard Ntirenganya": "team/edouard_ntirenganya.jpeg",
        "Denise Dushimirimana": "team/denise_dushimirimana.jpg",
    }
    updated = 0
    for name, image_path in mappings.items():
        member = TeamMember.objects.filter(name__iexact=name).first()
        if not member:
            continue
        member.photo = image_path
        member.save(update_fields=["photo"])
        updated += 1
    print(f"Assigned photos to {updated} team members.")


if __name__ == "__main__":
    extract_files()
    assign_team_images()
    print("Extracted document assets to static/media.")
