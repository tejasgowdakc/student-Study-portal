from django.shortcuts import render, redirect
from .forms import *
from django.contrib import messages
from django.views import generic
from yt_dlp import YoutubeDL
import requests
import wikipedia
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt



# Create your views here.
def home(request):
    return render(request, 'dashboard/home.html')


# ------------  Notes  Section  ------------------#
@login_required
def notes(request):
    if request.method == "POST":
        form = NotesForm(request.POST)
        if form.is_valid():
            # Save note tied to the current user
            note = Notes(
                user=request.user,
                title=form.cleaned_data['title'],
                description=form.cleaned_data['description'],
            )
            note.save()
            messages.success(request, "Note added successfully!")
            return redirect("notes")  # redirect so it reloads the list
    else:
        form = NotesForm()

    # Show only this user's notes
    notes_qs = Notes.objects.filter(user=request.user).order_by("-id")

    context = {
        "notes": notes_qs,
        "form": form,
    }
    return render(request, "dashboard/notes.html", context)


@login_required
def delete_note(request, pk=None):
    Notes.objects.get(id=pk).delete()
    return redirect("notes")


class NotesDetailView(generic.DetailView):
    model = Notes


# -------- Homework Section ------------#
@login_required
def homework(request):
    if request.method == "POST":
        form = HomeworkForm(request.POST)
        if form.is_valid():
            try:
                finish = request.POST['is_finished']
                if finished == 'on':
                    finished = True
                else:
                    finished = False
            except:
                finished = False

            homework = Homework(
                user=request.user,
                subject=request.POST['subject'],
                title=request.POST['title'],
                description=request.POST['description'],
                due=request.POST['due'],
                is_finished=finished

            )
            homework.save()
            messages.success(request, f'Homework Added From {request.user.username}!!')
    else:
        form = HomeworkForm()
    homework = Homework.objects.filter(user=request.user)
    if len(homework) == 0:
        homework_done = True
    else:
        homework_done = False
    context = {
        'homeworks': homework,
        'homework_dones': homework_done,
        'form': form,
    }
    return render(request, 'dashboard/homework.html', context)


@login_required
def update_homework(request, pk=None):
    homework = Homework.objects.get(id=pk)
    # Toggle the 'is_finished' status
    homework.is_finished = not homework.is_finished
    homework.save()
    return redirect('homework')


@login_required
def delete_homework(request, pk=None):
    Homework.objects.get(id=pk).delete()
    return redirect("homework")


# -------- YouTube Section ------------ #

from yt_dlp import YoutubeDL
from django.shortcuts import render
from .forms import DashboardForm  # Import your form
from datetime import datetime  # For formatting the published date

def format_duration(seconds):
    """Convert seconds into HH:MM:SS format."""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    seconds = seconds % 60
    if hours > 0:
        return f"{hours}h {minutes}m {seconds}s"
    else:
        return f"{minutes}m {seconds}s"

def youtube(request):
    if request.method == "POST":
        form = DashboardForm(request.POST)
        text = request.POST['text']  # Get user input for search

        ydl_opts = {'quiet': True, 'format': 'bestaudio/best'}  # Prevent unnecessary logs
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch10:{text}", download=False)['entries']  # Get top 10 results

        result_list = []
        for i in info:
            duration_seconds = i.get('duration', 0)  # Get duration in seconds
            formatted_duration = f"Duration = {format_duration(duration_seconds)}"  # Convert to HH:MM:SS

            view_count = i.get('view_count', 0)  # Get views count
            formatted_views = f"Views = {view_count:,}"  # Add commas for readability

            published_date = i.get('upload_date', '')  # Get upload date
            if published_date:
                formatted_published_date = f"Published = {datetime.strptime(published_date, '%Y%m%d').strftime('%Y-%m-%d')}"
            else:
                formatted_published_date = "Published = Unknown"

            result_dict = {
                'input': text,
                'title': i.get('title', ''),
                'duration': formatted_duration,  # Display duration properly
                'thumbnail': i.get('thumbnail', ''),
                'channel': i.get('uploader', ''),
                'link': i.get('webpage_url', ''),
                'views': formatted_views,  # Display views with "Views = "
                'published': formatted_published_date,  # Display published date in YYYY-MM-DD
            }
            result_list.append(result_dict)

        context = {'form': form, 'results': result_list}
        return render(request, 'dashboard/youtube.html', context)

    else:
        form = DashboardForm()
    return render(request, "dashboard/youtube.html", {'form': form})


# -------- To Do Section ------------ #
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Todo
from .forms import TodoForm
from django.utils import timezone

