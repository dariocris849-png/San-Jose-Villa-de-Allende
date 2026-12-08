from .models import ApartadoInicio


def apartados_menu(request):
    apartados = ApartadoInicio.objects.filter(visible=True)

    return {
        'apartados_menu': apartados
    }