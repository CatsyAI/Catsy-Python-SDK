import json
import requests
import logging
from .mixins import Header
from .session import API
logger = logging.getLogger()


class Item(Header):
    """
    Api Service of Item
    """

    def __init__(self, token=None):
        self.token = token

    def get(self,
            item_id,
            locale=''
            ):
        """
        Get Item
        :param item_id: 
        :param locale: 
        :return: item
        """
        item = None
        url = API.API_V3_HOST + 'products/' + str(item_id)
        params = {
            'locale': locale
        }
        try:
            response = requests.get(url, headers=self.header(self.token), params=params)
            if response.status_code == 200:
                item = json.loads(response.content)  # v4 returns item directly
        except requests.ConnectionError:
            logger.error('Request Connection Error.')
        return item

    def update_value(self, item_id, key, value, locale=''):
        """
        Update Item Attribute Value
        :param item_id: item id
        :param key: attribute key
        :param value: attribute value
        :param locale: locale
        :return: saved
        """
        saved = False
        url = API.API_V3_HOST + 'products/' + str(item_id) + '/values'
        body = {
            key: value
        }
        params = {
            'locale': locale
        }
        try:
            response = requests.put(url, headers=self.header(self.token), data=json.dumps(body), params=params)
            if response.status_code == 200:
                saved = True
        except requests.ConnectionError:
            logger.error('Request Connection Error.')
        return saved

    def delete(self, item_id):
        """
        Delete Item
        :param item_id: item id
        :return: deleted
        """
        deleted = False
        url = API.API_V3_HOST + 'products'
        # v4 expects a JSON array of IDs in the request body
        data = [item_id]
        try:
            response = requests.delete(url, headers=self.header(self.token), json=data)
            if response.status_code == 200:
                deleted = True
            else:
                print(response.content)  # Print error message if any
        except requests.ConnectionError:
            logger.error('Request Connection Error.')
        return deleted

    def items(self, locale='', limit=50, offset=0):
        """
        Get items
        :param locale: 
        :param limit: 
        :param offset: 
        :return: 
        """
        url = API.API_V3_HOST + 'products'
        params = {
            'locale': locale,
            'limit': limit,
            'offset': offset
        }
        items = []
        try:
            response = requests.get(url, headers=self.header(self.token), params=params)
            if response.status_code == 200:
                content = json.loads(response.content)
                items = content.get('products', [])  # v4 returns items in 'products' array
        except requests.ConnectionError:
            logger.error('Request Connection Error.')
        return items

    def get_items(self, filters, limit, offset, locale=''):
        """
        :param filters: List of filter objects
        :param limit: 
        :param offset:
        :param locale: 
        :return: 
        """
        url = API.API_V3_HOST + 'products/filter'
        params = {
            'limit': limit,
            'offset': offset,
            'locale': locale
        }
        # Construct v4 request body
        data = {
            'filters': [
                {
                    'attribute': {
                        'key': f['key']
                    },
                    'operator': f['operator'],
                    'value': f['value']
                } for f in filters
            ]
        }
        items = []
        try:
            response = requests.post(url, headers=self.header(self.token), params=params, data=json.dumps(data))
            if response.status_code == 200:
                content = json.loads(response.content)
                items = content.get('products', [])  # v4 returns items in 'products' array
        except requests.ConnectionError:
            logger.error('Request Connection Error.')
        return items
