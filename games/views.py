from django.shortcuts import render

def index(request):
    return render(request, "games/index.html")

def typing_game(request):
    return render(request, "games/typing.html")