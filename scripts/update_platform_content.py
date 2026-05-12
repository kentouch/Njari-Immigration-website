import os
import sys
from pathlib import Path

import django
from django.db import transaction


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ConsultancyProject.settings")
django.setup()

from njari.models import Service, Testimony


SERVICES = [
    {
        "title_fr": "Demande de parrainage ou Regroupement Familial",
        "title": "Sponsorship or Family Reunification Application",
        "description_fr": (
            "Que vous vous voudriez parrainer votre époux/épouse; vos enfants biologiques "
            "ou adoptifs; vos frères; vos parents/grands-parents; vos neveux/nièces; ou "
            "tout autre membre de famille; nous vous aidons à déterminer s’ils sont "
            "parrainables ou non, après quoi nous vous aidons à soumettre votre demande "
            "à Immigration Canada pour décision."
        ),
        "description": (
            "Whether you would like to sponsor your spouse, biological or adopted children, "
            "siblings, parents or grandparents, nephews or nieces, or another family member, "
            "we help determine whether they can be sponsored and then assist with submitting "
            "your application to Immigration Canada for a decision."
        ),
        "category": "verification",
        "icon": "people",
        "order": 1,
    },
    {
        "title_fr": "Demande de Permis d’études au Canada",
        "title": "Study Permit Application in Canada",
        "description_fr": (
            "Nous vous accompagnons de A à Z dans la réalisation de votre projet d’études "
            "au Canada, y compris, le choix du programme d’études; la demande d’admission "
            "à un Etablissement d’Enseignement Désigné (EED); la demande de la Lettre "
            "d’Acceptation de la Province (LAP); la demande du Permis d’études proprement "
            "dite et le guide pour voyager et atterrir tranquillement à l’un des aéroports "
            "internationaux du Canada.\n"
            "Bien plus, nous pouvons demander des Permis de travail pour les époux/épouses "
            "des étudiants internationaux au Canada; les permis d’études ou Visas de "
            "visiteur pour les enfants des étudiants internationaux.\n"
            "Ainsi, toute la famille se retrouve au Canada dans un délais plus ou moins "
            "raisonnable."
        ),
        "description": (
            "We support your study project in Canada from A to Z, including program choice, "
            "admission to a Designated Learning Institution, the Provincial Attestation "
            "Letter process, the study permit application itself, and guidance for travelling "
            "and landing calmly at one of Canada’s international airports. We can also apply "
            "for work permits for spouses of international students, and study permits or "
            "visitor visas for their children so the whole family can reunite in Canada within "
            "a reasonable timeframe."
        ),
        "category": "planning",
        "icon": "mortarboard",
        "order": 2,
    },
    {
        "title_fr": "Demande de Visa de Visiteur",
        "title": "Visitor Visa Application",
        "description_fr": (
            "Vous vous demandez comment obtenir un Visa canadien pour faire du tourisme au "
            "Canada ; rendre visite à vos membres de familles; participer à une formation "
            "ou conférence internationale au Canada ou à une réunion de partenaires "
            "d’affaires dans le cadre de votre commerce; le cabinet NJARI Immigration Inc. "
            "vous assiste et vous représente dans toutes vos démarches d’obtention du Visa "
            "de Visiteur."
        ),
        "description": (
            "If you are wondering how to obtain a Canadian visa for tourism, visiting family, "
            "attending training or an international conference in Canada, or joining a business "
            "partner meeting, NJARI Immigration Inc. assists and represents you throughout the "
            "visitor visa process."
        ),
        "category": "verification",
        "icon": "airplane",
        "order": 3,
    },
    {
        "title_fr": "Demande d’asile au Canada",
        "title": "Refugee Claim in Canada",
        "description_fr": (
            "Que vous arriviez au point d’entrée du Canada (aéroport, Port, frontière "
            "terrestre, etc.) ou que vous soyez déjà à l’intérieur du Canada, mais que vous "
            "êtes dans le besoin, le cabinet NJARI IMMIGRATION Inc. vous assiste et vous "
            "représente dans vos démarches de demande d’asile devant la Commission de "
            "l’Immigration et du Statut de Réfugié (CISR).\n"
            "Note : La CISR est un tribunal administratif fédéral qui statue sur toutes les "
            "demandes d’asile faites au Canada. Il est très recommandé de ne pas soumettre "
            "une demande d’asile sans l’assistance d’un avocat en immigration ou d’un "
            "Consultant en immigration.\n"
            "La moindre erreur que vous pouvez commettre au début de la procédure peut "
            "anéantir tout votre désir d’être protégé par le gouvernement du Canada contre "
            "votre persécuteur."
        ),
        "description": (
            "Whether you arrive at a Canadian port of entry or are already inside Canada and "
            "need protection, NJARI IMMIGRATION Inc. assists and represents you before the "
            "Immigration and Refugee Board of Canada. The IRB is the federal administrative "
            "tribunal that decides refugee claims made in Canada. It is strongly recommended "
            "not to submit a refugee claim without help from an immigration lawyer or "
            "immigration consultant, because an early procedural mistake can seriously damage "
            "your request for protection from the Government of Canada."
        ),
        "category": "verification",
        "icon": "shield-check",
        "order": 4,
    },
    {
        "title_fr": "Demande de Résidence permanente",
        "title": "Permanent Residence Application",
        "description_fr": (
            "Que vous soyez déjà au Canada sur un statut temporaire (réfugié, étudiant, ou "
            "travailleur) ou que vous soyez encore a l’étranger, le cabinet NJARI "
            "IMMIGRATION Inc. vous représente dans votre processus de demande de Résidence "
            "Permanente au Canada via divers programmes d’immigration si vous répondez aux "
            "critères d’admissibilité."
        ),
        "description": (
            "Whether you are already in Canada with temporary status as a refugee, student, "
            "or worker, or still abroad, NJARI IMMIGRATION Inc. represents you in your "
            "permanent residence process through different immigration programs if you meet "
            "the eligibility criteria."
        ),
        "category": "planning",
        "icon": "house-door",
        "order": 5,
    },
    {
        "title_fr": "Demande de la Citoyenneté canadienne",
        "title": "Canadian Citizenship Application",
        "description_fr": (
            "En plus d’évaluer si vous remplissez les critères d’éligibilité, le cabinet "
            "NJARI IMMIGRATION Inc. vous assiste dans vos démarches de l’obtention la "
            "citoyenneté canadienne."
        ),
        "description": (
            "In addition to assessing whether you meet the eligibility criteria, NJARI "
            "IMMIGRATION Inc. assists you throughout the process of obtaining Canadian "
            "citizenship."
        ),
        "category": "settlement",
        "icon": "patch-check",
        "order": 6,
    },
]


