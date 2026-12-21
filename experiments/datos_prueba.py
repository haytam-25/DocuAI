from app.schemas import Chunk


def chunks_de_prueba() -> list[Chunk]:
    DOCKER=Chunk(documento="Docker",pagina=1,chunk_id="docker-chunk",texto="Los contenedores de Docker separan los procesos de cada aplicación.")
    JAVA=Chunk(documento="Java",pagina=1,chunk_id="java-chunk",texto="La JVM ejecuta el bytecode de Java.")
    LINUX=Chunk(documento="Linux", pagina=1, chunk_id="linux-chunk", texto="El kernel de Linux gestiona la memoria y los procesos.")
    listaChunks=[DOCKER,JAVA,LINUX]

    return listaChunks