@login_required
def todo(request):
    if request.method == "POST":
        form = TodoForm(request.POST)
        if form.is_valid():
            todo = form.save(commit=False)
            todo.user = request.user
            todo.save()
            return redirect('todo')
    else:
        form = TodoForm()

    todos = Todo.objects.filter(user=request.user).order_by('due_date')

    context = {
        'form': form,
        'todos': todos,
        'today': timezone.now().date()
    }
    return render(request, 'dashboard/todo.html', context)


@login_required
def update_todo(request, pk):
    todo = Todo.objects.get(id=pk, user=request.user)
    todo.completed = True   # ✅ auto mark as done
    todo.save()
    return redirect('todo')


@login_required
def delete_todo(request, pk):
    Todo.objects.get(id=pk, user=request.user).delete()
    return redirect('todo')



# -------- BOOK Section ------------ #
def books(request):
    if request.method == "POST":
        form = DashboardForm(request.POST)
        text = request.POST['text']
        url = f"https://www.googleapis.com/books/v1/volumes?q={text}"
        r = requests.get(url)
        
        # Check if the request was successful
        if r.status_code != 200:
            print(f"Error: {r.status_code}, Response: {r.text}")
            return render(request, 'dashboard/books.html', {'form': form, 'error': 'Failed to retrieve books.'})

        answer = r.json()
        print(answer)  # Debugging: Log the API response
        result_list = []

        # Check if 'items' exists in the response
        if 'items' in answer:
            for i in range(min(10, len(answer['items']))):
                volume_info = answer['items'][i]['volumeInfo']
                result_dict = {
                    'title': volume_info.get('title'),
                    'subtitle': volume_info.get('subtitle'),
                    # 'description': volume_info.get('description'),
                    'count': volume_info.get('pageCount'),
                    'categories': volume_info.get('categories'),
                    'rating': volume_info.get('averageRating'),  # Corrected key
                    'thumbnail': volume_info.get('imageLinks', {}).get('thumbnail'),
                    'preview': volume_info.get('previewLink'),
                }
                result_list.append(result_dict)
        else:
            print("No items found in response.")
        
        context = {
            'form': form,
            'results': result_list,
            'error': 'No books found.' if not result_list else None
        }
        
        return render(request, 'dashboard/books.html', context)

    else:
        form = DashboardForm()
    
    context = {'form': form}
    return render(request, "dashboard/books.html", context)


# -------- Dictionary Section ------------ #

def dictionary(request):
    if request.method == 'POST':
        form = DashboardForm(request.POST)
        text = request.POST['text']
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{text}"
        r = requests.get(url)
        answer = r.json()
        try:
            phonetics = answer[0]['phonetics'][0]['text']
            audio = answer[0]['phonetics'][0]['audio']
            definition = answer[0]['meanings'][0]['definitions'][0]['definition']
            example = answer[0]['meanings'][0]['definitions'][0]['example']
            synonyms = answer[0]['meanings'][0]['definitions'][0]['synonyms']
            context = {
                'form': form,
                'input': text,
                'phonetics': phonetics,
                'audio': audio,
                'definition': definition,
                'example': example,
                'synonyms': synonyms
            }
        except:
            context = {
                'form': form,
                'input': ''
            }
        return render(request, "dashboard/dictionary.html", context)
    else:
        form = DashboardForm()
        context = {'form': form}
    return render(request, "dashboard/dictionary.html", context)


# -------- Wikipedia Section ------------ #

import wikipedia

def wiki(request):
    form = DashboardForm(request.POST or None)  # Create form once

    if request.method == "POST" and form.is_valid():
        text = request.POST['text']
        try:
            search = wikipedia.page(text)
            context = {
                'form': form,
                'title': search.title,
                'link': search.url,
                'details': search.summary
            }
        except wikipedia.exceptions.DisambiguationError as e:
            context = {
                'form': form,
                'error': f"Ambiguous search term. Please be more specific. Options: {', '.join(e.options)}"
            }
        except wikipedia.exceptions.PageError:
            context = {
                'form': form,
                'error': "No Wikipedia page found for your search term."
            }
        except wikipedia.exceptions.HTTPTimeoutError:
            context = {
                'form': form,
                'error': "Request timed out. Please try again later."
            }
        except Exception as e:
            context = {
                'form': form,
                'error': f"An error occurred: {str(e)}"
            }
    else:
        context = {'form': form}

    return render(request, "dashboard/wiki.html", context)

# -------- Conversion Section ------------ #

from django.shortcuts import render
from .forms import ConversionForm, ConversionalLengthForm, ConversionalMassForm, ConversionalTemperatureForm, ConversionalSpeedForm, ConversionalVolumeForm

