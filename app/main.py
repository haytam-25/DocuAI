from app.documents import listar_documentos,leer_documento,buscar_palabra


print(listar_documentos())

contenido = leer_documento("docker.txt")
print(contenido)

print(buscar_palabra("contenedor"))