import csv
import io
import json
from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.views import View
from django import forms
from django.db import transaction
from django.contrib import messages

# Netbox imports
from ipam.models import VLAN, VLANGroup
from tenancy.models import Tenant, TenantGroup
from extras.models import CustomField

# NetBox 4.x: L2VPN est dans vpn.models ; 3.x: ipam.models
try:
    from vpn.models import L2VPN
except ImportError:
    from ipam.models import L2VPN

from .utils import parse_vlans, generate_vni, generate_vlan_name, generate_csv_row

# Formulaire pour la génération
class IpFabricForm(forms.Form):
    datacenter = forms.ChoiceField(label='Datacenter', widget=forms.Select(attrs={'class': 'form-control'}))
    perimetre = forms.ChoiceField(label='Périmètre', widget=forms.Select(attrs={'class': 'form-control'}))
    gateway = forms.ChoiceField(label='Gateway / Environnement', widget=forms.Select(attrs={'class': 'form-control'}))
    vlans = forms.CharField(label='VLAN IDs', help_text='Ex: 10-15,20,25', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '10-15,20'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        l2vpn_names = L2VPN.objects.values_list('name', flat=True)
        dcs, perims, gws = set(), set(), set()
        for name in l2vpn_names:
            parts = name.split('_')
            if len(parts) >= 3:
                dcs.add(parts[0]); perims.add(parts[1]); gws.add(parts[2])
        self.fields['datacenter'].choices = [(d, d) for d in sorted(dcs)]
        self.fields['perimetre'].choices = [(p, p) for p in sorted(perims)]
        self.fields['gateway'].choices = [('', '--- Sélectionner ---')] + [(g, g) for g in sorted(gws)]

# Nouveau formulaire pour l'import CSV NDFC
class CsvUploadForm(forms.Form):
    csv_file = forms.FileField(label='Fichier CSV NDFC', widget=forms.FileInput(attrs={'class': 'form-control'}))

def get_l2vpn_id_or_error(datacenter, perimetre, gateway):
    target_name = f"{datacenter}_{perimetre}_{gateway}"
    try:
        l2vpn = L2VPN.objects.get(name=target_name)
        if l2vpn.identifier is None:
            raise ValueError(f"Le L2VPN '{target_name}' n'a pas d'identifiant.")
        return l2vpn.identifier
    except L2VPN.DoesNotExist:
        raise ValueError(f"Le L2VPN '{target_name}' est introuvable.")

class GeneratorView(View):
    template_name = 'netbox_ipfabric_generator/generator.html'
    def get(self, request):
        return render(request, self.template_name, {
            'form': IpFabricForm(),
            'upload_form': CsvUploadForm()
        })

def generate_csv(request):
    if request.method == 'POST':
        form = IpFabricForm(request.POST)
        if form.is_valid():
            dc = form.cleaned_data['datacenter']; pr = form.cleaned_data['perimetre']
            gw = form.cleaned_data['gateway']; vlan_string = form.cleaned_data['vlans']
            try:
                l2vpn_id = get_l2vpn_id_or_error(dc, pr, gw)
                vlans = parse_vlans(vlan_string)
            except ValueError as e:
                return HttpResponse(str(e), status=400)
            
            output = io.StringIO()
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
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            for vlan in vlans:
                writer.writerow(generate_csv_row(dc, pr, gw, l2vpn_id, vlan))
            
            response = HttpResponse(output.getvalue(), content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="ipfabric_{dc}_{pr}_{gw}.csv"'
            return response
    return HttpResponse("Erreur", status=405)

def import_ndfc_csv(request):
    """Vue pour traiter l'import du fichier CSV NDFC"""
    if request.method != 'POST':
        return redirect('plugins:netbox_ipfabric_generator:generator')
    
    form = CsvUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        messages.error(request, "Formulaire invalide.")
        return redirect('plugins:netbox_ipfabric_generator:generator')

    csv_file = request.FILES['csv_file']
    decoded_file = csv_file.read().decode('utf-8').splitlines()
    reader = csv.DictReader(decoded_file)
    
    created_count = 0
    errors = []

    for row in reader:
        try:
            vlan_id = int(row['vlanId'])
            vlan_name = row['vlanName']
            vni = row['networkId']
            fabric_group_name = row['fabric']

            # Extraction du gateway depuis le nom (ex: V_DC1_EXT_THC_0010 -> THC)
            parts = vlan_name.split('_')
            gateway_name = parts[3] if len(parts) >= 4 else None

            vlan_group = VLANGroup.objects.get(name=fabric_group_name)

            tenant = None
            if gateway_name:
                tenant = Tenant.objects.filter(name=gateway_name, group__name='THS').first()

            with transaction.atomic():
                vlan_obj, created = VLAN.objects.update_or_create(
                    vid=vlan_id,
                    group=vlan_group,
                    defaults={
                        'name': vlan_name,
                        'tenant': tenant,
                        'status': 'active'
                    }
                )
                cf = vlan_obj.custom_field_data
                cf['vni'] = vni
                cf['squad'] = 'DC Network'
                vlan_obj.custom_field_data = cf
                vlan_obj.save()
                created_count += 1
        except Exception as e:
            errors.append(f"Erreur ligne VLAN {row.get('vlanId')}: {str(e)}")

    if errors:
        for err in errors[:5]: messages.error(request, err)
        if len(errors) > 5: messages.error(request, f"... et {len(errors)-5} autres erreurs.")
    
    messages.success(request, f"Import terminé : {created_count} VLANs traités.")
    return redirect('plugins:netbox_ipfabric_generator:generator')

# (Les fonctions validate_import et import_vlans restent identiques)
def validate_import(request):
    if request.method != 'POST': return JsonResponse({'error': '405'}, status=405)
    try:
        dc=request.POST.get('datacenter'); pr=request.POST.get('perimetre'); gw=request.POST.get('gateway'); vs=request.POST.get('vlans')
        l2vpn_id = get_l2vpn_id_or_error(dc, pr, gw); vlans = parse_vlans(vs); fabric_name = f"FABRIC_{dc}_{pr}"
        vlan_group = VLANGroup.objects.get(name=fabric_name)
        conflicts, new_vlans = [], []
        for vlan in vlans:
            v_name = generate_vlan_name(dc, pr, gw, vlan); vni = generate_vni(l2vpn_id, vlan)
            existing = VLAN.objects.filter(vid=vlan, group=vlan_group).first()
            data = {'vlan_id': vlan, 'vlan_name': v_name, 'vni': vni}
            if existing: data['existing_name'] = existing.name; conflicts.append(data)
            else: new_vlans.append(data)
        return JsonResponse({'valid': True, 'summary': {'total': len(vlans), 'new': len(new_vlans), 'conflicts': len(conflicts), 'tenant': gw}, 'new_vlans': new_vlans, 'conflicts': conflicts})
    except Exception as e: return JsonResponse({'valid': False, 'error': str(e)})

def import_vlans(request):
    if request.method != 'POST': return JsonResponse({'error': '405'}, status=405)
    try:
        dc=request.POST.get('datacenter'); pr=request.POST.get('perimetre'); gw=request.POST.get('gateway'); vs=request.POST.get('vlans')
        l2vpn_id = get_l2vpn_id_or_error(dc, pr, gw); vlans = parse_vlans(vs); fabric_name = f"FABRIC_{dc}_{pr}"
        vlan_group = VLANGroup.objects.get(name=fabric_name)
        tenant = Tenant.objects.filter(name=gw, group__name='THS').first()
        count = 0
        with transaction.atomic():
            for vlan in vlans:
                v_name = generate_vlan_name(dc, pr, gw, vlan); vni = generate_vni(l2vpn_id, vlan)
                if not VLAN.objects.filter(vid=vlan, group=vlan_group).exists():
                    v = VLAN.objects.create(vid=vlan, name=v_name, group=vlan_group, tenant=tenant, status='active')
                    cf = v.custom_field_data
                    cf['vni'] = vni
                    cf['squad'] = 'DC Network'
                    v.custom_field_data = cf
                    v.save(); count += 1
        return JsonResponse({'success': True, 'created': count})
    except Exception as e: return JsonResponse({'success': False, 'error': str(e)}, status=500)