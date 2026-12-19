import math

def similitud_coseno(
    a: list[float],
    b: list[float]
) -> float:
    if len(a)!= len(b):
        raise ValueError("No tienen misma dimension")
    if not a or not b:
        raise ValueError("Los vectores no pueden estar vacíos")
    
    dividendo= sum(vector_a*vector_b for vector_a, vector_b in zip(a,b))

    norma_a=math.sqrt(sum(vector_a**2 for vector_a in a))
    norma_b=math.sqrt(sum(vector_b**2 for vector_b in b)) 

    divisor=norma_a*norma_b

    try:
        similitud_coseno=dividendo/divisor
        return similitud_coseno
    except ZeroDivisionError as e:
        raise ValueError("No posible al dividir entre 0")

    
    