# -*- coding: utf-8 -*-
def classFactory(iface):
    from .plugin import QDrainPlugin
    return QDrainPlugin(iface)
