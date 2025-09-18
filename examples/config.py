# please replace the below catsy api token
TOKEN = 'XXXXXXXXXXXX'

# Key is product attribute key, value is catsy attribute key
ATTRIBUTES_DICT = {
    'number': 'number',
    'name': 'name',
    'weight': 'weight',
    'product_adminlink': 'description',
    'product_line': 'title'
}

ITEMID_GET = 14599001
LOCALE = 'en-US'

ITEMID_DELETE = 21268940

ITEMID_UPDATE = 10647310
UPDATE_ITEM_ATTRIBUTE_KEY = 'name'
UPDATE_ITEM_ATTRIBUTE_VALUE = 'Demo with Joe 1'


# WooCommerce Config
WOOCOMMERCE_URL = 'http://www.catalogforce.com'
WOOCOMMERCE_CONSUMER_KEY = 'ck_93ab13300e99475524941a33181ebba5804a0668'
WOOCOMMERCE_CONSUMER_SECRET = 'cs_46a22ab55c6872395f6adc25a6a54b986a421d94'


# Attribute Object
ATTRIBUTE = {
    'dataType': 'STRING',
    'editLines': 1,
    'editor': 'Default',
    'isLocalized': False,
    'name': 'Test 1',
    'key': 'test_1',
    'localeCode': 'en-US',
    'validationLevel': 'REQUIRED',
    'validationVersion': 'XSD',
    'validateXsd': '<?xml version="1.0" encoding="ISO-8859-1"?>↵<xsd:schema xmlns:xsd="http://www.w3.org/2001/XMLSchema">↵    <xsd:element name="Root">↵        <xsd:complexType>↵            <xsd:sequence>↵                <xsd:element name="delete">↵                    <xsd:annotation>↵                        <xsd:documentation>String attribute.</xsd:documentation>↵                        <xsd:appinfo>↵                            <xsd:requiredLevel value="Optional"/>↵                            <xsd:displayName>Delete</xsd:displayName>   ↵                        </xsd:appinfo>↵                    </xsd:annotation>↵                    <xsd:simpleType>↵                        <xsd:restriction base="xsd:string">↵                            <xsd:maxLength value="4000"/>↵                            <xsd:minLength value="1"/>↵                        </xsd:restriction>↵                    </xsd:simpleType>↵                </xsd:element>↵            </xsd:sequence>↵        </xsd:complexType>↵    </xsd:element>↵</xsd:schema>'
}

ATTRIBUTE_GROUP_IDS = '20019664'
ROLE_ACCESS = [
    {"roleId": 4000005002, "roleAccessLevel": 2},
    {"roleId": 4000005003, "roleAccessLevel": 1},
    {"roleId": 4000005001, "roleAccessLevel": 2},
    {"roleId": 4000005004, "roleAccessLevel": 1}
]

# Asset path
ASSET_PATH = r'C:\Path\To\catsy-python\examples\Small-mario.png'

# Collection
COLLECTION = {
    'name': 'Test5',
    'skus_or_ids': [20752849, 20752848],
    'type': 'DIGITAL'
}

COLLECTION_ID = 4004657138

ROLE_ACCESS_IDS = '4000005002,4000005003'

# Bigcommerce
CLIENT_ID = 'ltpid71mypskc2viyqbv81q8o82oh2q'
CLIENT_TOKEN = 'lpm5p55lqscsfuld8op8x9n9puw58eg'
STORE_URL = 'https://api.bigcommerce.com/stores/ddetlr3vca/'

# Channel Configuration
CHANNEL_ID = '14731804'
ITEM_SKUS = ['20001620']

ITEM_ATTRIBUTE_GROUP_IDS = ['20008915', '20025144']

# OpenAI Configuration
OPENAI_API_KEY = 'XXXXXXXXXXXX'  # Your OpenAI API key
OPENAI_MODEL = 'gpt-4'  # or 'gpt-3.5-turbo'
OPENAI_TEMPERATURE = 0.7

# Prompt templates for different attribute types
ATTRIBUTE_PROMPTS = {
    'short_description': """Generate a concise, SEO-optimized product description (max 150 characters).
Focus on key features and benefits. DO NOT include the product name or SKU in the description.

Product context (for reference only):
- Name: {product_name}
- SKU: {product_sku}
- Current description: {current_value}""",
    
    'long_description': """Generate a detailed, SEO-optimized product description.
Include:
- Key features and benefits
- Use cases and applications
- Technical specifications
- Unique selling points
Make it engaging and informative while incorporating relevant keywords naturally.
DO NOT include the product name or SKU in the description.

Product context (for reference only):
- Name: {product_name}
- SKU: {product_sku}
- Current description: {current_value}""",
    
    'meta_description': """Generate an SEO-optimized meta description (max 160 characters).
Include a compelling call to action. DO NOT include the product name or SKU.

Product context (for reference only):
- Name: {product_name}
- SKU: {product_sku}
- Current description: {current_value}""",
    
    'meta_title': """Generate an SEO-optimized meta title (max 60 characters).
Include the main keyword at the beginning. DO NOT include the SKU.

Product context (for reference only):
- Name: {product_name}
- SKU: {product_sku}
- Current title: {current_value}""",
    
    'features': """Generate a bullet-pointed list of key product features.
Focus on technical specifications and unique selling points.
DO NOT include the product name or SKU in any bullet point.

Product context (for reference only):
- Name: {product_name}
- SKU: {product_sku}
- Current features: {current_value}""",
    
    'benefits': """Generate a bullet-pointed list of product benefits.
Focus on how features translate to customer advantages.
DO NOT include the product name or SKU in any bullet point.

Product context (for reference only):
- Name: {product_name}
- SKU: {product_sku}
- Current benefits: {current_value}"""
}

# Default prompt for attributes not in ATTRIBUTE_PROMPTS
DEFAULT_PROMPT = """Generate optimized content for this product attribute.
Make it clear, accurate, and SEO-friendly.
DO NOT include the product name or SKU in the content.

Product context (for reference only):
- Name: {product_name}
- SKU: {product_sku}
- Current value: {current_value}"""
