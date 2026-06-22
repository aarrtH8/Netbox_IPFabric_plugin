"""
Standalone utility functions for CSV generation
"""

def parse_vlans(vlan_string):
    """
    Parse VLAN string like '10-15,20,25' into list of integers
    """
    vlans = []
    if not vlan_string:
        return vlans
        
    parts = vlan_string.replace(' ', '').split(',')
    for part in parts:
        if not part:
            continue
        if '-' in part:
            try:
                start, end = part.split('-')
                vlans.extend(range(int(start), int(end) + 1))
            except (ValueError, TypeError):
                continue
        else:
            try:
                vlans.append(int(part))
            except (ValueError, TypeError):
                continue
    return sorted(set(vlans))

def generate_vni(l2vpn_identifier, vlan_id):
    """
    Génère le VNI : Préfixe L2VPN ID sur 4 chiffres + VLAN ID sans padding.
    Ex: identifier=113, vlan=10 -> "011310"
    """
    try:
        prefix = f"{int(l2vpn_identifier):04d}"
        suffix = str(int(vlan_id))
        return f"{prefix}{suffix}"
    except (ValueError, TypeError):
        return "9999999"

def generate_vlan_name(datacenter, perimetre, gateway, vlan_id):
    """
    Génère le nom au format : V_DC1_EXT_THC_0010
    """
    try:
        return f"V_{datacenter}_{perimetre}_{gateway}_{int(vlan_id):04d}"
    except (ValueError, TypeError):
        return f"V_{datacenter}_{perimetre}_{gateway}_{vlan_id}"

def generate_csv_row(datacenter, perimetre, gateway, l2vpn_identifier, vlan_id):
    """
    Génère une ligne complète pour le CSV IP Fabric
    """
    vlan_name = generate_vlan_name(datacenter, perimetre, gateway, vlan_id)
    vni = generate_vni(l2vpn_identifier, vlan_id)
    fabric_name = f"FABRIC_{datacenter}_{perimetre}"
    
    return {
        'fabric': fabric_name,
        'vrf': 'NA',
        'displayName': vlan_name,
        'networkId': vni,
        'networkTemplate': 'Default_Network_Universal',
        'networkExtensionTemplate': 'Default_Network_Extension_Universal',
        'networkName': vlan_name,
        'secondaryGW3': '',
        'suppressArp': '',
        'secondaryGW2': '',
        'switchRole': '',
        'secondaryGW1': '',
        'loopbackId': '',
        'enableL3OnBorder': 'false',
        'gen_address': '',
        'isIpDhcpRelay': '',
        'enableL3OnBorderVpcBgw': 'false', # Correction L3 forcé à false
        'type': 'Normal',
        'SVI_NETFLOW_MONITOR': '',
        'enableIR': 'false',
        'rtBothAuto': 'false',
        'isLayer2Only': 'true',
        'trmV6Enabled': '',
        'ENABLE_NETFLOW': 'false',
        'gatewayIpV6Address': '',
        'tag': '12345',
        'flagSet': '',
        'nveId': '1',
        'secondaryGW4': '',
        'vlanId': str(vlan_id),
        'gatewayIpAddress': '',
        'vlanName': vlan_name,
        'gen_mask': '',
        'mtu': '',
        'isIp6DhcpRelay': '',
        'intfDescription': '',
        'mcastGroup': '239.1.1.1',
        'igmpVersion': '',
        'trmEnabled': '',
        'VLAN_NETFLOW_MONITOR': '',
        'dhcpServers': '',
    }