# Torogoz · Modelos

Modelos de IA que usan las apps de Torogoz Studio (Documenta y las que vengan). Las apps **no los traen dentro**: los descargan la primera vez que se usa cada función, comprueban su huella SHA-256 y los guardan en el teléfono.

## Cómo lo usa una app

1. Lee `modelos.json` (catálogo: archivo, tamaño, SHA-256, versión y licencia).
2. Descarga `base + archivo` y verifica el SHA-256 antes de usarlo.
3. Si la `version` del catálogo sube, vuelve a descargar ese modelo.

## Modelos

| Clave | Para qué | Tamaño | Licencia |
|---|---|---|---|
| `birefnet` | Quitar fondo en máxima calidad (pelo, mallas, bordes finos). Exportado a 768 px con `birefnet/export_birefnet.py` desde [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) lite. Partido en 2 archivos (`.part0`, `.part1`): se descargan y se juntan. Necesita ONNX Runtime 1.26+. | 173 MB | MIT (ver `birefnet/LICENSE.txt`) |
| `birefnet1024` | Igual que `birefnet` pero a 1024 px: bordes un poco más finos, el doble de tiempo y memoria. También en 2 partes. | 173 MB | MIT |
| `migan` | Borrador mágico rápido (objetos pequeños). | 28 MB | MIT |
| `lama` | Borrador mágico de máxima calidad, también zonas grandes. En 3 partes. | 208 MB | Apache 2.0 |
| `sam2enc` + `sam2dec` | Seleccionar tocando: tocas un objeto y se selecciona (SAM 2.1 tiny). | 53 + 21 MB | Apache 2.0 |
| `esrgan` | Mejorar o ampliar fotos, rápido y nítido (Real-ESRGAN). | 5 MB | BSD-3 |
| `swin2sr` | Ampliar fotos pequeñas con resultado natural (Swin2SR). | 54 MB | Apache 2.0 |
| `docaligner` | Encuentra las 4 esquinas de un documento en fotos difíciles (mesas con cosas, en la mano). | 83 MB | Apache 2.0 |
| `uvdoc` | Alisar hojas onduladas, arrugadas o curvas. Devuelve una malla de aplanado que se aplica a la foto en resolución completa. Exportado con `uvdoc/export_uvdoc.py` desde [UVDoc](https://github.com/tanguymagne/UVDoc). | 31 MB | MIT (ver `uvdoc/LICENSE.txt`) |
| `textodet` + `textorec` | Leer texto borroso, gastado o escrito a mano (PP-OCRv6 de [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)): el primero encuentra los renglones y el segundo los lee. Solo letras latinas. Preparados con `ppocrv6/preparar.py`. | 5 + 31 MB | Apache 2.0 (ver `ppocrv6/LICENSE.txt`) |

## Código para las apps

`android/ModelStore.kt`: descarga, verifica el SHA-256, guarda y borra modelos. Se copia a la app, se cambia la primera línea (`package`) y se crea con el catálogo de esa app:

```kotlin
val modelos = ModelStore(context, mapOf(
    "uvdoc" to ModelStore.Modelo("Alisar hojas con IA", "uvdoc/uvdoc_grid.onnx", "<sha256>", <bytes>L)
))
modelos.descargar("uvdoc") { bajado, total -> /* avance */ }
val ruta = modelos.ruta("uvdoc") // null si falta descargar
```

Cada app guarda su propia copia en el teléfono (Android no deja leer los archivos privados de otra app).

Al agregar un modelo: su carpeta con el archivo y la licencia, una entrada en `modelos.json` y una fila aquí.


## Copia en Hugging Face

Cada cambio en `main` se copia solo a Hugging Face (un archivo por modelo, sin partes), con la misma huella SHA-256. Las apps descargan de ahí.
