import os
import sys
from pathlib import Path

import django
from django.db import transaction

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ConsultancyProject.settings")
django.setup()

from njari.models import Service


CATEGORY_FR_TITLES = {
    "verification": "Verification de profil",
    "proofreading": "Relecture de documents",
    "planning": "Planification strategique de dossier",
    "settlement": "Accompagnement a l installation",
}

CATEGORY_FR_DESCRIPTIONS = {
    "verification": (
        "Nous evaluons votre profil en profondeur pour identifier les options "
        "d immigration les plus realistes et les plus avantageuses pour vous."
    ),
    "proofreading": (
        "Nous relisons et optimisons vos documents pour garantir un dossier "
        "clair, coherent et conforme aux exigences canadiennes."
    ),
    "planning": (
        "Nous construisons un plan d action personnalise avec les etapes "
        "prioritaires, les delais cibles et les documents a preparer."
    ),
    "settlement": (
        "Nous vous accompagnons avant et apres l arrivee pour faciliter votre "
        "integration au Canada en toute confiance."
    ),
}


@transaction.atomic
def run():
    updated = 0
    for service in Service.objects.all():
        changed = False

        if not service.title_fr:
            service.title_fr = CATEGORY_FR_TITLES.get(service.category, service.title)
            changed = True

        if not service.description_fr:
            service.description_fr = CATEGORY_FR_DESCRIPTIONS.get(
                service.category,
                service.description,
            )
            changed = True

        if changed:
            service.save(update_fields=["title_fr", "description_fr"])
            updated += 1

    print(f"Updated {updated} service records with French content.")


if __name__ == "__main__":
    run()
