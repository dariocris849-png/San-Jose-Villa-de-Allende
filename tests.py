from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import (
    ApartadoInicio, Artesano, Emprendimiento, Gastronomia,
    LugarTuristico, Opinion, Tradicion, Vestimenta
)


class BuscarTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(
            username='buscador',
            password='prueba-segura-123'
        )
        self.client.force_login(self.usuario)

    def test_busqueda_ignora_acentos(self):
        Gastronomia.objects.create(
            nombre='Cafe de olla',
            descripcion='Bebida tradicional',
            orden=1
        )

        respuesta = self.client.get(reverse('buscar'), {'q': 'CAFÉ'})

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Cafe de olla')

    def test_busqueda_incluye_apartados_y_sin_coincidencias(self):
        apartado = ApartadoInicio.objects.create(
            nombre='Historia local',
            descripcion='Relatos del municipio',
            contenido='Memoria de Villa de Allende',
            orden=1
        )

        respuesta = self.client.get(reverse('buscar'), {'q': 'historia'})
        sin_resultados = self.client.get(
            reverse('buscar'),
            {'q': 'texto inexistente'}
        )
        detalle = self.client.get(
            reverse('apartado_detalle', args=[apartado.slug])
        )

        self.assertContains(respuesta, 'Historia local')
        self.assertContains(sin_resultados, 'No encontramos resultados')
        self.assertContains(detalle, 'Memoria de Villa de Allende')


class CategoryCardVisibilityTests(TestCase):
    def setUp(self):
        usuario = User.objects.create_user(
            username='visitante',
            password='prueba-segura-123'
        )
        self.client.force_login(usuario)

    def test_categoria_muestra_mas_de_cuatro_registros(self):
        categorias = [
            (Gastronomia, 'gastronomia'),
            (Tradicion, 'tradiciones'),
            (Vestimenta, 'vestimenta'),
            (Emprendimiento, 'emprendimientos'),
            (Artesano, 'artesanos'),
            (LugarTuristico, 'lugares'),
        ]

        for modelo, ruta in categorias:
            nombres = []
            for numero in range(5):
                nombre = '{} Registro {}'.format(ruta, numero)
                modelo.objects.create(
                    nombre=nombre,
                    descripcion='Descripción de prueba',
                    orden=numero
                )
                nombres.append(nombre)

            respuesta = self.client.get(reverse(ruta))

            self.assertEqual(respuesta.status_code, 200)
            for nombre in nombres:
                self.assertContains(respuesta, nombre)


class OpinionActionsTests(TestCase):
    def setUp(self):
        self.autor = User.objects.create_user(
            username='autor',
            password='prueba-segura-123'
        )
        self.otro_usuario = User.objects.create_user(
            username='otra-persona',
            password='prueba-segura-123'
        )
        self.tarjeta = Gastronomia.objects.create(
            nombre='Platillo local',
            descripcion='Descripción de prueba',
            orden=1
        )

    def test_solo_el_autor_puede_eliminar_su_opinion(self):
        opinion = Opinion.objects.create(
            usuario=self.autor,
            categoria='gastronomia',
            tarjeta_slug=self.tarjeta.slug,
            valoracion=5,
            comentario='Mi experiencia'
        )
        self.client.force_login(self.otro_usuario)

        respuesta = self.client.post(
            reverse('eliminar_opinion', args=[opinion.id])
        )

        self.assertEqual(respuesta.status_code, 404)
        self.assertTrue(Opinion.objects.filter(id=opinion.id).exists())

    def test_no_elimina_opinion_raiz_con_respuestas(self):
        opinion = Opinion.objects.create(
            usuario=self.autor,
            categoria='gastronomia',
            tarjeta_slug=self.tarjeta.slug,
            valoracion=5,
            comentario='Mi experiencia'
        )
        respuesta_opinion = Opinion.objects.create(
            usuario=self.otro_usuario,
            categoria='gastronomia',
            tarjeta_slug=self.tarjeta.slug,
            valoracion=1,
            comentario='Mi respuesta',
            respuesta_a=opinion
        )
        self.client.force_login(self.autor)

        respuesta = self.client.post(
            reverse('eliminar_opinion', args=[opinion.id])
        )

        self.assertEqual(
            respuesta.url,
            reverse('gastronomia_detalle', args=[self.tarjeta.slug])
            + '#opiniones'
        )
        self.assertTrue(Opinion.objects.filter(id=opinion.id).exists())
        self.assertTrue(
            Opinion.objects.filter(id=respuesta_opinion.id).exists()
        )

    def test_ajax_elimina_comentario_propietario_y_devuelve_promedio(self):
        opinion = Opinion.objects.create(
            usuario=self.autor,
            categoria='gastronomia',
            tarjeta_slug=self.tarjeta.slug,
            valoracion=5,
            comentario='Eliminar mediante AJAX'
        )
        self.client.force_login(self.autor)

        respuesta = self.client.post(
            reverse('eliminar_opinion', args=[opinion.id]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()['success'], True)
        self.assertEqual(respuesta.json()['promedio_valoracion'], 0)
        self.assertFalse(Opinion.objects.filter(id=opinion.id).exists())

    def test_ajax_bloquea_borrar_raiz_con_respuestas(self):
        opinion = Opinion.objects.create(
            usuario=self.autor,
            categoria='gastronomia',
            tarjeta_slug=self.tarjeta.slug,
            valoracion=5,
            comentario='Comentario con respuesta'
        )
        respuesta_opinion = Opinion.objects.create(
            usuario=self.otro_usuario,
            categoria='gastronomia',
            tarjeta_slug=self.tarjeta.slug,
            valoracion=1,
            comentario='Respuesta protegida',
            respuesta_a=opinion
        )
        self.client.force_login(self.autor)

        respuesta = self.client.post(
            reverse('eliminar_opinion', args=[opinion.id]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )

        self.assertEqual(respuesta.status_code, 409)
        self.assertFalse(respuesta.json()['success'])
        self.assertTrue(Opinion.objects.filter(id=opinion.id).exists())
        self.assertTrue(Opinion.objects.filter(id=respuesta_opinion.id).exists())

    def test_publicar_opinion_redirige_a_la_opinion_nueva(self):
        self.client.force_login(self.autor)

        respuesta = self.client.post(reverse('enviar_opinion'), {
            'categoria': 'gastronomia',
            'tarjeta_slug': self.tarjeta.slug,
            'valoracion': '5',
            'comentario': 'Una opinión de prueba'
        })

        opinion = Opinion.objects.get(comentario='Una opinión de prueba')
        detalle = self.client.get(
            reverse('gastronomia_detalle', args=[self.tarjeta.slug])
        )
        self.assertEqual(
            respuesta.url,
            reverse('gastronomia_detalle', args=[self.tarjeta.slug])
            + '#opinion-{}'.format(opinion.id)
        )
        self.assertContains(detalle, 'opinion-{}'.format(opinion.id))
