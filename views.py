
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Avg
from django.contrib.auth import update_session_auth_hash
from django.http import JsonResponse
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import get_language
import unicodedata

from .models import (
    Contacto, ApartadoInicio, Gastronomia, Tradicion, Vestimenta,
    Artesano, Emprendimiento, LugarTuristico, Opinion, Perfil, Favorito
)


def aplicar_traduccion(obj):
    return obj


def aplicar_traduccion_lista(lista):
    return lista


CATEGORIAS_OPINIONES = {
    'gastronomia': (Gastronomia, 'gastronomia'),
    'tradiciones': (Tradicion, 'tradiciones'),
    'vestimenta': (Vestimenta, 'vestimenta'),
    'emprendimientos': (Emprendimiento, 'emprendimientos'),
    'artesanos': (Artesano, 'artesanos'),
    'lugares': (LugarTuristico, 'lugares'),
}

CATEGORIAS_DETALLE = {
    'gastronomia': 'gastronomia_detalle',
    'tradiciones': 'tradicion_detalle',
    'vestimenta': 'vestimenta_detalle',
    'emprendimientos': 'emprendimiento_detalle',
    'artesanos': 'artesano_detalle',
    'lugares': 'lugar_detalle',
}


def preparar_tarjetas(tarjetas, categoria):
    for tarjeta in tarjetas:
        opiniones = Opinion.objects.filter(
            categoria=categoria,
            tarjeta_slug=tarjeta.slug,
            respuesta_a__isnull=True
        ).select_related('usuario').prefetch_related('respuestas__usuario')

        tarjeta.opiniones = opiniones
        tarjeta.promedio_valoracion = Opinion.objects.filter(
            categoria=categoria,
            tarjeta_slug=tarjeta.slug,
            respuesta_a__isnull=True
        ).aggregate(promedio=Avg('valoracion'))['promedio'] or 0

    return tarjetas


def normalizar_texto(texto):
    texto = unicodedata.normalize('NFKD', str(texto).casefold())
    return ''.join(
        caracter for caracter in texto
        if not unicodedata.combining(caracter)
    )


@login_required
@require_POST
def enviar_opinion(request):
    categoria = request.POST.get('categoria', '')
    tarjeta_slug = request.POST.get('tarjeta_slug', '')
    comentario = request.POST.get('comentario', '').strip()
    valoracion = request.POST.get('valoracion', '')

    if categoria not in CATEGORIAS_OPINIONES:
        return redirect('inicio')

    modelo, ruta = CATEGORIAS_OPINIONES[categoria]
    tarjeta = get_object_or_404(modelo, slug=tarjeta_slug, visible=True)

    if not comentario or len(comentario) > 1000:
        detail_url = reverse(
            CATEGORIAS_DETALLE[categoria],
            kwargs={'slug': tarjeta.slug}
        )
        return redirect('{}#opiniones'.format(detail_url))

    try:
        valoracion = int(valoracion)
    except (TypeError, ValueError):
        detail_url = reverse(
            CATEGORIAS_DETALLE[categoria],
            kwargs={'slug': tarjeta.slug}
        )
        return redirect('{}#opiniones'.format(detail_url))

    if valoracion < 1 or valoracion > 5:
        detail_url = reverse(
            CATEGORIAS_DETALLE[categoria],
            kwargs={'slug': tarjeta.slug}
        )
        return redirect('{}#opiniones'.format(detail_url))

    opinion = Opinion.objects.create(
        usuario=request.user,
        categoria=categoria,
        tarjeta_slug=tarjeta.slug,
        valoracion=valoracion,
        comentario=comentario
    )

    detalle_url = reverse(
        CATEGORIAS_DETALLE[categoria],
        kwargs={'slug': tarjeta.slug}
    )
    return redirect('{}#opinion-{}'.format(detalle_url, opinion.id))


@login_required
@require_POST
def responder_opinion(request, opinion_id):
    opinion = get_object_or_404(
        Opinion.objects.select_related('respuesta_a'),
        id=opinion_id
    )

    respuesta = request.POST.get('respuesta', '').strip()
    nueva_respuesta = None

    if respuesta and len(respuesta) <= 1000:
        nueva_respuesta = Opinion.objects.create(
            usuario=request.user,
            categoria=opinion.categoria,
            tarjeta_slug=opinion.tarjeta_slug,
            valoracion=1,
            comentario=respuesta,
            respuesta_a=opinion
        )

    detalle_url = reverse(
        CATEGORIAS_DETALLE[opinion.categoria],
        kwargs={'slug': opinion.tarjeta_slug}
    )
    if nueva_respuesta:
        return redirect('{}#respuesta-{}'.format(detalle_url, nueva_respuesta.id))
    return redirect('{}#opinion-{}'.format(detalle_url, opinion.id))


