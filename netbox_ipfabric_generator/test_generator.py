#!/usr/bin/env python3
"""
Script de test pour le générateur CSV IP Fabric
Génère un exemple de CSV sans nécessiter Netbox
"""

import csv
import sys
from utils import parse_vlans, generate_vni, generate_csv_row

def main():
    print("=== Générateur CSV IP Fabric - Test ===\n")
    
    # Configuration de test
    datacenter = input("Datacenter (DC1/DC2) [DC1]: ").strip().upper() or "DC1"
    perimetre = input("Périmètre (EXT/MUT/RAH) [EXT]: ").strip().upper() or "EXT"
    gateway = input("Gateway (THC/INT/AGI/etc.) [THC]: ").strip().upper() or "THC"
    vlan_string = input("VLANs (ex: 10-15,20) [11]: ").strip() or "11"
    
    print(f"\n📝 Configuration:")
    print(f"   Datacenter: {datacenter}")
    print(f"   Périmètre: {perimetre}")
    print(f"   Gateway: {gateway}")
    print(f"   VLANs: {vlan_string}")
    
    # Parse VLANs
    try:
        vlans = parse_vlans(vlan_string)
        print(f"\n✅ {len(vlans)} VLAN(s) à générer: {vlans}")
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        sys.exit(1)
    
    # Generate CSV
    filename = f'ipfabric_{datacenter}_{perimetre}_{gateway}_test.csv'
    
    fieldnames = [
        'fabric', 'vrf', 'displayName', 'networkId', 'networkTemplate',
        'networkExtensionTemplate', 'networkName', 'secondaryGW3',
        'suppressArp', 'secondaryGW2', 'switchRole', 'secondaryGW1',
        'loopbackId', 'enableL3OnBorder', 'gen_address', 'isIpDhcpRelay',
        'enableL3OnBorderVpcBgw', 'type', 'SVI_NETFLOW_MONITOR',
        'enableIR', 'rtBothAuto', 'isLayer2Only', 'trmV6Enabled',
        'ENABLE_NETFLOW', 'gatewayIpV6Address', 'tag', 'flagSet',
        'nveId', 'secondaryGW4', 'vlanId', 'gatewayIpAddress',
        'vlanName', 'gen_mask', 'mtu', 'isIp6DhcpRelay',
        'intfDescription', 'mcastGroup', 'igmpVersion', 'trmEnabled',
        'VLAN_NETFLOW_MONITOR', 'dhcpServers'
    ]
    
    with open(filename, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        print(f"\n📊 Génération des lignes...")
        for vlan in vlans:
            row = generate_csv_row(datacenter, perimetre, gateway, vlan)
            writer.writerow(row)
            vni = generate_vni(datacenter, perimetre, gateway, vlan)
            print(f"   VLAN {vlan:4d} → VNI {vni}")
    
    print(f"\n✅ Fichier généré: {filename}")
    print(f"   Prêt pour l'import dans IP Fabric!")

if __name__ == '__main__':
    main()
