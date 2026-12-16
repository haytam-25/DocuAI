from app.schemas import Chunk, PaginaDocumento


def crear_chunks(
    paginas: list[PaginaDocumento],
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> list[Chunk]:

    if chunk_size<=0 or chunk_overlap<0 or chunk_overlap>=chunk_size:
        raise ValueError("Los parametros dados no son validos")
    
    resultado=[]

    for pagina in paginas:
    
        texto=pagina.texto

        contador=0

        inicio=0
        
        while True:
            id_chunk=f"{pagina.documento}-p{pagina.pagina}-c{contador}"
           
            fin=chunk_size+inicio

            chunk_texto=texto[inicio:fin].strip()

            if chunk_texto:

                objeto_chunk= Chunk(
                    documento=pagina.documento,
                    pagina=pagina.pagina,
                    chunk_id=id_chunk,
                    texto=chunk_texto
                )
                resultado.append(objeto_chunk)

            if fin>=len(texto):
                break

            inicio+=chunk_size-chunk_overlap
            contador+=1
    return resultado




    