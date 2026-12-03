from documents import listar_documentos, leer_documento


print(listar_documentos())

contenido = leer_documento("docker.txt")
print(contenido)