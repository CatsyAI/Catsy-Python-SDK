import json
import requests
from .mixins import Header
from .session import API
import logging
logger = logging.getLogger()


class Category(Header):
    def __init__(self, token=None):
        self.token = token

    def get_categories(self):
        """
        Get Catsy Categories
        :return: List of categories in tree format
        """
        categories = None
        url = API.API_V3_HOST + 'categories/tree'  # v4 endpoint is /categories/tree
        try:
            response = requests.get(url, headers=self.header(self.token))
            if response.status_code == 200:
                categories = json.loads(response.content)  # v4 returns categories directly
        except requests.ConnectionError:
            logger.error('Request Connection Error.')
        return categories
