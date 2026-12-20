from django.shortcuts import render, redirect
from .models import Expert, ScientificProject, MuseumExhibit, HomePage, Contact, PricingSettings


def home(request):

    home = HomePage.objects.first()

    experts = Expert.objects.filter(show_on_main=True)

    projects = ScientificProject.objects.all()[:5]

    exhibits = MuseumExhibit.objects.all()[:6]

    return render(request, 'home.html', {
        'home': home,
        'experts': experts,
        'projects': projects,
        'exhibits': exhibits,
    })


def about_page(request):
    return render(request, 'about.html', {
        'home': HomePage.objects.first(),
        'experts': Expert.objects.filter(show_on_main=True),
    })


def science_page(request):
    return render(request, 'science.html', {
        'projects': ScientificProject.objects.all(),
        'exhibits': MuseumExhibit.objects.all(),
    })


def login_page(request):
    return render(request, 'login.html')


def register_page(request):
    return render(request, 'register.html')


def profile_page(request):
    return render(request, 'profile.html')


def contacts_page(request):
    return render(request, 'contacts.html', {'contact': Contact.objects.first()})

def map_page(request):
    return redirect('/applications/create/')

def application_create_page(request):
    return render(
        request,
        'application_create.html',
        {'pricing': PricingSettings.objects.first()}
    )
