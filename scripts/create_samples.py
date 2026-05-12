import os
from urllib.request import urlretrieve

from njari.models import TeamMember, Testimony
from django.conf import settings

media_root = settings.MEDIA_ROOT
os.makedirs(os.path.join(media_root, 'team'), exist_ok=True)
os.makedirs(os.path.join(media_root, 'testimonials'), exist_ok=True)

# Sample team members
team = [
    {
        'name': 'Amina Traore',
        'role': 'Senior Immigration Consultant',
        'bio': 'Over 8 years helping professionals navigate Canadian immigration.',
        'photo_url': 'https://images.unsplash.com/photo-1544005313-94ddf0286df2?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=60'
    },
    {
        'name': 'Jean-Luc Mbaye',
        'role': 'Case Manager',
        'bio': 'Experienced in documentation and client follow-ups.',
        'photo_url': 'https://images.unsplash.com/photo-1545996124-1f5a9b1f3c6f?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=60'
    }
]

for member in team:
    filename = os.path.join(media_root, 'team', member['name'].replace(' ', '_') + '.jpg')
    try:
        urlretrieve(member['photo_url'], filename)
    except Exception:
        filename = ''
    TeamMember.objects.create(
        name=member['name'],
        role=member['role'],
        bio=member['bio'],
        photo=('team/' + os.path.basename(filename)) if filename else None,
        is_active=True
    )

# Sample testimonies
testim = [
    {
        'author_name': 'Maria Gomez',
        'author_role': 'Software Engineer',
        'message': 'Njari helped me secure my work permit quickly and professionally. Highly recommended!',
        'rating': 5,
        'photo_url': 'https://images.unsplash.com/photo-1547425260-76bcadfb4f2c?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=60'
    },
    {
        'author_name': 'Oumar Diop',
        'author_role': 'Student',
        'message': 'Excellent guidance through the study permit process.',
        'rating': 4,
        'photo_url': 'https://images.unsplash.com/photo-1546539787-2ea7e5c8d6a6?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=60'
    }
]

for t in testim:
    filename = os.path.join(media_root, 'testimonials', t['author_name'].replace(' ', '_') + '.jpg')
    try:
        urlretrieve(t['photo_url'], filename)
    except Exception:
        filename = ''
    Testimony.objects.create(
        author_name=t['author_name'],
        author_role=t['author_role'],
        message=t['message'],
        rating=t['rating'],
        photo=('testimonials/' + os.path.basename(filename)) if filename else None,
        is_featured=True
    )

print('Sample team and testimonies created.')
