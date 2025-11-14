# 🚰 SIS3D Importer - Plugin QGIS

Plugin QGIS pour l'import et la visualisation de fichiers SIS3D d'assainissement.

![QGIS](https://img.shields.io/badge/QGIS-3.44-green.svg)
![Python](https://img.shields.io/badge/Python-3.10-blue.svg)
![License](https://img.shields.io/badge/License-AGPLv3-yellow.svg)

## 📋 Description

SIS3D Importer permet d'importer facilement des fichiers SIS3D (format standard pour les réseaux d'assainissement) directement dans QGIS. Le plugin analyse le fichier et crée automatiquement des couches vectorielles pour chaque type d'ouvrage.

### Types d'ouvrages supportés

- 🔷 **Chambres** (polygones 3D)
- 🔗 **Conduites** (lignes 3D)
- 📍 **Départs de conduites** (points 3D)
- ⭕ **Tampons** (points 3D)
- 🔧 **Équipements 3D** (polygones 3D)
- 📌 **Équipements ponctuels** (points 3D)

## ✨ Fonctionnalités

- Import de fichiers `.asc` et `.txt` au format SIS3D
- Création automatique de couches mémoire dans QGIS
- Géométries en 3D (coordonnées X, Y, Z)
- Projection Lambert 93 CC48 (EPSG:3948)
- Extraction complète des attributs métier

## 🔧 Installation

### Prérequis

- QGIS 3.x

### Installation du plugin

1. Téléchargez ou clonez ce dépôt
2. Copiez le dossier du plugin dans votre répertoire de plugins QGIS :
   - **Windows** : `C:\Users\<username>\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\`
   - **Linux** : `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/`
   - **macOS** : `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/`
3. Relancez QGIS
4. Activez le plugin dans `Extensions → Installer/Gérer les extensions`

## 🚀 Utilisation

1. Cliquez sur l'icône du plugin dans la barre d'outils ou via le menu `Extensions → SIS3D Importer → Importer fichier SIS3D`
2. Sélectionnez votre fichier SIS3D (`.asc` ou `.txt`)
3. Le plugin crée automatiquement les couches dans votre projet QGIS

## 📊 Attributs extraits

### Chambres
- Identifiant
- Hauteur
- Matériau
- Forme
- Cheminée

### Conduites
- Identifiant
- Rang
- Réseau
- Profil
- Dimensions
- Matière
- Couverture
- Écoulement
- Pente
- Ouvrage cible

### Tampons
- Identifiant
- Altitude
- ID tampon
- Type

### Équipements
- Dimension
- Type
- ID équipement
- Hauteur

## 🗂️ Structure du projet

```
sis3d_importer/
├── __init__.py          # Point d'entrée du plugin
├── sis3d_importer.py    # Code principal
├── metadata.txt         # Métadonnées QGIS
├── icon.svg             # Icône du plugin
└── README.md            # Ce fichier
```

## 🛠️ Développement

### Format SIS3D

Le plugin parse les fichiers SIS3D qui contiennent des sections délimitées par des identificateurs spécifiques :
- `AS_S3D_CHAMBRE` pour les chambres
- `AS_S3D_CONDUITE` et `AS_S3D_DEPART_CONDUITE` pour les conduites
- `AS_S3D_TAMPON` pour les tampons
- `AS_S3D_EQUIPEMENT` pour les équipements

Les coordonnées sont stockées en millimètres et converties en mètres lors de l'import.

## 🐛 Bugs et suggestions

Pour signaler un bug ou proposer une amélioration, ouvrez une issue sur ce dépôt GitLab.

## 📝 Licence

Ce projet est sous licence AGPLV3. Voir le fichier `LICENSE` pour plus de détails.

---

**Note** : Ce plugin est conçu pour fonctionner avec le système de coordonnées Lambert 93 (EPSG:3948). Adaptez le CRS selon vos besoins dans le code source.