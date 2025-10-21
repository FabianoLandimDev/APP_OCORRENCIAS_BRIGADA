# Nome_do _programa: APP_OCORRÊNCIAS_BRIGADA
#
# site: https://github.com/FabianoLandimDev/APP_OCORRÊNCIAS_BRIGADA
#
# Autor: Fabiano Landim <landimfabiano01@gmail.com>
#
# Manutenção: Fabiano Landim <landimfabiano01@gmail.com>
#
# ESCOPO:
# O Programa consiste em uma Interface Gráfica, desenvolvida com a Biblioteca do Python(KIVY).
# O intuito do APP é auxiliar a equipe de BRIGADISTAS PROFISSIONAIS lotados no Terminal Rodoviário Miguel Mansur, na cidade de Juiz de Fora.
#
# Histórico:
#
# v1.0.0_2025-10-21, Fabiano Landim:
# - Versão Inicial do Programa.
#
# Licença: MIT
#
#
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserIconView
from kivy.metrics import dp
from kivy.core.window import Window

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

from PIL import Image
import os, json, datetime


PDF_PATH = "ocorrencia_gerada.pdf"
COUNTER_FILE = "contador.json"

# Caminhos fixos das logos
LOGO_BRIGADA = os.path.join("imagens", "logoBrigada.jpeg")
LOGO_AMD = os.path.join("imagens", "amd_Services.png")

KV = '''
<RootWidget>:
    orientation: 'vertical'
    padding: dp(8)
    spacing: dp(8)

        # Top bar azul/vermelho com título e versão
    BoxLayout:
        size_hint_y: None
        height: dp(70)
        canvas.before:
            Color:
                rgba: 0.07, 0.35, 0.8, 1  # azul
            Rectangle:
                pos: self.pos
                size: (self.width * 0.5, self.height)
            Color:
                rgba: 0.8, 0.07, 0.07, 1  # vermelho
            Rectangle:
                pos: (self.x + self.width * 0.5, self.y)
                size: (self.width * 0.5, self.height)

        # Parte esquerda: botões
        BoxLayout:
            padding: dp(8)
            spacing: dp(8)
            size_hint_x: 0.7
            Button:
                text: 'Adicionar Imagens'
                size_hint_x: None
                width: dp(150)
                on_release: root.open_filechooser()
            Button:
                text: 'Gerar PDF'
                size_hint_x: None
                width: dp(120)
                on_release: root.generate_pdf()
            Button:
                text: 'Limpar Formulário'
                size_hint_x: None
                width: dp(140)
                on_release: root.clear_form()
            Button:
                text: 'Encerrar'
                size_hint_x: None
                width: dp(90)
                on_release: app.stop()

        # Parte direita: título e versão
        BoxLayout:
            orientation: 'vertical'
            size_hint_x: 0.3
            padding: dp(5)
            Label:
                text: "[b]GERADOR DE OCORRÊCIAS[/b]"
                markup: True
                color: 1, 1, 1, 1
                font_size: '18sp'
            Label:
                text: "[color=FFFFFF]v1.0.0_2025-10-21[/color] - [color=FFFFFF]Fabiano Landim[/color]"
                markup: True
                font_size: '12sp'
                halign: 'center'
                valign: 'middle'


    # Área do formulário (fundo cinza chumbo)
    ScrollView:
        canvas.before:
            Color:
                rgba: 0.18, 0.18, 0.18, 1  # cinza chumbo
            Rectangle:
                pos: self.pos
                size: self.size

        GridLayout:
            id: form
            cols: 2
            spacing: dp(6)
            size_hint_y: None
            height: self.minimum_height
            padding: dp(10)

            # Ajuste de cor dos textos
            Label:
                color: 1, 1, 1, 1
            TextInput:
                background_color: (0.9, 0.9, 0.9, 1)
                foreground_color: (0, 0, 0, 1)
'''

