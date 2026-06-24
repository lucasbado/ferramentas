import sys
import os
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFileDialog,
    QComboBox,
    QMessageBox,
    QTabWidget,
    QLineEdit,
)
from PySide6.QtCore import Qt
from PIL import Image
import yt_dlp


class ConversorMultimidia(QWidget):
    def __init__(self):
        super().__init__()
        self.caminhos_imagens = []
        self.pasta_destino = os.getcwd()
        self.configurar_interface()

    def configurar_interface(self):
        self.setWindowTitle("Canivete Suíço de Mídia")
        self.resize(450, 320)

        layout_principal = QVBoxLayout()

        # ================= SEÇÃO GLOBAL: PASTA DE DESTINO =================
        layout_destino = QHBoxLayout()
        lbl_destino = QLabel("Salvar em:")
        lbl_destino.setStyleSheet("font-weight: bold;")

        self.input_destino = QLineEdit(self.pasta_destino)
        self.input_destino.setReadOnly(True)
        self.input_destino.setStyleSheet("background-color: #f0f0f0; color: #333;")

        btn_alterar_destino = QPushButton("Alterar...")
        btn_alterar_destino.clicked.connect(self.alterar_pasta_destino)

        layout_destino.addWidget(lbl_destino)
        layout_destino.addWidget(self.input_destino)
        layout_destino.addWidget(btn_alterar_destino)

        layout_principal.addLayout(layout_destino)
        # =================================================================

        # Criação das Abas
        abas = QTabWidget()

        aba_imagens = QWidget()
        aba_youtube = QWidget()

        self.configurar_aba_imagens(aba_imagens)
        self.configurar_aba_youtube(aba_youtube)

        abas.addTab(aba_imagens, "📷 Imagens (Lote)")
        abas.addTab(aba_youtube, "🎥 YouTube")

        layout_principal.addWidget(abas)
        self.setLayout(layout_principal)

    def alterar_pasta_destino(self):
        pasta = QFileDialog.getExistingDirectory(
            self, "Selecionar Pasta de Destino", self.pasta_destino
        )
        if pasta:
            self.pasta_destino = pasta
            self.input_destino.setText(pasta)

    # ================= ABA DE IMAGENS =================
    def configurar_aba_imagens(self, aba):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_info_img = QLabel("Nenhuma imagem selecionada")
        self.lbl_info_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_info_img.setStyleSheet("color: gray; margin-bottom: 10px;")
        layout.addWidget(self.lbl_info_img)

        btn_selecionar = QPushButton("Selecionar Imagens")
        btn_selecionar.clicked.connect(self.selecionar_imagens)
        btn_selecionar.setMinimumHeight(40)
        layout.addWidget(btn_selecionar)

        self.combo_formato_img = QComboBox()
        self.combo_formato_img.addItems(["WEBP", "JPG", "PNG", "TIFF", "BMP", "ICO"])
        self.combo_formato_img.setMinimumHeight(30)
        layout.addWidget(self.combo_formato_img)

        btn_converter = QPushButton("Converter Todas")
        btn_converter.clicked.connect(self.converter_imagens)
        btn_converter.setMinimumHeight(40)
        btn_converter.setStyleSheet("font-weight: bold;")
        layout.addWidget(btn_converter)

        aba.setLayout(layout)

    def selecionar_imagens(self):
        caminhos, _ = QFileDialog.getOpenFileNames(
            self,
            "Selecione as Imagens",
            "",
            "Imagens (*.png *.jpg *.jpeg *.webp *.bmp *.ico *.tiff *.tif)",
        )
        if caminhos:
            self.caminhos_imagens = caminhos
            self.lbl_info_img.setText(f"{len(caminhos)} imagem(ns) pronta(s)!")
            self.lbl_info_img.setStyleSheet("color: black; margin-bottom: 10px;")

    def converter_imagens(self):
        if not self.caminhos_imagens:
            QMessageBox.warning(self, "Atenção", "Selecione as imagens primeiro!")
            return

        formato_destino = self.combo_formato_img.currentText().lower()
        sucessos = 0

        for caminho in self.caminhos_imagens:
            try:
                nome_arquivo = os.path.basename(caminho)
                nome_base = os.path.splitext(nome_arquivo)[0]
                caminho_destino = os.path.join(
                    self.pasta_destino, f"{nome_base}.{formato_destino}"
                )

                img = Image.open(caminho)

                if formato_destino in ["jpg", "jpeg"] and img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")

                img.save(caminho_destino)
                sucessos += 1
            except Exception as e:
                print(f"Erro ao converter {caminho}: {e}")

        QMessageBox.information(
            self,
            "Concluído",
            f"{sucessos} de {len(self.caminhos_imagens)} imagens salvas!",
        )
        self.caminhos_imagens = []
        self.lbl_info_img.setText("Nenhuma imagem selecionada")
        self.lbl_info_img.setStyleSheet("color: gray;")

    # ================= ABA DO YOUTUBE =================
    def configurar_aba_youtube(self, aba):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_instrucao = QLabel("Cole o link do vídeo do YouTube abaixo:")
        layout.addWidget(lbl_instrucao)

        self.input_link = QLineEdit()
        self.input_link.setPlaceholderText("https://www.youtube.com/watch?v=...")
        self.input_link.setMinimumHeight(30)
        layout.addWidget(self.input_link)

        # Dropdown atualizado com os formatos extra
        self.combo_formato_yt = QComboBox()
        self.combo_formato_yt.addItems([
            "MP4 (Vídeo + Áudio)", 
            "MP3 (Áudio 320kbps)", 
            "M4A (Áudio AAC Leve)", 
            "WAV (Áudio Estúdio Sem Compressão)", 
            "FLAC (Áudio Lossless Sem Perdas)"
        ])
        self.combo_formato_yt.setMinimumHeight(30)
        layout.addWidget(self.combo_formato_yt)

        self.btn_baixar = QPushButton("Baixar")
        self.btn_baixar.clicked.connect(self.baixar_video)
        self.btn_baixar.setMinimumHeight(40)
        self.btn_baixar.setStyleSheet(
            "font-weight: bold; background-color: #d9534f; color: white;"
        )
        layout.addWidget(self.btn_baixar)

        self.lbl_status_yt = QLabel("")
        self.lbl_status_yt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_status_yt)

        aba.setLayout(layout)

    def baixar_video(self):
        # 1. Capturar o que o usuário digitou na tela (Isso estava faltando!)
        url = self.input_link.text().strip()
        formato_texto = self.combo_formato_yt.currentText()
        caminho_saida = os.path.join(self.pasta_destino, '%(title)s.%(ext)s')

        if not url:
            QMessageBox.warning(self, "Atenção", "Cole o link do YouTube primeiro!")
            return

        # Atualiza a interface avisando que começou
        self.lbl_status_yt.setText("Baixando... Aguarde!")
        self.lbl_status_yt.setStyleSheet("color: blue;")
        QApplication.processEvents() # Força a tela a atualizar antes do download travar o app

        # 2. Descobrir onde o executável ou script está rodando
        if getattr(sys, 'frozen', False):
            pasta_base = os.path.dirname(sys.executable)
        else:
            pasta_base = os.path.dirname(os.path.abspath(__file__))

        ydl_opts = {
            'outtmpl': caminho_saida,
            'noplaylist': True,
            'quiet': True,
            'nocheckcertificate': True,
            'extractor_args': {'youtube': ['player_client=android,ios,web']},
            'ffmpeg_location': pasta_base, 
        }

        # 3. Lógica dinâmica de formato
        if "MP4" in formato_texto:
            ydl_opts['format'] = 'best[ext=mp4]/best'
        else:
            ydl_opts['format'] = 'bestaudio/best'
            
            codec_destino = 'mp3'
            if "M4A" in formato_texto:
                codec_destino = 'm4a'
            elif "WAV" in formato_texto:
                codec_destino = 'wav'
            elif "FLAC" in formato_texto:
                codec_destino = 'flac'

            postprocessor = {
                'key': 'FFmpegExtractAudio',
                'preferredcodec': codec_destino,
            }
            
            if codec_destino == 'mp3':
                postprocessor['preferredquality'] = '320'
                
            ydl_opts['postprocessors'] = [postprocessor]

        # 4. Executar o download
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                
            self.lbl_status_yt.setText("Download concluído!")
            self.lbl_status_yt.setStyleSheet("color: green;")
            QMessageBox.information(self, "Sucesso", f"Arquivo salvo com sucesso em:\n{self.pasta_destino}")
            self.input_link.clear()
            
        except Exception as e:
            self.lbl_status_yt.setText("Erro no download.")
            self.lbl_status_yt.setStyleSheet("color: red;")
            QMessageBox.critical(self, "Erro", f"Detalhes do erro:\n{e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    janela = ConversorMultimidia()
    janela.show()
    sys.exit(app.exec())