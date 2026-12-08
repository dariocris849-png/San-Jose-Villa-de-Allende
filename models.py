from django.db import models
from django.conf import settings

class Contacto(models.Model):
    nombre = models.CharField(max_length=150)
    correo = models.EmailField()
    comentarios = models.TextField(max_length=500)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

class ApartadoInicio(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(max_length=300)
    contenido = models.TextField(blank=True)
    # --- CAMPOS MAZAHUA ---
    nombre_maz = models.CharField(max_length=100, blank=True, verbose_name="Nombre en Mazahua")
    descripcion_maz = models.TextField(max_length=300, blank=True, verbose_name="Descripción en Mazahua")
    contenido_maz = models.TextField(blank=True, verbose_name="Contenido en Mazahua")
    slug = models.SlugField(max_length=150, unique=True, null=True, blank=True)
    enlace = models.CharField(max_length=100, blank=True)
    orden = models.PositiveIntegerField(default=1)
    visible = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre

    class Meta:
        ordering = ['orden']
        verbose_name = 'Apartado de inicio'
        verbose_name_plural = 'Apartados de inicio'

class Gastronomia(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(max_length=500)
    contenido = models.TextField(blank=True)
    # --- CAMPOS MAZAHUA ---
    nombre_maz = models.CharField(max_length=150, blank=True, verbose_name="Nombre en Mazahua")
    descripcion_maz = models.TextField(max_length=500, blank=True, verbose_name="Descripción en Mazahua")
    contenido_maz = models.TextField(blank=True, verbose_name="Contenido en Mazahua")
    slug = models.SlugField(max_length=150, unique=True, null=True, blank=True)
    imagen = models.ImageField(upload_to='gastronomia/', blank=True, null=True)
    orden = models.PositiveIntegerField(default=1)
    visible = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre

    class Meta:
        ordering = ['orden']
        verbose_name = 'Gastronomía'
        verbose_name_plural = 'Gastronomía'

class Tradicion(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(max_length=500)
    contenido = models.TextField(blank=True)
    # --- CAMPOS MAZAHUA ---
    nombre_maz = models.CharField(max_length=150, blank=True, verbose_name="Nombre en Mazahua")
    descripcion_maz = models.TextField(max_length=500, blank=True, verbose_name="Descripción en Mazahua")
    contenido_maz = models.TextField(blank=True, verbose_name="Contenido en Mazahua")
    slug = models.SlugField(max_length=150, unique=True, null=True, blank=True)
    imagen = models.ImageField(upload_to='tradiciones/', blank=True, null=True)
    orden = models.PositiveIntegerField(default=1)
    visible = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre

    class Meta:
        ordering = ['orden']

class Artesano(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(max_length=500)
    contenido = models.TextField(blank=True)
    # --- CAMPOS MAZAHUA ---
    nombre_maz = models.CharField(max_length=150, blank=True, verbose_name="Nombre en Mazahua")
    descripcion_maz = models.TextField(max_length=500, blank=True, verbose_name="Descripción en Mazahua")
    contenido_maz = models.TextField(blank=True, verbose_name="Contenido en Mazahua")
    slug = models.SlugField(max_length=150, unique=True, null=True, blank=True)
    imagen = models.ImageField(upload_to='artesanos/', blank=True, null=True)
    orden = models.PositiveIntegerField(default=1)
    visible = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre

    class Meta:
        ordering = ['orden']

class Emprendimiento(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(max_length=500)
    contenido = models.TextField(blank=True)
    # --- CAMPOS MAZAHUA ---
    nombre_maz = models.CharField(max_length=150, blank=True, verbose_name="Nombre en Mazahua")
    descripcion_maz = models.TextField(max_length=500, blank=True, verbose_name="Descripción en Mazahua")
    contenido_maz = models.TextField(blank=True, verbose_name="Contenido en Mazahua")
    slug = models.SlugField(max_length=150, unique=True, null=True, blank=True)
    imagen = models.ImageField(upload_to='emprendimientos/', blank=True, null=True)
    orden = models.PositiveIntegerField(default=1)
    visible = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre

    class Meta:
        ordering = ['orden']

class LugarTuristico(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(max_length=500)
    contenido = models.TextField(blank=True)
    ubicacion = models.CharField(max_length=200, blank=True)
    # --- CAMPOS MAZAHUA ---
    nombre_maz = models.CharField(max_length=150, blank=True, verbose_name="Nombre en Mazahua")
    descripcion_maz = models.TextField(max_length=500, blank=True, verbose_name="Descripción en Mazahua")
    contenido_maz = models.TextField(blank=True, verbose_name="Contenido en Mazahua")
    ubicacion_maz = models.CharField(max_length=200, blank=True, verbose_name="Ubicación en Mazahua")
    imagen = models.ImageField(upload_to='lugares/', blank=True, null=True)
    enlace_maps = models.URLField(max_length=500, blank=True)
    orden = models.PositiveIntegerField(default=1)
    slug = models.SlugField(max_length=150, unique=True, null=True, blank=True)
    visible = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre
    class Meta:
        ordering = ['orden']

class EventoCultural(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(max_length=500)
    # --- CAMPOS MAZAHUA ---
    nombre_maz = models.CharField(max_length=150, blank=True, verbose_name="Nombre en Mazahua")
    descripcion_maz = models.TextField(max_length=500, blank=True, verbose_name="Descripción en Mazahua")
    fecha = models.DateField(null=True, blank=True)
    visible = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

class Opinion(models.Model):
    CATEGORIAS = [
        ('gastronomia', 'Gastronomía'),
        ('tradiciones', 'Tradiciones'),
        ('emprendimientos', 'Emprendimientos'),
        ('artesanos', 'Artesanos'),
        ('lugares', 'Lugares turísticos'),
        ('vestimenta', 'Vestimenta'),
    ]
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    categoria = models.CharField(max_length=30, choices=CATEGORIAS)
    tarjeta_slug = models.SlugField(max_length=150)
    valoracion = models.PositiveSmallIntegerField()
    comentario = models.TextField(max_length=1000)
    respuesta_a = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='respuestas')
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.usuario.username} - {self.tarjeta_slug}'

    class Meta:
        ordering = ['fecha']

class Perfil(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil')
    foto = models.ImageField(upload_to='perfiles/', blank=True, null=True)

    def __str__(self):
        return f'Perfil de {self.usuario.username}'

class Favorito(models.Model):
    CATEGORIAS = [
        ('gastronomia', 'Gastronomía'),
        ('tradiciones', 'Tradiciones'),
        ('emprendimientos', 'Emprendimientos'),
        ('artesanos', 'Artesanos'),
        ('lugares', 'Lugares turísticos'),
        ('vestimenta', 'Vestimenta'),
    ]
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favoritos')
    categoria = models.CharField(max_length=30, choices=CATEGORIAS)
    tarjeta_slug = models.SlugField(max_length=150)
    fecha_agregado = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('usuario', 'categoria', 'tarjeta_slug')
        ordering = ['-fecha_agregado']

    def __str__(self):
        return f'{self.usuario.username} - {self.tarjeta_slug}'

class Vestimenta(models.Model):
    nombre = models.CharField(max_length=200)
    nombre_maz = models.CharField(max_length=200, blank=True, verbose_name="Nombre en Mazahua")
    descripcion = models.TextField()
    descripcion_maz = models.TextField(blank=True, verbose_name="Descripción en Mazahua")
    contenido = models.TextField(blank=True, verbose_name="Contenido")
    contenido_maz = models.TextField(blank=True, verbose_name="Contenido en Mazahua")
    slug = models.SlugField(unique=True, blank=True)
    imagen = models.ImageField(upload_to='vestimenta/', blank=True, null=True)
    orden = models.PositiveIntegerField(default=1)
    visible = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['orden']
        verbose_name = 'Vestimenta'
        verbose_name_plural = 'Vestimenta'