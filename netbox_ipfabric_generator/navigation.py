from netbox.plugins import PluginMenu, PluginMenuButton, PluginMenuItem
from utilities.choices import ButtonColorChoices

menu = PluginMenu(
    label='IP Fabric Generator',
    groups=(
        ('Outils', (
            PluginMenuItem(
                link='plugins:netbox_ipfabric_generator:generator',
                link_text='Générateur CSV',
                buttons=(
                    PluginMenuButton(
                        link='plugins:netbox_ipfabric_generator:generator',
                        title='Générer CSV',
                        icon_class='mdi mdi-file-delimited',
                        color=ButtonColorChoices.GREEN,
                    ),
                ),
            ),
        )),
    ),
    icon_class='mdi mdi-file-delimited',
)
