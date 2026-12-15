from pypdf import PdfReader
from pathlib import Path
from app.config import DOCUMENTS_DIR
from pypdf.errors import PdfReadError

rutadelpdf=DOCUMENTS_DIR / "docker.pdf"


# objetopdf = PdfReader(rutadelpdf)

# print("Documento: ",rutadelpdf.name)
# print("Cifrado: ",objetopdf.is_encrypted)

# if not objetopdf.is_encrypted:

#     num_paginas=len(objetopdf.pages)

#     print("Numero de paginas: ", num_paginas)

#     if num_paginas:
#         pagina1=objetopdf.pages[0]
#         textopagina1=pagina1.extract_text()

#         if textopagina1!=None:
#             print("Vista previa:")
#             print(textopagina1.strip()[:200])

def extraer_texto_pdf(ruta: Path) -> list[dict]:
    try:
        objetoPDF=PdfReader(ruta)

        if objetoPDF.is_encrypted:
            raise ValueError("PDF encriptado")
        
        numPaginas=len(objetoPDF.pages)
        listaPaginastexto=[]

        for i in range (numPaginas):
            texto=(objetoPDF.pages[i].extract_text() or "").strip()
            if texto:
                diccionario={
                    "pagina": i+1,
                    "texto": texto
                }
                listaPaginastexto.append(diccionario)

        if not listaPaginastexto:
            raise ValueError("PDF vacio")
        
        return listaPaginastexto

    except FileNotFoundError as e:
        raise FileNotFoundError("Archivo pdf no encontrado") from e
    except PermissionError as e:
        raise PermissionError("No tienes permisos para acceder al archivo") from e
    except PdfReadError as e:
        raise PdfReadError("PDF corrupto no se pudo interpretar") from e
    except OSError as e:
        raise OSError("Error interno al leer el pdf") from e

print(extraer_texto_pdf(rutadelpdf))
