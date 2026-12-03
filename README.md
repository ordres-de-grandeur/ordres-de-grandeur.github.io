# Ordres de grandeur

Site statique de [ordres-de-grandeur.com](https://ordres-de-grandeur.com), hébergé sur GitHub Pages.

## Structure

- `index.html`, `<page>/index.html` : pages générées (mêmes adresses que l'ancien site Hostinger)
- `assets/` : feuille de style, logo, images
- `content/*.json` : contenu de chaque page (extrait de l'ancien site)
- `tools/build.py` : régénère toutes les pages à partir de `content/`
- `tools/extract.py` : script d'extraction utilisé pour la migration depuis Hostinger

## Modifier le site

Pour une petite correction, on peut éditer directement le fichier `index.html` d'une page.
Pour une modification de mise en page (menu, pied de page, cartes d'articles), modifier
`tools/build.py` ou `assets/style.css`, puis :

```bash
python3 tools/build.py
```

## Aperçu local

```bash
python3 -m http.server 8000
```

puis ouvrir http://localhost:8000.
