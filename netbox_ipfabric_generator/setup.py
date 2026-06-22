from setuptools import setup, find_packages

setup(
    name='netbox-ipfabric-generator',
    version='1.0.0',
    description='Generate IP Fabric import CSV files from Netbox',
    author='Your Team',
    author_email='team@example.com',
    url='https://github.com/yourorg/netbox-ipfabric-generator',
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    install_requires=[],
    classifiers=[
        'Framework :: Django',
        'Programming Language :: Python :: 3',
    ],
)
