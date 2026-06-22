from netbox.plugins import PluginConfig

class IpFabricGeneratorConfig(PluginConfig):
    name = 'netbox_ipfabric_generator'
    verbose_name = 'IP Fabric CSV Generator'
    description = 'Generate IP Fabric import CSV files'
    version = '1.1.0'
    author = 'Your Team'
    author_email = 'team@example.com'
    base_url = 'ipfabric-generator'
    min_version = '4.0.0'
    max_version = '4.4.99'
    default_settings = {}

config = IpFabricGeneratorConfig
