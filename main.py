from kivy.config import Config
# Configuración para que se vea bien en el móvil
Config.set('graphics', 'width', '360')
Config.set('graphics', 'height', '740')
Config.set('graphics', 'resizable', '0')

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.graphics import Color, Ellipse, Rectangle, RoundedRectangle, Line
from kivy.network.urlrequest import UrlRequest 
from datetime import datetime
import calendar
import json

# --- CONFIGURACIÓN DE TU PROYECTO VANTIX ---
FIREBASE_URL = "https://vantixagenda-default-rtdb.firebaseio.com/"

# --- COMPONENTES VISUALES ---

class NumeroRojo(ButtonBehavior, Label):
    def __init__(self, texto, abrir_callback, es_hoy=False, **kwargs):
        super().__init__(**kwargs)
        self.text = texto
        self.abrir_callback = abrir_callback
        self.font_size = '20sp'
        self.bold = True
        self.color = (0.9, 0.1, 0.1, 1) 
        if es_hoy: self.color = (0, 0.4, 1, 1)

    def on_release(self):
        app = App.get_running_app()
        screen = app.root.get_screen('main_calendar')
        if screen.fondo_click.size_hint == [0, 0]:
            self.abrir_callback(self.text)

class BotonMenuTresRayas(ButtonBehavior, BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = [0, 20, 0, 20]
        self.spacing = 5
        self.size_hint = (None, None)
        self.size = (40, 60)
        for _ in range(3):
            linea = Label(size_hint_y=None, height=3)
            with linea.canvas.before:
                Color(0, 0, 0, 1)
                self.rect = Rectangle(size=(30, 3), pos=(self.x, self.y))
            linea.bind(pos=self.actualizar_rayas, size=self.actualizar_rayas)
            self.add_widget(linea)

    def actualizar_rayas(self, instance, value):
        for child in self.children:
            with child.canvas.before:
                child.canvas.before.clear()
                Color(0, 0, 0, 1)
                Rectangle(pos=(self.x + 5, child.y), size=(30, 3))

class BotonCerrarCircularAzul(ButtonBehavior, FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (50, 50)
        with self.canvas.before:
            Color(0, 0.4, 1, 1) 
            self.circulo = Ellipse(size=self.size)
        self.label_x = Label(text="X", font_size='22sp', bold=True, color=(1,1,1,1),
                          pos_hint={'center_x': 0.5, 'center_y': 0.5})
        self.add_widget(self.label_x)
        self.bind(pos=self._update_graphics, size=self._update_graphics)

    def _update_graphics(self, instance, value):
        self.circulo.pos = instance.pos
        self.circulo.size = instance.size

class ElementoCircular(ButtonBehavior, BoxLayout):
    def __init__(self, texto, es_hoy=False, **kwargs):
        super().__init__(**kwargs)
        self.texto = texto
        self.size_hint = (None, None)
        self.size = (65, 65) 
        with self.canvas.before:
            if es_hoy: Color(0, 0.4, 1, 1)
            else: Color(0, 0.6, 1, 0.15)
            self.circ = Ellipse(size=self.size, pos=self.pos)
        self.add_widget(Label(text=texto, font_size='16sp', color=((1,1,1,1) if es_hoy else (0,0,0,1)), bold=True))
        self.bind(pos=self.actualizar_circulo, size=self.actualizar_circulo)

    def actualizar_circulo(self, *args):
        self.circ.pos = self.pos
        self.circ.size = self.size

# --- PANTALLAS ---

class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = FloatLayout()
        with layout.canvas.before:
            Color(0.95, 0.95, 0.95, 1)
            Rectangle(size=(3000, 3000), pos=(0,0))

        btn_cerrar_app = BotonCerrarCircularAzul(pos_hint={'right': 0.97, 'top': 0.97})
        btn_cerrar_app.bind(on_release=lambda x: App.get_running_app().stop())
        layout.add_widget(btn_cerrar_app)

        centro = BoxLayout(orientation='vertical', size_hint=(0.8, None), height=450,
                           pos_hint={'center_x': 0.5, 'center_y': 0.5}, spacing=15)
        
        centro.add_widget(Label(text="AGENDA PERSONAL", font_size='26sp', bold=True, 
                               color=(0, 0.4, 1, 1), size_hint_y=None, height=60))
        
        # Campos GRANDES para facilitar el uso
        self.correo = TextInput(hint_text="Correo electrónico", multiline=False, size_hint_y=None, height=60, font_size='20sp')
        self.password = TextInput(hint_text="Contraseña (8 dígitos)", password=True, multiline=False, size_hint_y=None, height=60, font_size='20sp')
        
        centro.add_widget(self.correo)
        centro.add_widget(self.password)

        self.lbl_mensaje = Label(text="Inicie sesión o cree cuenta", font_size='14sp', color=(0.4, 0.4, 0.4, 1), size_hint_y=None, height=30)
        centro.add_widget(self.lbl_mensaje)
        
        btn_entrar = Button(text="Iniciar Sesión", size_hint_y=None, height=60, background_color=(0,0.4,1,1), background_normal='', font_size='18sp')
        btn_entrar.bind(on_release=self.validar_acceso)
        centro.add_widget(btn_entrar)

        btn_crear_cuenta = Button(text="Crear cuenta nueva", size_hint_y=None, height=45, color=(0, 0.4, 1, 1), background_color=(0,0,0,0), font_size='16sp')
        btn_crear_cuenta.bind(on_release=self.crear_usuario)
        centro.add_widget(btn_crear_cuenta)

        layout.add_widget(centro)
        self.add_widget(layout)

    def crear_usuario(self, instance):
        email = self.correo.text.strip().replace(".", "_")
        contra = self.password.text
        if "@" in email and len(contra) == 8:
            datos = json.dumps({"password": contra})
            UrlRequest(f"{FIREBASE_URL}usuarios/{email}.json", req_body=datos, method='PUT', on_success=self.exito_registro)
        else:
            self.lbl_mensaje.text = "Correo inválido o clave corta"

    def exito_registro(self, req, res):
        self.lbl_mensaje.text = "¡Cuenta creada exitosamente!"
        self.lbl_mensaje.color = (0, 0.6, 0, 1)

    def validar_acceso(self, instance):
        email = self.correo.text.strip().replace(".", "_")
        UrlRequest(f"{FIREBASE_URL}usuarios/{email}.json", on_success=self.verificar_password)

    def verificar_password(self, req, res):
        if res and res.get("password") == self.password.text:
            App.get_running_app().user_email = self.correo.text.strip().replace(".", "_")
            self.manager.current = 'main_calendar'
        else:
            self.lbl_mensaje.text = "Datos incorrectos"
            self.lbl_mensaje.color = (1, 0, 0, 1)

class MainCalendarScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.hoy = datetime.now()
        self.mes_actual, self.anio_actual = self.hoy.month, self.hoy.year
        self.anio_menu = self.anio_actual 
        self.notas_locales = {}

        self.root_layout = FloatLayout()
        with self.root_layout.canvas.before:
            Color(0.92, 0.92, 0.92, 1) 
            Rectangle(size=(3000, 3000), pos=(0,0))

        self.main_container = BoxLayout(orientation='vertical', padding=[15, 15, 15, 15])
        self.dibujar_interfaz()
        self.root_layout.add_widget(self.main_container)

        self.fondo_click = Button(background_color=(0,0,0,0), size_hint=(0,0))
        self.fondo_click.bind(on_release=self.cerrar_menu)
        self.root_layout.add_widget(self.fondo_click)

        self.menu_lateral = FloatLayout(size_hint=(0.8, 1), x=-2000)
        with self.menu_lateral.canvas.before:
            Color(1, 1, 1, 1) 
            self.menu_bg = Rectangle(size=self.menu_lateral.size, pos=self.menu_lateral.pos)
        self.menu_lateral.bind(pos=self._update_menu_bg, size=self._update_menu_bg)
        self.dibujar_menu_anual()
        self.root_layout.add_widget(self.menu_lateral)

        self.ventana_nota = FloatLayout(size_hint=(1, 1))
        with self.ventana_nota.canvas.before:
            Color(0.92, 0.92, 0.92, 1)
            Rectangle(size=(3000, 3000), pos=(0,0))
            
        self.cuadro_verde = FloatLayout(size_hint=(0.9, 0.75), pos_hint={'center_x': 0.5, 'center_y': 0.45})
        with self.cuadro_verde.canvas.before:
            Color(0.85, 0.95, 0.85, 1)
            self.rect_verde = RoundedRectangle(size=self.cuadro_verde.size, pos=self.cuadro_verde.pos, radius=[15,])
            Color(0, 0.4, 1, 1) 
            self.borde_azul = Line(rounded_rectangle=(self.cuadro_verde.x, self.cuadro_verde.y, self.cuadro_verde.width, self.cuadro_verde.height, 15), width=1.5)
            
        self.cuadro_verde.bind(pos=self._update_rect_verde, size=self._update_rect_verde)
        
        self.campo_escribir = TextInput(hint_text="Escribir nota...", size_hint=(0.95, 0.95), 
                                       pos_hint={'center_x': 0.5, 'center_y': 0.5}, multiline=True,
                                       font_size='18sp', background_color=(0,0,0,0))
        
        self.cuadro_verde.add_widget(self.campo_escribir)
        self.ventana_nota.add_widget(self.cuadro_verde)
        btn_x_nota = BotonCerrarCircularAzul(pos_hint={'right': 0.97, 'top': 0.97})
        btn_x_nota.bind(on_release=self.cerrar_ventana_nota)
        self.ventana_nota.add_widget(btn_x_nota)

        self.add_widget(self.root_layout)

    def on_enter(self):
        user = App.get_running_app().user_email
        UrlRequest(f"{FIREBASE_URL}notas/{user}.json", on_success=self.cargar_notas_nube)

    def cargar_notas_nube(self, req, res):
        if res: 
            self.notas_locales = res
            self.dibujar_interfaz()

    def dibujar_interfaz(self):
        self.main_container.clear_widgets()
        header = FloatLayout(size_hint_y=0.12)
        btn_m = BotonMenuTresRayas(pos_hint={'center_y': 0.5, 'x': 0.01})
        btn_m.bind(on_release=self.abrir_menu)
        header.add_widget(btn_m)
        nombres = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        header.add_widget(Label(text=f"{nombres[self.mes_actual-1]} {self.anio_actual}", font_size='20sp', bold=True, color=(0,0.4,1,1), pos_hint={'center_x': 0.5, 'center_y': 0.5}))
        btn_salir = BotonCerrarCircularAzul(pos_hint={'right': 1.0, 'top': 1.0})
        btn_salir.bind(on_release=lambda x: setattr(self.manager, 'current', 'login'))
        header.add_widget(btn_salir)
        self.main_container.add_widget(header)
        grid = GridLayout(cols=7, spacing=5, size_hint_y=0.88)
        for d in ["Lu", "Ma", "Mi", "Ju", "Vi", "Sa", "Do"]: grid.add_widget(Label(text=d, color=(0,0,0,0.5), bold=True))
        for sem in calendar.monthcalendar(self.anio_actual, self.mes_actual):
            for dia in sem:
                if dia == 0: grid.add_widget(Label())
                else: 
                    es_hoy = (dia == self.hoy.day and self.mes_actual == self.hoy.month and self.anio_actual == self.hoy.year)
                    grid.add_widget(NumeroRojo(texto=str(dia), abrir_callback=self.abrir_ventana_nota, es_hoy=es_hoy))
        self.main_container.add_widget(grid)

    def abrir_ventana_nota(self, dia):
        self.dia_actual = f"{dia}_{self.mes_actual}_{self.anio_actual}"
        self.campo_escribir.text = self.notas_locales.get(self.dia_actual, "")
        if self.ventana_nota not in self.root_layout.children: self.root_layout.add_widget(self.ventana_nota)

    def cerrar_ventana_nota(self, *args):
        user = App.get_running_app().user_email
        texto = self.campo_escribir.text
        self.notas_locales[self.dia_actual] = texto
        
        # Sincronización con Firebase
        datos = json.dumps({self.dia_actual: texto})
        UrlRequest(f"{FIREBASE_URL}notas/{user}.json", req_body=datos, method='PATCH')
        
        if self.ventana_nota in self.root_layout.children: self.root_layout.remove_widget(self.ventana_nota)

    def dibujar_menu_anual(self):
        self.menu_lateral.clear_widgets()
        lbl_titulo = Label(text="Agenda Anual", font_size='22sp', bold=True, color=(0, 0.4, 1, 1), 
                           size_hint=(1, None), height=50, pos_hint={'center_x': 0.5, 'top': 0.95})
        self.menu_lateral.add_widget(lbl_titulo)
        
        nav_anio = BoxLayout(size_hint=(None, None), width=200, height=50, pos_hint={'center_x': 0.5, 'top': 0.88}, spacing=10)
        btn_p = Button(text="<", color=(0,0,0,1), background_color=(0,0,0,0), font_size='24sp', bold=True)
        btn_p.bind(on_release=lambda x: self.cambiar_anio_menu(-1))
        lbl_a = Label(text=str(self.anio_menu), font_size='22sp', bold=True, color=(0,0,0,1))
        btn_n = Button(text=">", color=(0,0,0,1), background_color=(0,0,0,0), font_size='24sp', bold=True)
        btn_n.bind(on_release=lambda x: self.cambiar_anio_menu(1))
        nav_anio.add_widget(btn_p); nav_anio.add_widget(lbl_a); nav_anio.add_widget(btn_n)
        self.menu_lateral.add_widget(nav_anio)
        
        grid = GridLayout(cols=3, spacing=15, size_hint=(None, None), width=240, height=320, 
                          pos_hint={'center_x': 0.5, 'top': 0.75}) 
        for i, m in enumerate(["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]):
            btn = ElementoCircular(texto=m, es_hoy=(i+1 == self.hoy.month and self.anio_menu == self.hoy.year))
            btn.bind(on_release=lambda x, idx=i+1: self.seleccionar_mes_anio(idx))
            grid.add_widget(btn)
        self.menu_lateral.add_widget(grid)

    def abrir_menu(self, *args): 
        self.fondo_click.size_hint = (1, 1)
        self.menu_lateral.x = 0
    def cerrar_menu(self, *args): 
        self.menu_lateral.x = -2000
        self.fondo_click.size_hint = (0, 0)
    def seleccionar_mes_anio(self, idx):
        self.mes_actual, self.anio_actual = idx, self.anio_menu
        self.dibujar_interfaz()
        self.cerrar_menu()
    def cambiar_anio_menu(self, delta):
        self.anio_menu += delta
        self.dibujar_menu_anual()
    def _update_menu_bg(self, instance, value): self.menu_bg.pos, self.menu_bg.size = instance.pos, instance.size
    def _update_rect_verde(self, instance, value): 
        self.rect_verde.pos, self.rect_verde.size = instance.pos, instance.size
        self.borde_azul.rounded_rectangle = (instance.x, instance.y, instance.width, instance.height, 15)

class AgendaApp(App):
    user_email = ""
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(MainCalendarScreen(name='main_calendar'))
        return sm

if __name__ == '__main__':
    AgendaApp().run()