from pathlib import Path


PO_PATH = Path("locale/fr/LC_MESSAGES/django.po")


REFINEMENTS = {
    "Our Services": "Nos services",
    "Comprehensive immigration assistance tailored to your needs": "Un accompagnement complet en immigration, adapte a votre situation.",
    "Inquire Now": "Demander des renseignements",
    "Our services are coming soon.": "Nos services arrivent bientot.",
    "Our Process": "Notre methode d accompagnement",
    "Initial Consultation": "Consultation initiale",
    "We start with a thorough assessment of your immigration goals, background, and eligibility. This helps us understand your unique situation and recommend the best pathway forward.": "Nous commencons par une evaluation complete de vos objectifs, de votre profil et de votre admissibilite. Cela nous permet de vous orienter vers la meilleure voie d immigration.",
    "Profile Development": "Construction de votre profil",
    "We work with you to develop a comprehensive immigration profile. This includes reviewing your qualifications, education, work experience, and other relevant information.": "Nous construisons avec vous un profil d immigration solide en evaluant vos competences, votre formation, votre experience et les autres elements determinants de votre dossier.",
    "Document Review": "Revision documentaire",
    "We carefully review and proofread all your documents, ensuring they meet Canadian standards and immigration requirements. We provide guidance on any missing or required documents.": "Nous relisons et optimisons chaque document pour respecter les normes canadiennes et les exigences d immigration, puis nous vous guidons sur les pieces manquantes ou a renforcer.",
    "Application Planning": "Planification strategique de la demande",
    "We develop a customized action plan, highlighting critical timelines and strategic steps for your specific pathway. You'll know exactly what to expect and when.": "Nous etablissons un plan d action personnalise avec les etapes cles, les priorites et les delais critiques pour votre parcours. Vous savez quoi faire, quand et pourquoi.",
    "Settlement Assistance": "Accompagnement a l installation",
    "Once approved, we provide post-arrival support including orientation, housing assistance, and guidance on adapting to life in Canada.": "Une fois votre dossier approuve, nous vous accompagnons apres l arrivee: orientation, installation et integration a la vie au Canada.",
    "Why Choose Njari Immigration?": "Pourquoi choisir Njari Immigration ?",
    "Expert Team": "Equipe d experts",
    "Our team has years of experience in Canadian immigration law and processes.": "Notre equipe cumule plusieurs annees d experience en droit et procedures d immigration canadienne.",
    "High Success Rate": "Excellent taux de reussite",
    "We pride ourselves on our excellent track record of successful applications.": "Nous sommes fiers de notre solide historique de dossiers acceptes.",
    "24/7 Support": "Accompagnement continu",
    "We're here to support you throughout your entire immigration journey.": "Nous vous accompagnons a chaque etape de votre parcours d immigration.",
    "Confidentiality": "Confidentialite",
    "Your personal information is kept secure and confidential at all times.": "Vos informations personnelles sont traitees avec la plus grande securite et en toute confidentialite.",
    "Quick Turnaround": "Traitement rapide",
    "We work efficiently to get your application processed as quickly as possible.": "Nous travaillons avec rigueur et efficacite pour accelerer le traitement de votre dossier.",
    "Clear Communication": "Communication claire",
    "We keep you informed every step of the way with regular updates.": "Vous recevez des mises a jour regulieres et une communication claire du debut a la fin.",
    "Ready to Explore Our Services?": "Pret a decouvrir nos services ?",
    "Let's schedule your consultation and start your journey to Canada": "Planifions votre consultation et lancons votre projet vers le Canada.",
    "Book Your Consultation": "Reserver votre consultation",
}


def escape_po(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def main() -> None:
    lines = PO_PATH.read_text(encoding="utf-8").splitlines()
    output = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if line.startswith('msgid "') and line.endswith('"'):
            msgid = line[7:-1]
            output.append(line)
            index += 1
            if index < len(lines) and lines[index].startswith('msgstr "') and lines[index].endswith('"'):
                if msgid in REFINEMENTS:
                    output.append(f'msgstr "{escape_po(REFINEMENTS[msgid])}"')
                else:
                    output.append(lines[index])
                index += 1
                continue
            continue

        output.append(line)
        index += 1

    PO_PATH.write_text("\n".join(output) + "\n", encoding="utf-8")
    print("Refined Services-page French copy in", PO_PATH)


if __name__ == "__main__":
    main()
