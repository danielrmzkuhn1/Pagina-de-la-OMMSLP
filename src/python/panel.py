from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter
import conexionDB

router = APIRouter()

@router.get("/categorias")
def categorias():
    return conexionDB.obtenerCategorias()

@router.get("/resultados_grado")
def resultados(id_categoria: int): 
    return conexionDB.obtenerResultadosCategoria(id_categoria)