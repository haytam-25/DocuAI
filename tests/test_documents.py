from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_listar_documentos():
    response = client.get("/documents")

    assert response.status_code == 200

def test_documento_inexistente():
    response= client.get("/documents/jaja.txt")

    assert response.status_code == 404

def test_extension_invalida():
    response=client.get("/documents/docker.exe")

    assert response.status_code == 400

def test_crear_documento_invalido():
    response= client.post("/documents",json={ })
    
    assert response.status_code == 422

def test_upload_extension_invalida():
    response= client.post("/documents/upload", files={
        "archivo": 
        ("foto.png", b"contenido de ejemplo", "image/png")}
    )

    assert response.status_code == 415