@login_required
@require_POST
def eliminar_opinion(request, opinion_id):
    opinion = get_object_or_404(
        Opinion.objects.select_related('respuesta_a'),
        id=opinion_id,
        usuario=request.user
    )
    detail_url = reverse(
        CATEGORIAS_DETALLE[opinion.categoria],
        kwargs={'slug': opinion.tarjeta_slug}
    )
    anchor_id = opinion.respuesta_a_id or 'opiniones'
    es_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

    if opinion.respuestas.exists():
        mensaje = (
            'No se puede eliminar este comentario mientras tenga respuestas. '
            'Esto protege las opiniones de otras personas.'
        )
        if es_ajax:
            return JsonResponse(
                {'success': False, 'mensaje': mensaje},
                status=409
            )
        messages.error(
            request,
            mensaje
        )
    else:
        opinion.delete()
        if es_ajax:
            promedio = None
            if anchor_id == 'opiniones':
                promedio = Opinion.objects.filter(
                    categoria=opinion.categoria,
                    tarjeta_slug=opinion.tarjeta_slug,
                    respuesta_a__isnull=True
                ).aggregate(promedio=Avg('valoracion'))['promedio'] or 0
            return JsonResponse({
                'success': True,
                'opinion_id': opinion_id,
                'respuesta_a_id': anchor_id if anchor_id != 'opiniones' else None,
                'promedio_valoracion': promedio,
            })
        messages.success(request, 'Tu comentario se eliminó correctamente.')

    if anchor_id == 'opiniones':
        return redirect('{}#opiniones'.format(detail_url))
    return redirect('{}#opinion-{}'.format(detail_url, anchor_id))


# ACCESO DE USUARIOS

def login_usuario(request):
    error = ''

    if request.method == 'POST':
        usuario = request.POST.get('usuario', '').strip()
        contraseña = request.POST.get('password', '')

        usuario_autenticado = authenticate(
            request,
            username=usuario,
            password=contraseña
        )

        if usuario_autenticado:
            if usuario_autenticado.is_staff or usuario_autenticado.is_superuser:
                error = 'Esta cuenta pertenece al administrador. Utiliza el acceso administrativo.'
            else:
                login(request, usuario_autenticado)
                return redirect('inicio')
        else:
            error = 'Usuario o contraseña incorrectos.'

    return render(request, 'login.html', {'error': error})


def registro_usuario(request):
    error = ''

    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        usuario = request.POST.get('usuario', '').strip()
        correo = request.POST.get('correo', '').strip()
        password = request.POST.get('password', '')
        confirmar = request.POST.get('confirmar', '')

        if not all([nombre, usuario, correo, password, confirmar]):
            error = 'Completa todos los campos.'
        elif password != confirmar:
            error = 'Las contraseñas no coinciden.'
        elif User.objects.filter(username=usuario).exists():
            error = 'Ese nombre de usuario ya existe.'
        elif User.objects.filter(email__iexact=correo).exists():
            error = 'Ese correo ya está registrado.'
        else:
            nuevo_usuario = User.objects.create_user(
                username=usuario,
                email=correo,
                password=password,
                first_name=nombre
            )
            login(request, nuevo_usuario)
            return redirect('inicio')

    return render(request, 'registro.html', {'error': error})


@login_required
def cerrar_sesion(request):
    logout(request)
    return redirect('login')


# PERFIL

@login_required
def mi_perfil(request):
    perfil, creado = Perfil.objects.get_or_create(usuario=request.user)
    error = ''
    mensaje = ''

    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        correo = request.POST.get('correo', '').strip()
        foto = request.FILES.get('foto')
        contraseña_actual = request.POST.get('contraseña_actual', '')
        nueva_contraseña = request.POST.get('nueva_contraseña', '')
        confirmar_contraseña = request.POST.get('confirmar_contraseña', '')

        if not nombre or not correo:
            error = 'Completa tu nombre y correo electrónico.'
        elif User.objects.filter(email__iexact=correo).exclude(id=request.user.id).exists():
            error = 'Ese correo ya está registrado.'
        elif nueva_contraseña or contraseña_actual or confirmar_contraseña:
            if not contraseña_actual:
                error = 'Escribe tu contraseña actual.'
            elif not request.user.check_password(contraseña_actual):
                error = 'Tu contraseña actual es incorrecta.'
            elif not nueva_contraseña:
                error = 'Escribe tu nueva contraseña.'
            elif nueva_contraseña != confirmar_contraseña:
                error = 'Las nuevas contraseñas no coinciden.'
            else:
                request.user.set_password(nueva_contraseña)
                request.user.first_name = nombre
                request.user.email = correo
                request.user.save()
                update_session_auth_hash(request, request.user)

                if foto:
                    perfil.foto = foto
                    perfil.save()

                mensaje = 'Tu perfil y contraseña se actualizaron correctamente.'
        else:
            request.user.first_name = nombre
            request.user.email = correo
            request.user.save()

            if foto:
                perfil.foto = foto
                perfil.save()

            mensaje = 'Tu perfil se actualizó correctamente.'

    return render(request, 'mi_perfil.html', {
        'perfil': perfil,
        'error': error,
        'mensaje': mensaje
    })


