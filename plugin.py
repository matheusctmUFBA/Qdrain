# -*- coding: utf-8 -*-
import os
from qgis.PyQt.QtCore import Qt, QSize
from qgis.PyQt.QtWidgets import QAction, QMenu, QToolButton
from qgis.core import QgsApplication, QgsProject

from .provider import QDrainProvider
from .icons import obter_icone
from .core.config import carregar_config_projeto
from .core.i18n import tr
from .gui.config_dialog import QDrainConfigDialog
from .gui.numera_dock import QDrainMainDock
from .gui.perfil_dialog import QDrainPerfilDialog


class QDrainPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.provider = None
        self.menu = None
        self.toolbar = None
        self.dock = None
        self.actions = []

    def initGui(self):
        self.provider = QDrainProvider()
        QgsApplication.processingRegistry().addProvider(self.provider)

        self.menu = QMenu("&QDrain", self.iface.mainWindow().menuBar())
        self.iface.mainWindow().menuBar().addMenu(self.menu)

        self.toolbar = self.iface.addToolBar(tr("QDrain (Drenagem Pluvial)"))
        self.toolbar.setObjectName("QDrainToolbar")
        self.toolbar.setIconSize(QSize(24, 24))
        self.toolbar.setToolButtonStyle(Qt.ToolButtonIconOnly)

        self.add_action(
            tr("1. Configuracoes do Projeto (MDT, IDF ANA/SGB, Catalogos DNIT)"),
            self.abrir_configuracoes,
            icone="01_config.svg",
            add_toolbar=True
        )

        act_shp_all = self.add_action(
            tr("2. Gerar Todos os Shapefiles (.shp) do Projeto em uma Pasta..."),
            self.executar_gerar_todos_shapes,
            icone="02_gerar_shapes.svg",
            add_toolbar=False
        )
        act_shp_one = self.add_action(
            tr("Gerar Shapefile (.shp) Individual da Camada..."),
            self.executar_gerar_shape_individual,
            icone="02_gerar_shapes.svg",
            add_toolbar=False
        )
        btn_shp = QToolButton()
        btn_shp.setDefaultAction(act_shp_all)
        btn_shp.setPopupMode(QToolButton.MenuButtonPopup)
        menu_shp_btn = QMenu(btn_shp)
        menu_shp_btn.addAction(act_shp_all)
        menu_shp_btn.addAction(act_shp_one)
        btn_shp.setMenu(menu_shp_btn)
        self.toolbar.addWidget(btn_shp)

        self.add_action(
            tr("3. Calcular Cotas de Todos os Elementos pelo MDT (.tif/.ecw)"),
            self.executar_extracao_mdt,
            icone="03_mdt_cotas.svg",
            add_toolbar=True
        )

        sub_bacias = self.menu.addMenu(tr("4. Areas de Contribuicao (Catchments)"))
        act_cat_q = self.add_action(
            tr("4A. Delimitar Catchments Automaticamente (Modo Quadras + Ruas)"),
            lambda: self.executar_areas("quadras"),
            icone="04_catchment.svg",
            parent_menu=sub_bacias,
            add_toolbar=False
        )
        act_cat_r = self.add_action(
            tr("4B. Delimitar Catchments Automaticamente (Modo Apenas Relevo / MDT)"),
            lambda: self.executar_areas("relevo"),
            icone="04_catchment.svg",
            parent_menu=sub_bacias,
            add_toolbar=False
        )
        act_cat_m = self.add_action(
            tr("4C. Desenhar Catchment a Mao Livre (Poligono)"),
            self.executar_catchment_manual,
            icone="04_catchment.svg",
            parent_menu=sub_bacias,
            add_toolbar=False
        )
        btn_cat = QToolButton()
        btn_cat.setDefaultAction(act_cat_q)
        btn_cat.setPopupMode(QToolButton.MenuButtonPopup)
        menu_cat_btn = QMenu(btn_cat)
        menu_cat_btn.addAction(act_cat_q)
        menu_cat_btn.addAction(act_cat_r)
        menu_cat_btn.addAction(act_cat_m)
        btn_cat.setMenu(menu_cat_btn)
        self.toolbar.addWidget(btn_cat)

        self.add_action(
            tr("5. Abrir Tabela de Atributos da Rede de Galerias e Canaletas"),
            self.abrir_tabela_galerias,
            icone="05_tabela.svg",
            add_toolbar=True
        )
        self.add_action(
            tr("6. Dimensionar Rede (Galerias, Canaletas, Descidas em Degraus, Bocas e PVs DNIT)"),
            self.executar_dimensionamento,
            icone="06_dimensionar.svg",
            add_toolbar=True
        )
        self.add_action(
            tr("7. Simular Hidrodinamica SWMM (Motor Embutido - Sem .exe Externo)"),
            self.executar_swmm,
            icone="07_swmm.svg",
            add_toolbar=True
        )

        self.toolbar.addSeparator()
        self.menu.addSeparator()

        self.add_action(
            tr("8. Abrir/Ocultar Painel Lateral QDrain (Dock)"),
            self.alternar_dock,
            icone="08_dock.svg",
            add_toolbar=True
        )
        self.add_action(
            tr("9. Numerar Rede Topologicamente (Montante -> Jusante) e Interligar Estruturas"),
            self.executar_numeracao,
            icone="09_numerar.svg",
            add_toolbar=True
        )

        self.toolbar.addSeparator()
        self.menu.addSeparator()

        self.add_action(
            tr("10. Perfil Longitudinal da Rede"),
            self.abrir_perfil,
            icone="10_perfil.svg",
            add_toolbar=True
        )
        self.add_action(
            tr("11. Parametros Hidrologicos / Curva IDF e Hietograma SWMM"),
            self.abrir_configuracoes,
            icone="11_hidrograma.svg",
            add_toolbar=True
        )
        self.add_action(
            tr("12. Exportar Perfil e Planta para AutoCAD (.DXF)"),
            self.abrir_perfil,
            icone="12_dxf.svg",
            add_toolbar=True
        )
        self.add_action(
            tr("13. Exportar Planilha de Quantitativos por DN e Orcamento (.CSV)"),
            self.exportar_planilha,
            icone="13_dn_orcamento.svg",
            add_toolbar=True
        )

        self.abrir_dock()

    def add_action(self, text, callback, icone="01_config.svg", parent_menu=None, add_toolbar=False):
        act = QAction(obter_icone(self.plugin_dir, icone), text, self.iface.mainWindow())
        act.setToolTip(text)
        act.triggered.connect(callback)
        (parent_menu or self.menu).addAction(act)
        if add_toolbar:
            self.toolbar.addAction(act)
        self.actions.append(act)
        return act

    def abrir_dock(self):
        if self.dock is None:
            self.dock = QDrainMainDock(self.iface, self.plugin_dir)
            self.iface.addDockWidget(Qt.RightDockWidgetArea, self.dock)
        self.dock.show()

    def alternar_dock(self):
        if self.dock is None:
            self.abrir_dock()
        elif self.dock.isVisible():
            self.dock.hide()
        else:
            self.dock.show()

    def abrir_configuracoes(self):
        dlg = QDrainConfigDialog(self.iface, self.plugin_dir)
        if dlg.exec_():
            # Recria o dock para aplicar imediatamente eventual troca de idioma
            if self.dock is not None:
                self.iface.removeDockWidget(self.dock)
                self.dock.deleteLater()
                self.dock = None
                self.abrir_dock()

    def executar_gerar_todos_shapes(self):
        self.abrir_dock()
        self.dock.acao_gerar_todos_shapefiles()

    def executar_gerar_shape_individual(self):
        self.abrir_dock()
        self.dock.acao_gerar_shapefile_individual()

    def executar_extracao_mdt(self):
        self.abrir_dock()
        self.dock.acao_extrair_mdt()

    def executar_areas(self, modo):
        self.abrir_dock()
        self.dock.acao_gerar_areas(modo)

    def executar_catchment_manual(self):
        self.abrir_dock()
        self.dock.acao_criar_ou_desenhar_catchment_manual()

    def abrir_tabela_galerias(self):
        cfg = carregar_config_projeto()
        lyr = QgsProject.instance().mapLayer(cfg.get("layer_galerias_id", ""))
        if lyr:
            self.iface.showAttributeTable(lyr)
        else:
            self.abrir_dock()

    def executar_numeracao(self):
        self.abrir_dock()
        self.dock.acao_numerar_rede()

    def executar_dimensionamento(self):
        self.abrir_dock()
        self.dock.acao_dimensionar()

    def executar_swmm(self):
        self.abrir_dock()
        self.dock.acao_rodar_swmm()

    def abrir_perfil(self):
        dlg = QDrainPerfilDialog(self.iface)
        dlg.exec_()

    def exportar_planilha(self):
        self.abrir_dock()
        self.dock.acao_exportar_planilha()

    def unload(self):
        if self.provider:
            QgsApplication.processingRegistry().removeProvider(self.provider)
        if self.dock:
            self.iface.removeDockWidget(self.dock)
        if self.menu:
            self.iface.mainWindow().menuBar().removeAction(self.menu.menuAction())
        if self.toolbar:
            del self.toolbar
