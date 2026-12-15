from pypdf import PdfReader
from pathlib import Path
from app.config import DOCUMENTS_DIR

rutadelpdf=DOCUMENTS_DIR / "docker.pdf"


objetopdf = PdfReader(rutadelpdf)

print("Documento: ",rutadelpdf.name)
print("Cifrado: ",objetopdf.is_encrypted)

num_paginas=len(objetopdf.pages)

print("Numero de paginas: ", num_paginas)

if num_paginas:
    pagina1=objetopdf.pages[0]
    textopagina1=pagina1.extract_text()

    print("Vista previa: \n", textopagina1)

