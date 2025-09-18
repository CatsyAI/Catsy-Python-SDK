import json
import requests
from .mixins import Header
from .session import API
import logging
logger = logging.getLogger()


class Attribute(Header):
    def __init__(self, token=None):
        self.token = token

    def get_attributes(self, data_type=''):
        """
        Get Catsy Attributes
        :param data_type: Filter by data type (e.g., STRING, DECIMAL, etc.)
        :return: List of attributes
        """
        attributes = []
        url = API.API_V3_HOST + 'attributes'
        params = {}
        if data_type:
            params['dataType'] = data_type

        try:
            response = requests.get(url, headers=self.header(self.token), params=params)
            if response.status_code == 200:
                content = json.loads(response.content)
                logger.debug(f"Raw API response: {json.dumps(content, indent=2)}")
                if isinstance(content, list):
                    attributes = content
                elif isinstance(content, dict) and 'attributes' in content:
                    attributes = content['attributes']
            return attributes
        except requests.ConnectionError:
            logger.error('Request Connection Error.')
        return attributes

    def get_attribute_map(self, data_type=''):
        """
        Get attributes as a map of key -> attribute
        :param data_type: Optional data type filter
        :return: Dictionary mapping attribute keys to their full attribute objects
        """
        attributes = self.get_attributes(data_type)
        attribute_map = {}
        for attribute in attributes:
            if 'key' in attribute and attribute['key']:
                attribute_map[attribute['key']] = attribute
        return attribute_map
