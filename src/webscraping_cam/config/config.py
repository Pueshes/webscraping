import os
import dotenv
import logging
from pathlib import Path

from webscraping_cam.io import readers


class Config:
    def __init__(self, project_dir_name: str):
        self.full_config = None

        # Global parameter
        self.initial_date = None
        self.path_env = None

        # data paths
        self.dir_data = None
        self.dir_data_log = None
        self.dir_data_images = None

        # indica si las variable de entorno han sido cargadas
        self.env_loaded = False

        # Variable de loggings
        self.logging_filename = None
        self.logging_filemode = None
        self.logging_level = None
        self.logging_format = None

        # obtener el base dir
        self.base_dir = self._get_base_dir(project_dir_name)

        # variables de entorno
        self.cam_id = None
        self.image_id = None

    @staticmethod
    def _get_base_dir(project_dir_name: str) -> str:
        """
        Se obtiene el directorio principal con la estructura actual del
        """
        current_dir = os.getcwd()
        # Buscar la carpeta source
        source_dir_number = current_dir.find(project_dir_name)
        base_dir = os.path.join(current_dir[:source_dir_number], project_dir_name)
        return base_dir

    def _join_base(self, *args) -> str:

        final_path = self.base_dir

        for single_path in args:
            final_path = os.path.join(final_path, single_path)

        return final_path

    def extract_config_json(self, relative_path_config = 'config.json') -> dict:
        """
        Extraer las configuraciones del archivo json
        """

        full_path = os.path.join(self.base_dir, relative_path_config)
        cfg = readers.read_json(full_path)
        self.full_config = cfg

        global_set = self.full_config['GLOBAL']
        self.initial_date = global_set['initialDate']

        self.get_path_config()

        return self.full_config

    def _check_dir_paths(self, paths_dir_list_var: list):
        for path in paths_dir_list_var:
            path_obj = Path(path)
            path_obj.mkdir(parents = True, exist_ok = True)

    def get_path_config(self):

        path_set = self.full_config['PATHS']
        dirs = path_set['DIRS']
        files = path_set['FILES']

        self.path_env = self._join_base(files['envFile'])
        self.dir_data_log = self._join_base(dirs['logDir'])

        self.dir_data_images = self._join_base(dirs['images'])

        list_of_dir_paths =[self.dir_data_log, self.dir_data_images]

        self._check_dir_paths(list_of_dir_paths)

    def load_env(self, path: str = None) -> bool:
        if path is not None:
            dotenv.load_dotenv(path)
        else:
            dotenv.load_dotenv(self.path_env)

        self.env_loaded = True

        return True

    def _extract_login_config(self):
        logging_config = self.full_config['LOGGINGS']

        self.logging_filename = logging_config.get('filename', None)
        self.logging_filemode = logging_config.get('filemode', 'a')
        self.logging_format = logging_config.get('format', None)

        level = logging_config['level']

        if level == 'Debug':
            self.logging_level = logging.DEBUG
        elif level == 'Info':
            self.logging_level = logging.INFO
        elif level == 'Warning':
            self.logging_level = logging.WARNING
        elif level == 'Error':
            self.logging_level = logging.ERROR
        elif level == 'Critical':
            self.logging_level = logging.CRITICAL
        else:
            raise ValueError('No se asigno el valor correcto de nivel en la configuracion de LOGGINGS')

    def _apply_format_to_handler(self, handler: logging.Handler):
        if self.logging_format is None:
            formatter = logging.Formatter(logging.BASIC_FORMAT)
            handler.setFormatter(formatter)
        else:
            formatter = logging.Formatter(self.logging_format)
            handler.setFormatter(formatter)

        return handler

    def config_logging(self, clean_handlers: bool = False):

        # Extraigo la configuracion de login
        self._extract_login_config()
        config_logger = logging.getLogger()

        # Se setea el level solo si no es None
        if self.logging_level is not None:
            config_logger.setLevel(self.logging_level)

        # Limpia handlers previos
        if clean_handlers:
            config_logger.handlers.clear()

        # Crear handler de consola y archivo
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.NOTSET)
        console_handler = self._apply_format_to_handler(console_handler)
        config_logger.addHandler(console_handler)

        # Agregar file handdler si se tiene algun nombre de archivo
        if self.logging_filename is not None:
            file_log = self._join_base(self.dir_data_log, self.logging_filename)
            file_handler = logging.FileHandler(file_log, self.logging_filemode)
            file_handler.setLevel(logging.NOTSET)
            file_handler = self._apply_format_to_handler(file_handler)
            config_logger.addHandler(file_handler)

        return config_logger

    def get_cam_info(self):
        self.cam_id = os.getenv('CAM_ID')
        self.image_id = os.getenv('IMAGE_ID')

        return self.cam_id, self.image_id
    # def get_error_config(self):
    #     error = self.full_config['ERROR']
    #     self.table_messages: dict = error['TABLEMESSAGES']
    #
    #     return self.table_messages
