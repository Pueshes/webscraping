import os
import logging
import json


def read_json(path):
    """
    Cargar un archivo json para configuracion
    """
    try:
        with open(path, 'r') as file:
            data = json.load(file)

    except FileNotFoundError:
        logging.critical(f'La ruta especificada es incorrecta: {path}')
        raise

    return data