TESTIMONIES = [
    {
        "author_name": "Claudine N.",
        "author_role": "Family sponsorship client",
        "author_role_fr": "Cliente en parrainage familial",
        "message": (
            "The team explained every step clearly and helped us submit a complete family "
            "reunification file with confidence."
        ),
        "message_fr": (
            "L’équipe nous a expliqué chaque étape clairement et nous a aidés à soumettre "
            "un dossier de regroupement familial complet avec confiance."
        ),
        "rating": 5,
    },
    {
        "author_name": "Patrick M.",
        "author_role": "Study permit client",
        "author_role_fr": "Client permis d’études",
        "message": (
            "Njari Immigration guided my school admission, study permit application, and "
            "travel preparation with real professionalism."
        ),
        "message_fr": (
            "Njari Immigration m’a guidé pour l’admission, la demande de permis d’études "
            "et la préparation du voyage avec beaucoup de professionnalisme."
        ),
        "rating": 5,
    },
]


@transaction.atomic
def update_services():
    keep_ids = []
    for item in SERVICES:
        service, _ = Service.objects.update_or_create(
            order=item["order"],
            defaults={**item, "is_active": True},
        )
        keep_ids.append(service.pk)
    Service.objects.exclude(pk__in=keep_ids).update(is_active=False)


@transaction.atomic
def update_testimonies():
    for item in TESTIMONIES:
        Testimony.objects.update_or_create(
            author_name=item["author_name"],
            defaults={**item, "is_featured": True},
        )


def main():
    update_services()
    update_testimonies()
    print(f"Updated {len(SERVICES)} services and {len(TESTIMONIES)} testimonies.")


if __name__ == "__main__":
    main()
