# -*- coding: utf-8 -*-
import os
from qgis.PyQt.QtGui import QIcon, QPixmap, QPainter
from qgis.PyQt.QtSvg import QSvgRenderer
from qgis.PyQt.QtCore import Qt


def obter_icone(plugin_dir: str, nome_arquivo: str) -> QIcon:
    caminho = os.path.join(plugin_dir, "icons", nome_arquivo)
    if not os.path.exists(caminho):
        return QIcon()
    renderer = QSvgRenderer(caminho)
    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)
