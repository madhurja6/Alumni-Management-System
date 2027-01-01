from django.contrib.auth import login
from django.shortcuts import redirect, render
from profiles.models import AlumniProfile
from .forms import AlumniRegistrationForm


def register(request):
    if request.method == 'POST':
        form = AlumniRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            if not user.is_staff and not user.is_superuser:
                AlumniProfile.objects.get_or_create(
                    user=user,
                    defaults={'full_name': user.username, 'department': 'Other'}
                )
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('directory_search')
    else:
        form = AlumniRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def home(request):
    # Only count real alumni (exclude staff / superusers)
    alumni_qs = AlumniProfile.objects.filter(
        user__is_staff=False,
        user__is_superuser=False,
    )

    total_alumni = alumni_qs.count()
    total_departments = alumni_qs.values('department').distinct().count()
    total_orgs = alumni_qs.exclude(
        organization_name=''
    ).values('organization_name').distinct().count()
    total_exams = alumni_qs.exclude(
        exam_qualified=''
    ).exclude(exam_qualified='None').count()

    # 6 Categories (including Other)
    CATEGORY_CARDS = [
        {
            'key': 'Science',
            'name': 'Science',
            'icon': 'bi-lightbulb',
            'desc': 'Physical, Life, Earth & Applied Sciences',
            'subjects': 'Physics, Chemistry, Botany, Zoology, Mathematics, Microbiology, Tea Science',
        },
        {
            'key': 'Humanities',
            'name': 'Humanities & Arts',
            'icon': 'bi-palette',
            'desc': 'Languages, Social Sciences, Law & Culture',
            'subjects': 'English, Bengali, History, Education, Political Science, Law, Sociology, Mass Comm.',
        },
        {
            'key': 'Commerce',
            'name': 'Commerce & Management',
            'icon': 'bi-graph-up-arrow',
            'desc': 'Commerce, Economics & Management Studies',
            'subjects': 'Commerce, Management, Economics',
        },
        {
            'key': 'Computing',
            'name': 'Computing & IT',
            'icon': 'bi-cpu',
            'desc': 'Computer Science & Bioinformatics',
            'subjects': 'Computer Science & Tech., Bioinformatics',
        },
        {
            'key': 'Rural Development',
            'name': 'Rural Development & Anthropology',
            'icon': 'bi-tree',
            'desc': 'Rural Development & Anthropological Studies',
            'subjects': 'Rural Development, Anthropology',
        },
        {
            'key': 'Other',
            'name': 'Other & General Departments',
            'icon': 'bi-building',
            'desc': 'Other departments, centres & general streams',
            'subjects': 'Other departments, centres, and unspecified streams',
        },
    ]

    # Count alumni per category using only non-admin profiles
    category_counts = {}
    for p in alumni_qs.only('department'):
        cat = p.department_category or 'Other'
        category_counts[cat] = category_counts.get(cat, 0) + 1

    for card in CATEGORY_CARDS:
        card['count'] = category_counts.get(card['key'], 0)

    recent_alumni = alumni_qs.select_related('user').order_by('-id')[:4]

    context = {
        'total_alumni': total_alumni,
        'total_departments': total_departments,
        'total_orgs': total_orgs,
        'total_exams': total_exams,
        'categories': CATEGORY_CARDS,
        'recent_alumni': recent_alumni,
    }
    return render(request, 'home.html', context)