# FAVORITOS

@login_required
@require_POST
def alternar_favorito(request):
    categoria = request.POST.get('categoria', '')
    tarjeta_slug = request.POST.get('tarjeta_slug', '')

    if categoria not in CATEGORIAS_OPINIONES:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'mensaje': 'Categoría no válida.'
            }, status=400)

        return redirect('inicio')

    modelo, ruta = CATEGORIAS_OPINIONES[categoria]
    tarjeta = get_object_or_404(
        modelo,
        slug=tarjeta_slug,
        visible=True
    )

    favorito = Favorito.objects.filter(
        usuario=request.user,
        categoria=categoria,
        tarjeta_slug=tarjeta.slug
    )

    if favorito.exists():
        favorito.delete()
        accion = 'removed'
        es_favorito = False
    else:
        Favorito.objects.create(
            usuario=request.user,
            categoria=categoria,
            tarjeta_slug=tarjeta.slug
        )
        accion = 'added'
        es_favorito = True

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'action': accion,
            'is_favorite': es_favorito,
            'categoria': categoria,
            'tarjeta_slug': tarjeta.slug
        })

    siguiente = request.POST.get('next', '')

    if siguiente and url_has_allowed_host_and_scheme(
        siguiente,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):
        return redirect(siguiente)

    return redirect(ruta)


@login_required
def mis_favoritos(request):
    favoritos = Favorito.objects.filter(usuario=request.user)

    rutas_detalle = {
        'gastronomia': 'gastronomia_detalle',
        'tradiciones': 'tradicion_detalle',
        'vestimenta': 'vestimenta_detalle',
        'emprendimientos': 'emprendimiento_detalle',
        'artesanos': 'artesano_detalle',
        'lugares': 'lugar_detalle',
    }

    tarjetas_favoritas = []

    for favorito in favoritos:
        modelo, ruta = CATEGORIAS_OPINIONES[favorito.categoria]
        tarjeta = modelo.objects.filter(
            slug=favorito.tarjeta_slug,
            visible=True
        ).first()

        if tarjeta:
            tarjetas_favoritas.append({
                'categoria': favorito.get_categoria_display(),
                'categoria_slug': favorito.categoria,
                'tarjeta': tarjeta,
                'ruta': rutas_detalle[favorito.categoria]
            })

    return render(request, 'mis_favoritos.html', {
        'tarjetas_favoritas': tarjetas_favoritas
    })


# SECCIONES PRINCIPALES

@login_required
def inicio(request):
    apartados = ApartadoInicio.objects.filter(visible=True)

    tarjeta_vestimenta = Vestimenta.objects.filter(
        visible=True
    ).order_by('orden').first()

    return render(request, 'index.html', {
        'apartados': apartados,
        'tarjeta_vestimenta': tarjeta_vestimenta,
    })


