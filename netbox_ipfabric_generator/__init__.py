from netbox.plugins import PluginConfig

class IpFabricGeneratorConfig(PluginConfig):
    name = 'netbox_ipfabric_generator'
    verbose_name = 'IP Fabric CSV Generator'
    description = 'Generate IP Fabric import CSV files'
    version = '1.0.0'
    author = 'Your Team'
    author_email = 'team@example.com'
    base_url = 'ipfabric-generator'
    min_version = '3.5.0'

config = IpFabricGeneratorConfig
