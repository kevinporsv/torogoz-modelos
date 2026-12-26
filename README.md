# Torogoz · Modelos

Modelos de IA que usan las apps de Torogoz Studio (Documenta y las que vengan). Las apps **no los traen dentro**: los descargan la primera vez que se usa cada función, comprueban su huella SHA-256 y los guardan en el teléfono.

## Cómo lo usa una app

1. Lee `modelos.json` (catálogo: archivo, tamaño, SHA-256, versión y licencia).
2. Descarga `base + archivo` y verifica el SHA-256 antes de usarlo.
3. Si la `version` del catálogo sube, vuelve a descargar ese modelo.

## Modelos

| Clave | Para qué | Tamaño | Licencia |
|---|---|---|---|
| `uvdoc` | Alisar hojas onduladas, arrugadas o curvas. Devuelve una malla de aplanado que se aplica a la foto en resolución completa. Exportado con `uvdoc/export_uvdoc.py` desde [UVDoc](https://github.com/tanguymagne/UVDoc). | 31 MB | MIT (ver `uvdoc/LICENSE.txt`) |

Al agregar un modelo: su carpeta con el archivo y la licencia, una entrada en `modelos.json` y una fila aquí.
