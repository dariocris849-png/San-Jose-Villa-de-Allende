from django.contrib import admin
from .models import (
    Contacto,
    ApartadoInicio,
    Gastronomia,
    Tradicion,
    LugarTuristico,
    Artesano,
    Emprendimiento,
    EventoCultural,
    Vestimenta
)

@admin.register(Contacto)
class ContactoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'correo', 'fecha_registro')
    search_fields = ('nombre', 'correo')

@admin.register(ApartadoInicio)
class ApartadoInicioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug', 'orden', 'visible')
    list_editable = ('orden', 'visible')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('visible',)

    fields = (
        'nombre',
        'descripcion',
        'contenido',
        'slug',
        'enlace',
        'orden',
        'visible'
    )

@admin.register(Gastronomia)
class GastronomiaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'orden', 'visible')
    list_editable = ('orden', 'visible')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('visible',)

    fields = (
        'nombre',
        'descripcion',
        'contenido',
        'slug',
        'imagen',
        'orden',
        'visible'
    )

@admin.register(Tradicion)
class TradicionAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'orden', 'visible')
    list_editable = ('orden', 'visible')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('visible',)

    fields = (
        'nombre',
        'descripcion',
        'contenido',
        'slug',
        'imagen',
        'orden',
        'visible'
    )

@admin.register(Artesano)
class ArtesanoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'orden', 'visible')
    list_editable = ('orden', 'visible')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('visible',)

    fields = (
        'nombre',
        'descripcion',
        'contenido',
        'slug',
        'imagen',
        'orden',
        'visible'
    )

@admin.register(Vestimenta)
class VestimentaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'orden', 'visible')
    list_editable = ('orden', 'visible')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('visible',)
    prepopulated_fields = {'slug': ('nombre',)}
    fields = (
        'nombre',
        'descripcion',
        'contenido',
        'slug',
        'imagen',
        'orden',
        'visible'
    )
  
@admin.register(Emprendimiento)
class EmprendimientoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'orden', 'visible')
    list_editable = ('orden', 'visible')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('visible',)

    fields = (
        'nombre',
        'descripcion',
        'contenido',
        'slug',
        'imagen',
        'orden',
        'visible'
    )

@admin.register(LugarTuristico)
class LugarTuristicoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'ubicacion', 'visible')
    search_fields = ('nombre', 'ubicacion')
    list_filter = ('visible',)

    fields = (
        'nombre',
        'descripcion',
        'contenido',
        'ubicacion',
        'imagen',
        'enlace_maps',
        'visible',
    )

@admin.register(EventoCultural)
class EventoCulturalAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'fecha', 'visible')
    search_fields = ('nombre',)
    list_filter = ('visible',)