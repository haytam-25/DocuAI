from pypdf import PdfReader
from pypdf.errors import PdfReadError
from app.services.documents import validar_ruta_documento
from app.schemas import PaginaDocumento

class PdfNoProcesableError(Exception):
    """El PDF existe pero no se puede extraer su texto (cifrado o sin texto)."""

def extraer_texto_pdf(nombre: str) -> list[PaginaDocumento]:
    try:

        ruta=validar_ruta_documento(nombre)

        if ruta.suffix.lower()!=".pdf":
            raise ValueError("El archivo no es un PDF")

        objeto_pdf=PdfReader(ruta)

        if objeto_pdf.is_encrypted:
            raise PdfNoProcesableError("PDF encriptado")
        
        num_paginas=len(objeto_pdf.pages)
        lista_paginas_texto=[]

        for i in range (num_paginas):
            texto=(objeto_pdf.pages[i].extract_text() or "").strip()
            if texto:

                num_pagina=i+1
                pagina=PaginaDocumento(
                    documento=ruta.name,
                    pagina=num_pagina,
                    texto=texto
                )

                lista_paginas_texto.append(pagina)

        if not lista_paginas_texto:
            raise PdfNoProcesableError("PDF vacio")
        
        return lista_paginas_texto

    except FileNotFoundError as e:
        raise FileNotFoundError("Archivo pdf no encontrado") from e
    except PermissionError as e:
        raise PermissionError("No tienes permisos para acceder al archivo") from e
    except PdfReadError as e:
        raise PdfNoProcesableError("PDF corrupto no se pudo interpretar") from e
    except OSError as e:
        raise OSError("Error interno al leer el pdf") from e