def conversion(request):
    if request.method == "POST":
        form = ConversionForm(request.POST)
        if form.is_valid():
            measurement = request.POST.get('measurement')
            input_value = request.POST.get('input')

            # Check if 'input' is not empty and convert to float if it is a valid number
            if input_value:
                try:
                    input_value = float(input_value)
                except ValueError:
                    input_value = None  # Set to None if conversion fails
            
            context = {'form': form, 'input': True}
            answer = None  # Initialize answer here to avoid unbound local error
            
            if measurement == 'length':
                measurement_form = ConversionalLengthForm(request.POST)
                context['m_form'] = measurement_form
                if input_value is not None:
                    first = request.POST.get('measure1')
                    second = request.POST.get('measure2')
                    # Length Conversion Logic
                    if first == 'foot' and second == 'meter':
                        answer = input_value * 0.3048
                    elif first == 'meter' and second == 'foot':
                        answer = input_value / 0.3048
                    elif first == 'foot' and second == 'kilometer':
                        answer = input_value * 0.0003048
                    elif first == 'kilometer' and second == 'foot':
                        answer = input_value / 0.0003048
                    elif first == 'foot' and second == 'inch':
                        answer = input_value * 12
                    elif first == 'inch' and second == 'foot':
                        answer = input_value / 12
                    elif first == 'foot' and second == 'centimeter':
                        answer = input_value * 30.48
                    elif first == 'centimeter' and second == 'foot':
                        answer = input_value / 30.48
                    elif first == 'meter' and second == 'kilometer':
                        answer = input_value / 1000
                    elif first == 'kilometer' and second == 'meter':
                        answer = input_value * 1000
                    elif first == 'meter' and second == 'inch':
                        answer = input_value * 39.3701
                    elif first == 'inch' and second == 'meter':
                        answer = input_value / 39.3701
                    elif first == 'meter' and second == 'centimeter':
                        answer = input_value * 100
                    elif first == 'centimeter' and second == 'meter':
                        answer = input_value / 100
                    elif first == 'kilometer' and second == 'inch':
                        answer = input_value * 39370.1
                    elif first == 'inch' and second == 'kilometer':
                        answer = input_value / 39370.1
                    elif first == 'kilometer' and second == 'centimeter':
                        answer = input_value * 100000
                    elif first == 'centimeter' and second == 'kilometer':
                        answer = input_value / 100000
                    elif first == 'inch' and second == 'centimeter':
                        answer = input_value * 2.54
                    elif first == 'centimeter' and second == 'inch':
                        answer = input_value / 2.54
                    

            elif measurement == 'mass':
                measurement_form = ConversionalMassForm(request.POST)
                context['m_form'] = measurement_form
                if input_value is not None:
                    first = request.POST.get('measure1')
                    second = request.POST.get('measure2')
                    # Mass Conversion Logic
                    if first == 'gram' and second == 'kilogram':
                        answer = input_value / 1000
                    elif first == 'kilogram' and second == 'gram':
                        answer = input_value * 1000
                    elif first == 'gram' and second == 'pound':
                        answer = input_value * 0.00220462
                    elif first == 'pound' and second == 'gram':
                        answer = input_value * 453.592
                    elif first == 'kilogram' and second == 'pound':
                        answer = input_value * 2.205
                    elif first == 'pound' and second == 'kilogram':
                        answer = input_value / 2.205

            elif measurement == 'temperature':
                measurement_form = ConversionalTemperatureForm(request.POST)
                context['m_form'] = measurement_form
                if input_value is not None:
                    first = request.POST.get('measure1')
                    second = request.POST.get('measure2')
                    # Temperature Conversion Logic
                    if first == 'celsius' and second == 'fahrenheit':
                        answer = (input_value * 9/5) + 32
                    elif first == 'fahrenheit' and second == 'celsius':
                        answer = (input_value - 32) * 5/9
                    elif first == 'celsius' and second == 'kelvin':
                        answer = input_value + 273.15
                    elif first == 'kelvin' and second == 'celsius':
                        answer = input_value - 273.15
                    elif first == 'fahrenheit' and second == 'kelvin':
                        answer = ((input_value - 32) / 1.8) + 273.15
                    elif first == 'kelvin' and second == 'fahrenheit':
                        answer = ((input_value - 273.15) * 1.8) + 32

            elif measurement == 'speed':
                measurement_form = ConversionalSpeedForm(request.POST)
                context['m_form'] = measurement_form
                if input_value is not None:
                    first = request.POST.get('measure1')
                    second = request.POST.get('measure2')
                    # Speed Conversion Logic
                    if first == 'kph' and second == 'mph':
                        answer = input_value * 0.621371
                    elif first == 'mph' and second == 'kph':
                        answer = input_value / 0.621371
                    elif first == 'kph' and second == 'mps':
                        answer = input_value / 3.6
                    elif first == 'mps' and second == 'kph':
                        answer = input_value * 3.6
                    elif first == 'mph' and second == 'mps':
                        answer = input_value * 0.44704
                    elif first == 'mps' and second == 'mph':
                        answer = input_value / 0.44704

            elif measurement == 'volume':
                measurement_form = ConversionalVolumeForm(request.POST)
                context['m_form'] = measurement_form
                if input_value is not None:
                    first = request.POST.get('measure1')
                    second = request.POST.get('measure2')
                    # Volume Conversion Logic
                    if first == 'liter' and second == 'milliliter':
                        answer = input_value * 1000
                    elif first == 'milliliter' and second == 'liter':
                        answer = input_value / 1000
                    elif first == 'gallon' and second == 'liter':
                        answer = input_value * 3.78541
                    elif first == 'liter' and second == 'gallon':
                        answer = input_value / 3.78541
                    elif first == 'gallon' and second == 'milliliter':
                        answer = input_value * 3785
                    elif first == 'milliliter' and second == 'gallon':
                        answer = input_value / 3785

            if answer is not None:
                context.update({'answer': answer})
            return render(request, "dashboard/conversion.html", context)
    
    else:
        form = ConversionForm()
        context = {'form': form, 'input': False}
        return render(request, "dashboard/conversion.html", context) 
    

