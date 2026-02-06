import requests
from datetime import datetime


def get_response_image(cam_id: str or int, image_id: str or int, datetime_obj: datetime):
    get_api = f'https://api.panomax.com/1.0/cams/{cam_id}/images/download/{image_id}'

    date = datetime_obj.strftime('%Y-%m-%d+%H-%M-%S')

    r = requests.get(
        url = get_api,
        params = {'timestamp': date}
        )

    r.raise_for_status()

    return r


def download_image(url: str, output_path):
    with requests.get(url, stream = True, timeout = 60) as r:
        r.raise_for_status()
        with open(output_path, 'wb') as file:
            for chunk in r.iter_content(chunk_size = 1024 * 256):
                if chunk:
                    file.write(chunk)

    return output_path


def extract_content(request_response: requests.Response):
    content_type = request_response.headers['Content-Type']

    if 'json' in content_type:
        output = request_response.json()
    elif 'text' in content_type:
        output = request_response.text
    elif 'image' in content_type:
        output = request_response.content
    else:
        return None

    return output
