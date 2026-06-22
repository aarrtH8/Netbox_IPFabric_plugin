from netbox.plugins import PluginMenuButton, PluginMenuItem

menu_items = (
    PluginMenuItem(
        link='plugins:netbox_ipfabric_generator:generator',
        link_text='Générateur CSV',
        buttons=(
            PluginMenuButton(
                link='plugins:netbox_ipfabric_generator:generator',
                title='Générer CSV',
                icon_class='mdi mdi-file-delimited',
                color='green'
            ),
        )
    ),
)
