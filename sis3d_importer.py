"""
SIS3D Importer - Plugin QGIS
Importe des fichiers SIS3D d'assainissement dans QGIS
"""

import os
import re

from qgis.core import (
    Qgis,
    QgsFeature,
    QgsField,
    QgsFields,
    QgsGeometry,
    QgsMessageLog,
    QgsProject,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction, QFileDialog, QMessageBox
from shapely import wkt
from shapely.geometry import LineString, Point, Polygon


class SIS3DImporter:
    """Plugin QGIS pour importer des fichiers SIS3D"""

    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)

    def initGui(self):
        """Création de l'interface du plugin"""

        icon_path = os.path.join(self.plugin_dir, "icon.svg")
        icon = QIcon(icon_path) if os.path.exists(icon_path) else QIcon()

        self.action = QAction(
            icon,  # <-- add icon here
            "Importer fichier SIS3D",
            self.iface.mainWindow(),
        )
        self.action.triggered.connect(self.run)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("&SIS3D Importer", self.action)

    def unload(self):
        """Nettoyage lors de la désactivation"""
        self.iface.removePluginMenu("&SIS3D Importer", self.action)
        self.iface.removeToolBarIcon(self.action)

    def run(self):
        """Fonction principale - ouvre le dialogue de sélection"""
        filename, _ = QFileDialog.getOpenFileName(
            self.iface.mainWindow(),
            "Sélectionner un fichier SIS3D",
            "",
            "Fichiers SIS3D (*.asc *.txt);;Tous les fichiers (*.*)",
        )

        if filename:
            self.import_sis3d(filename)

    def parse_sis3d_file(self, filepath):
        """Parse un fichier SIS3D et extrait les données"""

        with open(filepath, encoding="latin-1") as f:
            content = f.read()

        chambres = []
        conduites = []
        tampons = []
        equipements_point = []
        equipements_3d = []
        departs_conduites = []

        # Parser les sections
        sections = re.split(r"\n(?=;(?:9 \d+,AS_S3D_CHAMBRE|6 \d+,))", content)

        for section in sections:
            # CHAMBRES
            if "AS_S3D_CHAMBRE" in section:
                match = re.search(r"AS_S3D_CHAMBRE,([^;]+)", section)
                if match:
                    chambre_id = match.group(1)
                    coords_match = re.findall(r"(\d{10}),(\d{10}),(\d+),", section)
                    if coords_match:
                        coords = []
                        for x, y, z in coords_match:
                            x_m, y_m, z_m = (
                                float(x) / 1000,
                                float(y) / 1000,
                                float(z) / 1000,
                            )
                            coords.append((x_m, y_m, z_m))

                        attrs = {"identifiant": chambre_id}

                        hauteur = re.search(r"2HAUTEUR,NG\d+,(\d+)", section)
                        if hauteur:
                            attrs["hauteur"] = int(hauteur.group(1))

                        materiau = re.search(r"2MATERIAU,NG\d+,([^;]+)", section)
                        if materiau:
                            attrs["materiau"] = materiau.group(1)

                        forme = re.search(r"2FORME,NG\d+,([^;]+)", section)
                        if forme:
                            attrs["forme"] = forme.group(1)

                        cheminee = re.search(r"2CHEMINEE,NG\d+,([^;]+)", section)
                        if cheminee:
                            attrs["cheminee"] = cheminee.group(1)

                        if len(coords) >= 3:
                            attrs["geometry"] = Polygon(coords[:-1])
                            chambres.append(attrs)

            # CONDUITES
            elif "AS_S3D_DEPART_CONDUITE" in section:
                match = re.search(r"AS_S3D_CONDUITE,([^;]+)", section)
                if match:
                    conduite_id = match.group(1)
                    print(section)
                    coords_match = re.findall(r"(\d{10}),(\d{10}),(\d+),", section)
                    if coords_match:
                        coords = []
                        for x, y, z in coords_match:
                            x_m, y_m, z_m = (
                                float(x) / 1000,
                                float(y) / 1000,
                                float(z) / 1000,
                            )
                            coords.append((x_m, y_m, z_m))

                        attrs = {"identifiant": conduite_id}

                        rang = re.search(r"2RANG,NG\d+,([^;]+)", section)
                        if rang:
                            attrs["rang"] = rang.group(1)

                        reseau = re.search(r"2RESEAU,NG\d+,([^;]+)", section)
                        if reseau:
                            attrs["reseau"] = reseau.group(1)

                        profil = re.search(r"2PROFIL,NG\d+,([^;]+)", section)
                        if profil:
                            attrs["profil"] = profil.group(1)

                        dimensions = re.search(r"2DIMENSIONS,NG\d+,([^;]+)", section)
                        if dimensions:
                            attrs["dimensions"] = dimensions.group(1)

                        matiere = re.search(r"2MATIERE,NG\d+,([^;]+)", section)
                        if matiere:
                            attrs["matiere"] = matiere.group(1)

                        couverture = re.search(r"2COUVERTURE,NG\d+,([^;]+)", section)
                        if couverture:
                            attrs["couverture"] = float(couverture.group(1))

                        ecoulement = re.search(r"2ECOULEMENT,NG\d+,([^;]+)", section)
                        if ecoulement:
                            attrs["ecoulement"] = ecoulement.group(1)

                        pente = re.search(r"2PENTE,NG\d+,([^;]+)", section)
                        if pente:
                            attrs["pente"] = float(pente.group(1))

                        ouvrage_cible = re.search(
                            r"2OUVRAGE_CIBLE,NG\d+,([^;]+)", section
                        )
                        if ouvrage_cible:
                            attrs["ouvrage_cible"] = ouvrage_cible.group(1)
                        if len(coords) >= 2:
                            attrs["geometry"] = LineString(coords)
                            conduites.append(attrs)
                            attrs["geometry_depart"] = Point(coords[0])
                            departs_conduites.append(attrs)

            # TAMPONS
            elif "AS_S3D_TAMPON" in section:
                tampon_match = re.search(
                    r"AS_S3D_TAMPON,?([^;]+);(\d{10}),(\d{10}),(\d+),", section
                )

                if tampon_match:
                    tampon_id = tampon_match.group(1)
                    x = float(tampon_match.group(2)) / 1000
                    y = float(tampon_match.group(3)) / 1000
                    z = float(tampon_match.group(4)) / 1000

                    attrs = {"identifiant": tampon_id, "altitude": z}

                    identifiant = re.search(r"2IDENTIFIANT,NG\d+,([^;]+)", section)
                    if identifiant:
                        attrs["id_tampon"] = identifiant.group(1)

                    type_tampon = re.search(r"2TYPE,NG\d+,([^;]+)", section)
                    if type_tampon:
                        attrs["type"] = type_tampon.group(1)

                    attrs["geometry"] = Point(x, y, z)
                    tampons.append(attrs)

            # EQUIPEMENTS
            elif "AS_S3D_EQUIPEMENT" in section:
                equipement_match = re.search(
                    r"AS_S3D_EQUIPEMENT([^;]+);(\d{10}),(\d{10}),(\d+),", section
                )
                if equipement_match:
                    attrs = {}

                    dimension_equipement = re.search(
                        r"2DIMENSION,NG\d+,([^;]+)", section
                    )
                    if dimension_equipement:
                        attrs["dimension"] = dimension_equipement.group(1)

                    type_equipement = re.search(r"2TYPE,NG\d+,([^;]+)", section)
                    if type_equipement:
                        attrs["type"] = type_equipement.group(1)

                    identifiant = re.search(r"2IDENTIFIANT,NG\d+,([^;]+)", section)
                    if identifiant:
                        attrs["id_equipement"] = identifiant.group(1)

                    hauteur = re.search(r"2HAUTEUR,NG\d+,(\d+)", section)
                    if hauteur:
                        attrs["hauteur"] = int(hauteur.group(1))

                    if attrs.get("dimension") == "3D":
                        coords_match = re.findall(r"(\d{10}),(\d{10}),(\d+),", section)
                        if coords_match:
                            coords = []
                            for x, y, z in coords_match:
                                x_m, y_m, z_m = (
                                    float(x) / 1000,
                                    float(y) / 1000,
                                    float(z) / 1000,
                                )
                                coords.append((x_m, y_m, z_m))
                            if len(coords) >= 3:
                                attrs["geometry"] = Polygon(coords[:-1])
                                equipements_3d.append(attrs)

                    elif attrs.get("dimension") == "Point":
                        x = float(equipement_match.group(2)) / 1000
                        y = float(equipement_match.group(3)) / 1000
                        z = float(equipement_match.group(4)) / 1000
                        attrs["geometry"] = Point(x, y, z)
                        equipements_point.append(attrs)

        return (
            chambres,
            conduites,
            tampons,
            equipements_3d,
            equipements_point,
            departs_conduites,
        )

    def create_virtual_layer(
        self, layer_name, geom_type, features, fields_def, geom_field="geometry"
    ):
        """Crée une couche virtuelle dans QGIS"""

        if not features:
            return None

        # Créer les champs
        fields = QgsFields()
        for field_name, field_type in fields_def.items():
            fields.append(QgsField(field_name, field_type))

        # Créer la couche
        layer = QgsVectorLayer(f"{geom_type}?crs=EPSG:3948", layer_name, "memory")

        provider = layer.dataProvider()
        provider.addAttributes(fields)
        layer.updateFields()

        # Ajouter les features
        qgs_features = []
        for feat_data in features:
            feature = QgsFeature()
            feature.setFields(fields)

            # Géométrie
            geom = feat_data.get(geom_field)
            if geom:
                qgs_geom = QgsGeometry.fromWkt(wkt.dumps(geom))
                feature.setGeometry(qgs_geom)

            # Attributs
            for field_name in fields_def:
                if field_name in feat_data:
                    feature.setAttribute(field_name, feat_data[field_name])

            qgs_features.append(feature)

        provider.addFeatures(qgs_features)
        layer.updateExtents()

        return layer

    def import_sis3d(self, filepath):
        """Import le fichier SIS3D dans QGIS"""

        try:
            QgsMessageLog.logMessage(
                f"Import de {filepath}...", "SIS3D Importer", Qgis.Info
            )

            # Parser le fichier
            (
                chambres,
                conduites,
                tampons,
                equipements_3d,
                equipements_point,
                departs_conduites,
            ) = self.parse_sis3d_file(filepath)

            # Créer les couches
            layers_created = []

            # Chambres (Polygones)
            if chambres:
                fields = {
                    "identifiant": QVariant.String,
                    "hauteur": QVariant.Int,
                    "materiau": QVariant.String,
                    "forme": QVariant.String,
                    "cheminee": QVariant.String,
                }
                layer = self.create_virtual_layer(
                    "SIS3D - Chambres", "PolygonZ", chambres, fields
                )
                if layer:
                    QgsProject.instance().addMapLayer(layer)
                    layers_created.append(f"Chambres ({len(chambres)})")

            # Conduites (Lignes)
            if conduites:
                fields = {
                    "identifiant": QVariant.String,
                    "rang": QVariant.String,
                    "reseau": QVariant.String,
                    "profil": QVariant.String,
                    "dimensions": QVariant.String,
                    "matiere": QVariant.String,
                    "couverture": QVariant.Double,
                    "ecoulement": QVariant.String,
                    "pente": QVariant.Double,
                    "ouvrage_cible": QVariant.String,
                }
                layer = self.create_virtual_layer(
                    "SIS3D - Conduites", "LineStringZ", conduites, fields
                )
                if layer:
                    QgsProject.instance().addMapLayer(layer)
                    layers_created.append(f"Conduites ({len(conduites)})")

            # Départs de conduites (Points)
            if departs_conduites:
                fields = {
                    "identifiant": QVariant.String,
                    "rang": QVariant.String,
                    "reseau": QVariant.String,
                }
                layer = self.create_virtual_layer(
                    "SIS3D - Départs conduites",
                    "PointZ",
                    departs_conduites,
                    fields,
                    geom_field="geometry_depart",
                )
                if layer:
                    QgsProject.instance().addMapLayer(layer)
                    layers_created.append(f"Départs ({len(departs_conduites)})")

            # Tampons (Points)
            if tampons:
                fields = {
                    "identifiant": QVariant.String,
                    "altitude": QVariant.Double,
                    "id_tampon": QVariant.String,
                    "type": QVariant.String,
                }
                layer = self.create_virtual_layer(
                    "SIS3D - Tampons", "PointZ", tampons, fields
                )
                if layer:
                    QgsProject.instance().addMapLayer(layer)
                    layers_created.append(f"Tampons ({len(tampons)})")

            # Équipements 3D (Polygones)
            if equipements_3d:
                fields = {
                    "dimension": QVariant.String,
                    "type": QVariant.String,
                    "id_equipement": QVariant.String,
                    "hauteur": QVariant.Int,
                }
                layer = self.create_virtual_layer(
                    "SIS3D - Équipements 3D", "PolygonZ", equipements_3d, fields
                )
                if layer:
                    QgsProject.instance().addMapLayer(layer)
                    layers_created.append(f"Équipements 3D ({len(equipements_3d)})")

            # Équipements ponctuels (Points)
            if equipements_point:
                fields = {
                    "dimension": QVariant.String,
                    "type": QVariant.String,
                    "id_equipement": QVariant.String,
                    "hauteur": QVariant.Int,
                }
                layer = self.create_virtual_layer(
                    "SIS3D - Équipements ponctuels", "PointZ", equipements_point, fields
                )
                if layer:
                    QgsProject.instance().addMapLayer(layer)
                    layers_created.append(
                        f"Équipements ponctuels ({len(equipements_point)})"
                    )

            # Message de succès
            message = "Import réussi !\n\nCouches créées :\n" + "\n".join(
                f"✓ {layer}" for layer in layers_created
            )
            QMessageBox.information(self.iface.mainWindow(), "SIS3D Importer", message)

        except Exception as e:
            QMessageBox.critical(
                self.iface.mainWindow(),
                "Erreur",
                f"Erreur lors de l'import :\n{str(e)}",
            )
            QgsMessageLog.logMessage(
                f"Erreur: {str(e)}", "SIS3D Importer", Qgis.Critical
            )


def classFactory(iface):
    """Fonction requise par QGIS pour charger le plugin"""
    return SIS3DImporter(iface)
