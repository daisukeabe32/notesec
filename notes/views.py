from django.shortcuts import render, redirect
from django.db.models import Q
from .models import Note
from django.http import Http404

from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required


def home(request):
    notes = Note.objects.filter(Q(is_public=True) | Q(owner=request.user.id))
    return render(request, 'notes/home.html', {'notes': notes})


def detail(request, note_id):
    note = Note.objects.get(pk=note_id)
    
    # FIX (A5 Broken Access Control): show only if the note is publiv or its owner is the current user
    # if not (note.is_public or note.owner == request.user):
    #     raise Http404
    
    return render(request, 'notes/detail.html', {'note': note})


def search(request):
    q = request.GET.get('q', '')
    # FLAW (A1 Injection): q is inserted straight into the SQL, so SQL can be injected
    notes = Note.objects.raw("SELECT * FROM notes_note WHERE title LIKE '%" + q + "%'")
    
    # FIX (A1 Injection) - replace FLAW with this: make it a parameter so q is treated as data, not SQL
    # notes = Note.objects.raw("SELECT * FROM notes_note WHERE title LIKE %s", ['%' + q + '%'])
    
    return render(request, 'notes/home.html', {'notes': notes})


def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def create(request):
    if request.method == 'POST':
        Note.objects.create(
            owner=request.user,
            title=request.POST.get('title', ''),
            body=request.POST.get('body', ''),
            is_public=('is_public' in request.POST),
        )
        return redirect('home')
    return render(request, 'notes/create.html')