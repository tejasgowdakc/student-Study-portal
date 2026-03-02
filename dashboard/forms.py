from django import forms
from .models import *
from django.forms import widgets
from django.contrib.auth.forms import UserCreationForm


# ------------  Notes Section  ------------------#

class NotesForm(forms.ModelForm):
    class Meta:
        model = Notes
        fields = ['title', 'description']


# -------- Homework Section ------------#

class DateInput(forms.DateInput):
    input_type = 'date'


class HomeworkForm(forms.ModelForm):
    class Meta:
        model = Homework
        widgets = {'due': DateInput()}
        fields = ['subject', 'title', 'description', 'due', 'is_finished']


# -------- Common Section ------------ #

class DashboardForm(forms.Form):
    text = forms.CharField(max_length=100, label="Enter Your Search :")


# -------- To Do Section ------------ #

from django import forms
from .models import Todo

class TodoForm(forms.ModelForm):
    due_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    class Meta:
        model = Todo
        fields = ['title', 'due_date']  # ✅ NO is_finished



# -------- Conversion Section ------------ #

class ConversionForm(forms.Form):
    CHOICES = [('length', 'Length'), ('mass', 'Mass'), ('temperature', 'Temperature'), ('speed', 'Speed'), ('volume', 'Volume')]
    measurement = forms.ChoiceField(choices=CHOICES, widget=forms.RadioSelect)


class ConversionalLengthForm(forms.Form):
    CHOICES = [('centimeter', 'Centimeter'), ('foot', 'Foot'), ('meter', 'Meter'), ('inch', 'Inch'), ('kilometer', 'Kilometer')]
    input = forms.CharField(required=False, label=False, widget=forms.TextInput(
        attrs={'type': 'number', 'placeholder': 'Enter the Number'}
    ))
    measure1 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )
    measure2 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )


class ConversionalMassForm(forms.Form):
    CHOICES = [('pound', 'Pound'), ('kilogram', 'Kilogram'), ('gram', 'Gram')]
    input = forms.CharField(required=False, label=False, widget=forms.TextInput(
        attrs={'type': 'number', 'placeholder': 'Enter the Number'}
    ))
    measure1 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )
    measure2 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )


class ConversionalTemperatureForm(forms.Form):
    CHOICES = [('celsius', 'Celsius'), ('fahrenheit', 'Fahrenheit'), ('kelvin', 'Kelvin')]
    input = forms.CharField(required=False, label=False, widget=forms.TextInput(
        attrs={'type': 'number', 'placeholder': 'Enter the Number'}
    ))
    measure1 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )
    measure2 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )


class ConversionalSpeedForm(forms.Form):
    CHOICES = [('mps', 'Meter per second'), ('kph', 'Kilometer per hour'), ('mph', 'Miles per hour')]
    input = forms.CharField(required=False, label=False, widget=forms.TextInput(
        attrs={'type': 'number', 'placeholder': 'Enter the Number'}
    ))
    measure1 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )
    measure2 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )


class ConversionalVolumeForm(forms.Form):
    CHOICES = [('liter', 'Liter'), ('milliliter', 'Milliliter'), ('gallon', 'Gallon')]
    input = forms.CharField(required=False, label=False, widget=forms.TextInput(
        attrs={'type': 'number', 'placeholder': 'Enter the Number'}
    ))
    measure1 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )
    measure2 = forms.CharField(
        label='', widget=forms.Select(choices=CHOICES)
    )

# -------- Login Section ------------ #

class UseRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']



from django import forms
from .models import StudyRoom

class StudyRoomForm(forms.ModelForm):
    class Meta:
        model = StudyRoom
        fields = ['name', 'description']
