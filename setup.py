from setuptools import setup, find_packages

setup(
    name='catsy-python',
    version='1.1',
    packages=find_packages(),
    package_data={'examples': ['data.json']},
    include_package_data=True,
    url='',
    license='',
    author='Catsy',
    author_email='',
    description='Catsy Python SDK',
    python_requires='>=3.10',
    install_requires=[
        'certifi>=2024.2.2',
        'google-api-python-client>=2.119.0',
        'google-auth>=2.28.1',
        'google-auth-httplib2>=0.2.0',
        'google-auth-oauthlib>=1.2.0',
        'requests>=2.31.0',
        'WooCommerce>=3.0.0'
    ]
)