# -------- Login Section ------------ #

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f"Account Created for {username}!!")
            return redirect("login")
    else:
        form = UserCreationForm()
    context = {
        'form': form,
    }
    return render(request, "dashboard/register.html", context)


# -------- Login Section ------------#
@login_required
def profile(request):
    homework = Homework.objects.filter(is_finished=False, user=request.user)
    todo = Todo.objects.filter(is_finished=False, user=request.user)
    if len(homework) == 0:
        homework_done = True
    else:
        homework_done = False
    if len(todo) == 0:
        todos_done = True
    else:
        todos_done = False
    context = {
        'homework': homework,
        'todo': todo,
        'homework_done': homework_done,
        'todos_done': todos_done,

    }
    return render(request, "dashboard/profile.html", context)

def LogoutView(request):
    return render(request, 'dashboard/home.html')


# -------- Voice-to-notes Section ------------# 
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import VoiceNote


@login_required
def voice_notes_page(request):
    # All voice notes for logged-in user
    notes = VoiceNote.objects.filter(user=request.user)

    return render(request, "dashboard/voice_notes.html", {
        "notes": notes,
    })


@login_required
def save_note(request):
    if request.method == "POST":
        # IMPORTANT: field name must be "text" in your form
        text = (request.POST.get("text") or "").strip()

        if not text:
            messages.error(request, "Recognized text is empty. Please record again.")
            return redirect("voice_notes_page")

        try:
            VoiceNote.objects.create(user=request.user, text=text)
            messages.success(request, "Voice note saved successfully!")
        except Exception as e:
            # This is where your "Error saving note" message should be
            messages.error(request, "Error saving note. Please try again.")
            # You can print(e) in console if you want to debug further

        return redirect("voice_notes_page")

    # If not POST, just go back
    return redirect("voice_notes_page")


# -------- Study-Room Section ------------#
from django.shortcuts import render, redirect, get_object_or_404
from .models import StudyRoom
from .forms import StudyRoomForm

def study_rooms_list(request):
    study_rooms = StudyRoom.objects.all()
    return render(request, 'dashboard/study_rooms_list.html', {'study_rooms': study_rooms})

def create_study_room(request):
    if request.method == 'POST':
        form = StudyRoomForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('study_rooms_list')
    else:
        form = StudyRoomForm()
    return render(request, 'dashboard/create_study_room.html', {'form': form})

def study_room_view(request, id):
    room = get_object_or_404(StudyRoom, id=id)
    return render(request, 'dashboard/study_room.html', {'room': room})

def delete_study_room(request, id):
    room = get_object_or_404(StudyRoom, id=id)
    room.delete()
    return redirect('study_rooms_list')


# -------- News Section ------------#
from .utils import get_top_news

def knowledge_center(request):
    news_articles = get_top_news()   
    return render(request, "dashboard/knowledge_center.html", {
        "news": news_articles,
    })
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .models import Student
from .serializers import StudentSerializer

@api_view(['GET'])
def student_list(request):
    students = Student.objects.all()
    serializer = StudentSerializer(students, many=True)
    return Response(serializer.data)

@api_view(['POST'])
def student_create(request):
    serializer = StudentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Student created successfully!"})
    return Response(serializer.errors, status=400)
