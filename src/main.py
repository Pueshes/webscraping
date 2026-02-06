import os
from datetime import datetime
import logging

from webscraping_cam import webs
from webscraping_cam.config import config

# https://api.panomax.com/1.0/cams/10928/images/download/4055103?timestamp=2026-02-05%2B12-59-15
# https://panodata8.panomax.com/cams/10928/2026/02/06/11-05-15_hd_0_0.jpg

setting = config.Config('webscraping_cam')
setting.extract_config_json()
setting.load_env()
setting.get_cam_info()
setting.config_logging()

date = datetime(2026, 2, 5, 13, 1, 15)

image_info = webs.get_response_image(setting.cam_id, setting.image_id,
                                     date)

path_image = 'test.jpg'
path_image = os.path.join(setting.dir_data_images, path_image)

image_link = webs.extract_content(image_info)

logging.info('Iniciando la descarga')
webs.download_image(image_link['message'], path_image)
