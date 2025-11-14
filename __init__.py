"""
SIS3D Importer Plugin
"""

def classFactory(iface):
    from .sis3d_importer import SIS3DImporter
    return SIS3DImporter(iface)
