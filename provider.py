# -*- coding: utf-8 -*-
from qgis.core import QgsProcessingProvider
from .algs.areas_contribuicao import AreasContribuicaoAlgorithm
from .algs.dimensiona_galerias import DimensionaGaleriasAlgorithm
from .core.i18n import tr


class QDrainProvider(QgsProcessingProvider):
    def loadAlgorithms(self):
        self.addAlgorithm(AreasContribuicaoAlgorithm())
        self.addAlgorithm(DimensionaGaleriasAlgorithm())

    def id(self):
        return "qdrain"

    def name(self):
        return tr("QDrain (Drenagem Pluvial)")

    def longName(self):
        return self.name()
