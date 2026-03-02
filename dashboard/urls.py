from django.urls import path
from . import views

urlpatterns = [
    # -------- Notes Section ------------ #

    path('', views.home, name="home"),
    path('notes', views.notes, name="notes"),
    path('delete_note/<int:pk>', views.delete_note, name="delete-note"),
    path('notes_detail/<int:pk>', views.NotesDetailView.as_view(), name="notes-detail"),

    # -------- Homework Section ------------ #

    path('homework', views.homework, name="homework"),
    path('update_homework/<int:pk>', views.update_homework, name="update-homework"),
    path('delete_homework/<int:pk>', views.delete_homework, name="delete-homework"),

    # -------- YouTube Section ------------ #

    path('youtube', views.youtube, name="youtube"),

    # -------- To Do Section ------------ #

    path('todo', views.todo, name="todo"),
    path('update_todo/<int:pk>', views.update_todo, name="update-todo"),
    path('delete_todo/<int:pk>', views.delete_todo, name="delete-todo"),

    # -------- BOOK Section ------------ #

    path('books', views.books, name="books"),

    # -------- Dictionary Section ------------ #

    path('dictionary', views.dictionary, name="dictionary"),

    # -------- Wikipedia Section ------------ #

    path('wiki', views.wiki, name="wiki"),

    # -------- Conversion Section ------------ #
    path('conversion', views.conversion, name="conversion"),


    path('voice-notes/', views.voice_notes_page, name='voice_notes_page'),
    path('save_note/', views.save_note, name='save_note'),

    path('study-rooms/', views.study_rooms_list, name='study_rooms_list'),
    path('study-room/create/', views.create_study_room, name='create_study_room'),
    path('study-room/<int:id>/', views.study_room_view, name='study_room'),
    path('study-room/delete/<int:id>/', views.delete_study_room, name='delete_study_room'),


    path('knowledge-center/', views.knowledge_center, name='knowledge_center'),
    path('api/students/', views.student_list),
    path('api/students/create/', views.student_create),

]