@login_required
def buscar(request):
    consulta = request.GET.get('q', '').strip()
    resultados = []

    categorias = [
        {
            'modelo': Gastronomia,
            'slug': 'gastronomia',
            'nombre': 'Gastronomía',
            'ruta': 'gastronomia_detalle',
            'alias': ['gastronomia', 'comida', 'alimentos'],
            'emoji': '🍲',
        },
        {
            'modelo': Vestimenta,
            'slug': 'vestimenta',
            'nombre': 'Vestimenta',
            'ruta': 'vestimenta_detalle',
            'alias': ['vestimenta', 'ropa'],
            'emoji': '👘',
        },
        {
            'modelo': Tradicion,
            'slug': 'tradiciones',
            'nombre': 'Tradiciones',
            'ruta': 'tradicion_detalle',
            'alias': ['tradiciones', 'tradicion'],
            'emoji': '🎉',
        },
        {
            'modelo': Emprendimiento,
            'slug': 'emprendimientos',
            'nombre': 'Emprendimientos',
            'ruta': 'emprendimiento_detalle',
            'alias': ['emprendimientos', 'emprendimiento'],
            'emoji': '🏪',
        },
        {
            'modelo': Artesano,
            'slug': 'artesanos',
            'nombre': 'Artesanos',
            'ruta': 'artesano_detalle',
            'alias': ['artesanos', 'artesano'],
            'emoji': '🧵',
        },
        {
            'modelo': LugarTuristico,
            'slug': 'lugares',
            'nombre': 'Lugares turísticos',
            'ruta': 'lugar_detalle',
            'alias': ['lugares', 'lugar', 'lugares turisticos', 'turismo'],
            'emoji': '📍',
        },
        {
            'modelo': ApartadoInicio,
            'slug': 'apartados',
            'nombre': 'Otros contenidos',
            'ruta': 'apartado_detalle',
            'alias': ['contenido', 'apartados', 'historia'],
            'emoji': '📖',
            'opiniones': False,
            'favoritos_habilitados': False,
        },
    ]

    if consulta:
        consulta_normalizada = normalizar_texto(consulta)

        for categoria in categorias:
            modelo = categoria['modelo']
            tarjetas = list(
                modelo.objects.filter(visible=True).order_by('orden')
            )

            alias = [
                normalizar_texto(nombre)
                for nombre in categoria['alias']
            ]

            if consulta_normalizada not in alias:
                campos = [
                    campo.name
                    for campo in modelo._meta.get_fields()
                    if getattr(campo, 'concrete', False)
                    and getattr(campo, 'get_internal_type', lambda: '')()
                    in ('CharField', 'TextField', 'SlugField')
                    and campo.name != 'slug'
                ]
                tarjetas = [
                    tarjeta for tarjeta in tarjetas
                    if consulta_normalizada in normalizar_texto(' '.join(
                        str(getattr(tarjeta, campo, '') or '')
                        for campo in campos
                    ))
                ]

            if categoria.get('opiniones', True):
                tarjetas = preparar_tarjetas(tarjetas, categoria['slug'])

            if categoria.get('favoritos_habilitados', True):
                favoritos = set(
                    Favorito.objects.filter(
                        usuario=request.user,
                        categoria=categoria['slug']
                    ).values_list('tarjeta_slug', flat=True)
                )
            else:
                favoritos = set()

            for tarjeta in tarjetas:
                resultados.append({
                    'tarjeta': tarjeta,
                    'categoria': categoria['nombre'],
                    'categoria_slug': categoria['slug'],
                    'ruta': categoria['ruta'],
                    'emoji': categoria['emoji'],
                    'favoritos': favoritos,
                    'favoritos_habilitados': categoria.get(
                        'favoritos_habilitados',
                        True
                    ),
                })

    return render(request, 'buscar.html', {
        'consulta': consulta,
        'resultados': resultados,
    })


@login_required
def objetivo(request):
    return render(request, 'objetivo.html')


@login_required
def contenido(request):
    return render(request, 'contenido.html')


# GASTRONOMÍA

@login_required
def gastronomia(request):
    tarjetas = Gastronomia.objects.filter(visible=True).order_by('orden')
    tarjetas = preparar_tarjetas(tarjetas, 'gastronomia')
    favoritos = set(
        Favorito.objects.filter(
            usuario=request.user,
            categoria='gastronomia'
        ).values_list('tarjeta_slug', flat=True)
    )

    return render(request, 'gastronomia.html', {
        'tarjetas': tarjetas,
        'favoritos': favoritos
    })


@login_required
def gastronomia_detalle(request, slug):
    tarjeta = get_object_or_404(Gastronomia, slug=slug, visible=True)
    tarjeta = preparar_tarjetas([tarjeta], 'gastronomia')[0]
    return render(request, 'gastronomia_detalle.html', {'tarjeta': tarjeta})


# TRADICIONES Y VESTIMENTA

@login_required
def tradiciones(request):
    tarjetas = Tradicion.objects.filter(visible=True).order_by('orden')
    tarjetas = preparar_tarjetas(tarjetas, 'tradiciones')
    favoritos = set(
        Favorito.objects.filter(
            usuario=request.user,
            categoria='tradiciones'
        ).values_list('tarjeta_slug', flat=True)
    )

    return render(request, 'tradiciones.html', {
        'tarjetas': tarjetas,
        'favoritos': favoritos
    })