class RootWidget(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.fields = {}
        self.images = []
        self.build_form()

    # Gerar número automático
    def get_next_occurrence_number(self):
        year = datetime.date.today().year
        number = 1
        if os.path.exists(COUNTER_FILE):
            try:
                with open(COUNTER_FILE, 'r') as f:
                    data = json.load(f)
                number = data.get('last', 0) + 1
            except Exception:
                number = 1
        with open(COUNTER_FILE, 'w') as f:
            json.dump({'last': number}, f)
        return f"{number:04d}/{year}"

    # Construção do formulário
    def add_section_title(self, title):
        lbl = Label(
        text=f"[color=FFD700][b]{title}[/b][/color]",
        markup=True,
        size_hint_y=None,
        height=dp(40)
        )
        self.ids.form.add_widget(lbl)
        self.ids.form.add_widget(Label(text="", size_hint_y=None, height=dp(40)))

    def add_field(self, name, multiline=False, height_dp=30):
        lbl = Label(text=name, size_hint_y=None, height=dp(30))
        ti = TextInput(multiline=multiline, size_hint_y=None, height=dp(height_dp))
        self.ids.form.add_widget(lbl)
        self.ids.form.add_widget(ti)
        self.fields[name] = ti

    def build_form(self):
        form = self.ids.form
        form.clear_widgets()

        self.add_section_title("REGISTRO DE OCORRÊNCIA")
        self.add_field("OCORRÊNCIA")

        self.add_section_title("INFORMAÇÕES DA OCORRÊNCIA")
        for f in [
            "DATA OCORRÊNCIA", "HORA OCORRÊNCIA", "HORA DE TÉRMINO DE ATENDIMENTO",
            "EQUIPE DE BOMBEIRO", "SUP. RODOVIÁRIA",
            "RESPONSÁVEL PELO CHAMADO (AMD)", "RESPONSÁVEL PELO CHAMADO (CLIENTE)"
        ]:
            self.add_field(f)

        self.add_section_title("SOLICITAÇÃO DE APOIO EXTERNO")
        for f in [
            "ÓRGÃO / TELEFONE", "HORÁRIO CHEGADA", "HORÁRIO SAÍDA",
            "DADOS DA EQUIPE DE APOIO", "INFORMAÇÕES DO VEÍCULO", "OBSERVAÇÃO"
        ]:
            self.add_field(f)

        self.add_section_title("DESCRIÇÃO DA EQUIPE DE ATENDIMENTO / OCORRÊNCIA")
        for f in ["LOCAL DA OCORRÊNCIA", "INTERNO / EXTERNO", "NOME DO(S) BOMBEIROS", "ASSINARURA(S) "]:
            self.add_field(f)

        self.add_section_title("RESUMO DA OCORRÊNCIA")
        self.add_field("Descreva a Ocorrência ->", multiline=True, height_dp=200)

    # Limpar formulário
    def clear_form(self):
        for ti in self.fields.values():
            ti.text = ''
        self.images.clear()
        Popup(title='Formulário Limpo',
              content=Label(text='Todos os campos e imagens foram apagados.'),
              size_hint=(0.6, 0.3)).open()

    # Escolher imagens
    def open_filechooser(self):
        layout = BoxLayout(orientation='vertical', spacing=10)
        fc = FileChooserIconView(filters=['*.png', '*.jpg', '*.jpeg'])
        btn_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=10)

        btn_confirm = Button(text='Confirmar Seleção')
        btn_cancel = Button(text='Cancelar')

        popup = Popup(title='Selecionar Imagens', content=layout, size_hint=(0.9, 0.9))

        def confirm_selection(_):
            selected_files = fc.selection
            if selected_files:
                for path in selected_files:
                    if os.path.exists(path):
                        self.images.append(path)
            popup.dismiss()
            Popup(title='Imagens adicionadas',
                  content=Label(text=f'{len(selected_files)} imagem(ns) selecionada(s).'),
                  size_hint=(0.6, 0.3)).open()

        btn_confirm.bind(on_release=confirm_selection)
        btn_cancel.bind(on_release=lambda _: popup.dismiss())

        btn_layout.add_widget(btn_confirm)
        btn_layout.add_widget(btn_cancel)

        layout.add_widget(fc)
        layout.add_widget(btn_layout)
        popup.open()

    # Gerar PDF
    def generate_pdf(self):
        try:
            c = canvas.Canvas(PDF_PATH, pagesize=A4)
            width, height = A4
            y = height - 20 * mm

            # Cabeçalho com logos automáticas
            num_ocorr = self.get_next_occurrence_number()
            data_hoje = datetime.date.today().strftime('%d/%m/%Y')

            c.setFillColorRGB(0.95, 0.95, 0.95)
            c.rect(20*mm, y-30*mm, width-40*mm, 30*mm, fill=1)

            # Inserir logos
            logo_max_height = 20 * mm
            # Definir a linha de base Y para o topo das logos (por exemplo, 25mm da borda superior da página)
            base_y = y - 1 * mm  # Ajuste este valor para posicionar o topo das logos onde desejar

            def draw_logo(path, x, base_y):
                try:
                    if os.path.exists(path):
                        pil_img = Image.open(path)
                        orig_w, orig_h = pil_img.size
                        scale = min(logo_max_height / orig_h, (40*mm) / orig_w, 1.0)
                        w, h = orig_w * scale, orig_h * scale
                        c.drawImage(ImageReader(pil_img), x, base_y - h, width=w, height=h, mask='auto')
                except Exception as e:
                    print(f"Erro ao desenhar logo {path}: {e}")

            # Posicionar as logos com o topo alinhado à base_y
            # Ajuste os valores de X conforme necessário para o espaçamento desejado
            draw_logo(LOGO_BRIGADA, 35*mm - 6*mm, base_y)
            draw_logo(LOGO_AMD, width - 35*mm - 11*mm, base_y)

            # Título
            c.setFillColor(colors.black)
            c.setFont('Helvetica-Bold', 12)
            c.drawCentredString(width/2, y-8*mm, 'Terminal Rodoviário Miguel Mansur')
            c.setFont('Helvetica', 10)
            c.drawCentredString(width/2, y-13*mm, 'Juiz de Fora - Minas Gerais')
            c.drawCentredString(width/2, y-18*mm, 'Boletim Interno de Ocorrências da Brigada de Emergência')
            c.drawCentredString(width/2, y-23*mm, 'Contato: sarah.faustino@amdservices.com.br')

            c.setFont('Helvetica-Bold', 10)
            c.drawString(25*mm, y-25*mm, f'Data: {data_hoje}')
            c.drawRightString(width-25*mm, y-25*mm, f'Registro Nº: {num_ocorr}')

            y -= 35 * mm

            c.setFont('Helvetica-Bold', 10)
            c.drawString(25*mm, y, f"Ocorrência: {self.fields['OCORRÊNCIA'].text}")
            y -= 10 * mm

            def section(title):
                nonlocal y
                c.setFillColorRGB(255, 0, 0)
                c.rect(20*mm, y-7*mm, width-40*mm, 7*mm, fill=1)
                c.setFillColor(colors.white)
                c.setFont("Helvetica-Bold", 11)
                c.drawString(25*mm, y-5*mm, title)
                y -= 10 * mm
                c.setFillColor(colors.black)
                c.setFont("Helvetica", 10)

            def write_field(label, value):
                nonlocal y
                if y < 25*mm:
                    c.showPage()
                    y = height - 20 * mm
                c.drawString(25*mm, y, f"{label}: {value}")
                y -= 6*mm

            # Campos
            section("INFORMAÇÕES DA OCORRÊNCIA")
            for f in [
                "DATA OCORRÊNCIA", "HORA OCORRÊNCIA", "HORA DE TÉRMINO DE ATENDIMENTO",
                "EQUIPE DE BOMBEIRO", "SUP. RODOVIÁRIA",
                "RESPONSÁVEL PELO CHAMADO (AMD)", "RESPONSÁVEL PELO CHAMADO (CLIENTE)"
            ]:
                write_field(f, self.fields[f].text)

            section("SOLICITAÇÃO DE APOIO EXTERNO")
            for f in [
                "ÓRGÃO / TELEFONE", "HORÁRIO CHEGADA", "HORÁRIO SAÍDA",
                "DADOS DA EQUIPE DE APOIO", "INFORMAÇÕES DO VEÍCULO", "OBSERVAÇÃO"
            ]:
                write_field(f, self.fields[f].text)

            section("DESCRIÇÃO DA EQUIPE DE ATENDIMENTO / OCORRÊNCIA")
            for f in ["LOCAL DA OCORRÊNCIA", "INTERNO / EXTERNO", "NOME DO(S) BOMBEIROS", "ASSINARURA(S) "]:
                write_field(f, self.fields[f].text)

            section("RESUMO DA OCORRÊNCIA")
            resumo = self.fields["Descreva a Ocorrência ->"].text.strip().splitlines()
            for ln in resumo:
                if y < 25*mm:
                    c.showPage()
                    y = height - 20 * mm
                c.drawString(25*mm, y, ln)
                y -= 6*mm

            # Imagens (3 por linha)
            if self.images:
                section("IMAGENS")
                margin_x = 25 * mm
                gap = 8 * mm
                max_img_width = (width - 2 * margin_x - 2 * gap) / 3
                max_img_height = 70 * mm
                img_num = 1
                i = 0
                while i < len(self.images):
                    row = self.images[i:i+3]
                    y_row = y
                    max_h = 0
                    x = margin_x
                    for path in row:
                        try:
                            pil = Image.open(path)
                            ow, oh = pil.size
                            scale = min(max_img_width / ow, max_img_height / oh, 1.0)
                            w, h = ow * scale, oh * scale
                            if y_row - h - 15*mm < 20*mm:
                                c.showPage()
                                y = height - 20 * mm
                                section("IMAGENS")
                                y_row = y
                            c.drawImage(ImageReader(pil), x, y_row - h, width=w, height=h, mask='auto')
                            c.setFont("Helvetica-Oblique", 9)
                            c.drawString(x, y_row - h - 5*mm, f"Imagem {img_num}")
                            img_num += 1
                            x += w + gap
                            max_h = max(max_h, h)
                        except Exception as e:
                            print(f"Erro imagem: {e}")
                    y -= max_h + 20*mm
                    i += 3

            c.save()
            Popup(title='Sucesso', content=Label(text=f'PDF gerado em: {os.path.abspath(PDF_PATH)}'),
                  size_hint=(0.8, 0.4)).open()
        except Exception as e:
            Popup(title='Erro', content=Label(text=str(e)), size_hint=(0.8, 0.4)).open()

class OcorrenciaApp(App):
    def build(self):
        Window.size = (900, 700)
        Window.clearcolor = (0.95, 0.95, 0.95, 1)
        self.title = "Ocorrência"  # Título da janela
        Builder.load_string(KV)
        return RootWidget()

if __name__ == '__main__':
    OcorrenciaApp().run()
