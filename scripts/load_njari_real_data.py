import os
import sys
from pathlib import Path

import django
from django.db import transaction

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ConsultancyProject.settings")
django.setup()

from njari.models import Service, TeamMember


SERVICES = [
    {
        "category": "family",
        "title_en": "Family Sponsorship and Reunification",
        "title_fr": "Parrainage et regroupement familial",
        "description_en": (
            "We assess whether your spouse, children, parents, siblings, nephews, nieces, "
            "or other relatives may be sponsored, then prepare and submit your application "
            "to Canadian immigration authorities."
        ),
        "description_fr": (
            "Que vous souhaitiez parrainer votre epoux/epouse, vos enfants, vos parents, "
            "vos freres, vos neveux/nieces ou un autre membre de votre famille, nous evaluons "
            "leur admissibilite et preparons votre demande pour Immigration Canada."
        ),
        "icon": "people",
        "order": 1,
    },
    {
        "category": "planning",
        "title_en": "Study Permit in Canada",
        "title_fr": "Permis d etudes au Canada",
        "description_en": (
            "From A to Z support for your study project: program selection, admission to a "
            "Designated Learning Institution, provincial acceptance steps, study permit filing, "
            "and practical pre-arrival guidance."
        ),
        "description_fr": (
            "Nous vous accompagnons de A a Z pour votre projet d etudes: choix du programme, "
            "admission a un etablissement designe, demarches provinciales, demande de permis "
            "d etudes et preparation du voyage."
        ),
        "icon": "mortarboard",
        "order": 2,
    },
    {
        "category": "verification",
        "title_en": "Visitor Visa Application",
        "title_fr": "Demande de visa de visiteur",
        "description_en": (
            "For tourism, family visits, conferences, or business meetings in Canada, we guide "
            "you through eligibility review, document strategy, and complete representation "
            "throughout the visitor visa process."
        ),
        "description_fr": (
            "Pour le tourisme, les visites familiales, les conferences ou les reunions d affaires, "
            "nous vous assistons et vous representons dans toutes les etapes de la demande de "
            "visa de visiteur."
        ),
        "icon": "airplane",
        "order": 3,
    },
    {
        "category": "verification",
        "title_en": "Refugee Claim Support",
        "title_fr": "Demande d asile au Canada",
        "description_en": (
            "Whether at a port of entry or already inside Canada, we support and represent you "
            "before the Immigration and Refugee Board with a structured, risk-aware case strategy."
        ),
        "description_fr": (
            "Que vous arriviez a un point d entree ou soyez deja au Canada, nous vous assistons "
            "et vous representons dans votre demande d asile devant la CISR, avec une strategie "
            "solide des le debut de la procedure."
        ),
        "icon": "shield-check",
        "order": 4,
    },
    {
        "category": "planning",
        "title_en": "Permanent Residence Pathways",
        "title_fr": "Demande de residence permanente",
        "description_en": (
            "If you are in Canada on temporary status or applying from abroad, we identify the "
            "best permanent residence programs for your profile and manage the full application lifecycle."
        ),
        "description_fr": (
            "Que vous soyez au Canada avec un statut temporaire ou a l etranger, nous evaluons "
            "les programmes adaptes a votre profil et vous representons dans votre processus de "
            "residence permanente."
        ),
        "icon": "house-door",
        "order": 5,
    },
    {
        "category": "settlement",
        "title_en": "Canadian Citizenship Application",
        "title_fr": "Demande de citoyennete canadienne",
        "description_en": (
            "We verify your eligibility, prepare your file, and guide you through each step of the "
            "citizenship process with clear timelines and practical support."
        ),
        "description_fr": (
            "Nous verifions votre eligibilite, preparons votre dossier et vous accompagnons a "
            "chaque etape de votre demande de citoyennete canadienne."
        ),
        "icon": "patch-check",
        "order": 6,
    },
]


TEAM = [
    {
        "name": "Jean Njari",
        "role_en": "Regulated Canadian Immigration Consultant (RCIC-CISR) - Founder and Managing Director",
        "role_fr": "Consultant reglemente en immigration canadienne (CRIC-CISR) - Fondateur et Directeur General",
        "bio_en": (
            "Member of the College of Immigration and Citizenship Consultants (R731293). "
            "LL.M. in Migration and Refugee Law and advanced specialization in Canadian immigration and citizenship law."
        ),
        "bio_fr": (
            "Membre du College des Consultants en immigration et citoyennete (R731293). "
            "Titulaire d une maitrise en droit des migrations et des refugies et specialise "
            "en droit canadien de l immigration et de la citoyennete."
        ),
        "order": 1,
    },
    {
        "name": "Edouard Ntirenganya",
        "role_en": "Administrative Assistant",
        "role_fr": "Assistant administratif",
        "bio_en": (
            "Bachelor in Organizational Management (Executive Assistance), University of Burundi. "
            "Supports client coordination and case administration in Burundi."
        ),
        "bio_fr": (
            "Baccalaureat en management des organisations, option assistanat de direction "
            "(Universite du Burundi). Assure la coordination administrative des dossiers au Burundi."
        ),
        "order": 2,
    },
    {
        "name": "Denise Dushimirimana",
        "role_en": "Accounting Secretary",
        "role_fr": "Secretaire comptable",
        "bio_en": (
            "Bachelor in Business Administration and Management, University of the Great Lakes (UGL). "
            "Oversees accounting follow-up and office operations support."
        ),
        "bio_fr": (
            "Baccalaureat en administration et gestion des affaires (UGL). "
            "Assure le suivi comptable et le support operationnel du cabinet."
        ),
        "order": 3,
    },
]


@transaction.atomic
def load_services() -> int:
    Service.objects.all().delete()
    created = 0
    category_map = {
        "family": "verification",
    }
    for item in SERVICES:
        # Reuse existing categories available in the current model.
        category = category_map.get(item["category"], item["category"])
        Service.objects.create(
            title=item["title_en"],
            title_fr=item["title_fr"],
            category=category,
            description=item["description_en"],
            description_fr=item["description_fr"],
            icon=item["icon"],
            order=item["order"],
            is_active=True,
        )
        created += 1
    return created


@transaction.atomic
def load_team() -> int:
    TeamMember.objects.all().delete()
    created = 0
    for item in TEAM:
        TeamMember.objects.create(
            name=item["name"],
            role=item["role_en"],
            role_fr=item["role_fr"],
            bio=item["bio_en"],
            bio_fr=item["bio_fr"],
            order=item["order"],
            is_active=True,
        )
        created += 1
    return created


def main() -> None:
    services_count = load_services()
    team_count = load_team()
    print(f"Loaded {services_count} services and {team_count} team members.")


if __name__ == "__main__":
    main()