@login_required
def vestimenta(request):
    tarjetas = Vestimenta.objects.filter(visible=True).order_by('orden')
    tarjetas = preparar_tarjetas(tarjetas, 'vestimenta')
    favoritos = set(
        Favorito.objects.filter(
            usuario=request.user,
            categoria='vestimenta'
        ).values_list('tarjeta_slug', flat=True)
    )

    return render(request, 'vestimenta.html', {
        'tarjetas': tarjetas,
        'favoritos': favoritos
    })


@login_required
def tradicion_detalle(request, slug):
    tarjeta = get_object_or_404(Tradicion, slug=slug, visible=True)
    tarjeta = preparar_tarjetas([tarjeta], 'tradiciones')[0]
    return render(request, 'tradicion_detalle.html', {'tarjeta': tarjeta})


@login_required
def vestimenta_detalle(request, slug):
    tarjeta = get_object_or_404(Vestimenta, slug=slug, visible=True)
    tarjeta = preparar_tarjetas([tarjeta], 'vestimenta')[0]
    return render(request, 'vestimenta_detalle.html', {'tarjeta': tarjeta})


# EMPRENDIMIENTOS

@login_required
def emprendimientos(request):
    tarjetas = Emprendimiento.objects.filter(visible=True).order_by('orden')
    tarjetas = preparar_tarjetas(tarjetas, 'emprendimientos')
    favoritos = set(
        Favorito.objects.filter(
            usuario=request.user,
            categoria='emprendimientos'
        ).values_list('tarjeta_slug', flat=True)
    )

    return render(request, 'emprendimientos.html', {
        'tarjetas': tarjetas,
        'favoritos': favoritos
    })


@login_required
def emprendimiento_detalle(request, slug):
    tarjeta = get_object_or_404(Emprendimiento, slug=slug, visible=True)
    tarjeta = preparar_tarjetas([tarjeta], 'emprendimientos')[0]
    return render(request, 'emprendimiento_detalle.html', {'tarjeta': tarjeta})


# ARTESANOS

@login_required
def artesanos(request):
    tarjetas = Artesano.objects.filter(visible=True).order_by('orden')
    tarjetas = preparar_tarjetas(tarjetas, 'artesanos')
    favoritos = set(
        Favorito.objects.filter(
            usuario=request.user,
            categoria='artesanos'
        ).values_list('tarjeta_slug', flat=True)
    )

    return render(request, 'artesanos.html', {
        'tarjetas': tarjetas,
        'favoritos': favoritos
    })


@login_required
def artesano_detalle(request, slug):
    tarjeta = get_object_or_404(Artesano, slug=slug, visible=True)
    tarjeta = preparar_tarjetas([tarjeta], 'artesanos')[0]
    return render(request, 'artesano_detalle.html', {'tarjeta': tarjeta})


# LUGARES TURÍSTICOS

@login_required
def lugares(request):
    lugares_turisticos = LugarTuristico.objects.filter(visible=True).order_by('orden')
    lugares_turisticos = preparar_tarjetas(lugares_turisticos, 'lugares')
    favoritos = set(
        Favorito.objects.filter(
            usuario=request.user,
            categoria='lugares'
        ).values_list('tarjeta_slug', flat=True)
    )

    return render(request, 'lugares.html', {
        'lugares_turisticos': lugares_turisticos,
        'favoritos': favoritos
    })


@login_required
def lugar_detalle(request, slug):
    lugar = get_object_or_404(LugarTuristico, slug=slug, visible=True)
    lugar = preparar_tarjetas([lugar], 'lugares')[0]
    return render(request, 'lugar_detalle.html', {'lugar': lugar})


# CONTACTO

@login_required
def contacto(request):
    mensaje = ''

    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        correo = request.POST.get('correo', '').strip()
        comentarios = request.POST.get('comentarios', '').strip()

        if nombre and correo and comentarios:
            Contacto.objects.create(
                nombre=nombre,
                correo=correo,
                comentarios=comentarios
            )
            mensaje = '¡Gracias! Tu información fue recibida correctamente.'

    return render(request, 'contacto.html', {
        'mensaje_enviado': mensaje
    })


# ACCESO ADMINISTRATIVO

def acceso_administrador(request):
    return redirect('admin:login')


# APARTADOS DE INICIO

@login_required
def apartado_detalle(request, slug):
    apartado = get_object_or_404(
        ApartadoInicio,
        slug=slug,
        visible=True
    )
    return render(request, 'apartado_detalle.html', {
        'apartado': apartado
    })
