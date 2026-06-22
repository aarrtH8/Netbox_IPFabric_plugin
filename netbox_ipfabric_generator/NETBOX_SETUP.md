# Configuration Netbox pour l'Import

Ce guide explique comment configurer Netbox pour utiliser la fonctionnalité d'import du plugin.

## 📋 Prérequis dans Netbox

Avant d'utiliser la fonctionnalité d'import, vous devez configurer les éléments suivants dans Netbox :

### 1. Créer le Tenant Group "THS"

**Navigation** : Organization → Tenant Groups

1. Cliquez sur **Add**
2. Remplissez :
   - **Name** : `THS`
   - **Slug** : `ths` (généré automatiquement)
3. Cliquez sur **Create**

### 2. Créer le Custom Field "VNI"

**Navigation** : Customization → Custom Fields

1. Cliquez sur **Add**
2. Remplissez les champs :
   - **Name** : `VNI`
   - **Label** : `VNI` (optionnel)
   - **Type** : **Text** ou **Integer**
   - **Content types** : Cochez **IPAM > VLAN**
   - **Required** : Non
   - **Filter logic** : Exact (par défaut)
   - **UI visibility** : Read/write (par défaut)
3. Cliquez sur **Create**

### 3. Créer les VLAN Groups (Fabrics)

**Navigation** : IPAM → VLAN Groups

Pour chaque combinaison Datacenter/Périmètre, créez un VLAN Group :

| Nom | Slug | Description |
|-----|------|-------------|
| `FABRIC_DC1_RAH` | `fabric-dc1-rah` | DC1 RAH Fabric |
| `FABRIC_DC1_EXT` | `fabric-dc1-ext` | DC1 EXT Fabric |
| `FABRIC_DC1_MUT` | `fabric-dc1-mut` | DC1 MUT Fabric |
| `FABRIC_DC2_EXT` | `fabric-dc2-ext` | DC2 EXT Fabric |
| `FABRIC_DC2_MUT` | `fabric-dc2-mut` | DC2 MUT Fabric |
| `FABRIC_DC2_RAH` | `fabric-dc2-rah` | DC2 RAH Fabric |

**Procédure pour chaque VLAN Group** :
1. Cliquez sur **Add**
2. Remplissez :
   - **Name** : (voir tableau ci-dessus)
   - **Slug** : (généré automatiquement)
   - **Description** : (optionnel)
3. Cliquez sur **Create**

### 4. Créer les Tenants

**Navigation** : Organization → Tenants

Pour chaque gateway que vous comptez utiliser, créez un Tenant dans le groupe THS :

| Nom | Tenant Group | Description |
|-----|--------------|-------------|
| `THC` | THS | Tenant pour gateway THC |
| `INT` | THS | Tenant pour gateway INT |
| `AGI` | THS | Tenant pour gateway AGI |
| `RTZ` | THS | Tenant pour gateway RTZ |
| `INO` | THS | Tenant pour gateway INO |
| ... | THS | (créez selon vos besoins) |

**Procédure pour chaque Tenant** :
1. Cliquez sur **Add**
2. Remplissez :
   - **Name** : Le nom de la gateway (ex: THC)
   - **Slug** : (généré automatiquement)
   - **Group** : THS
3. Cliquez sur **Create**

**Important** : Créez uniquement les tenants pour les gateways que vous utilisez réellement.

## 🔄 Comportement de l'Import

### Tenants

Les **Tenants** doivent exister préalablement dans le groupe THS.

**Format** : Juste le nom de la gateway (ex: `THC`, `INT`, `AGI`)

**Prérequis** : Vous devez créer les tenants avant d'importer les VLANs :

1. Allez dans **Organization** → **Tenants** → **Add**
2. **Name** : Le nom de la gateway (ex: THC)
3. **Group** : THS
4. **Create**

Exemples de tenants à créer :
- `THC` (dans groupe THS)
- `INT` (dans groupe THS)
- `AGI` (dans groupe THS)
- etc.

**Important** : Le plugin vérifie que le tenant existe dans le groupe THS. Si le tenant n'existe pas, la validation échouera avec le message : "Le Tenant 'XXX' n'existe pas dans le groupe THS. Veuillez le créer d'abord."

### VLANs

Chaque VLAN créé aura :
- **VLAN ID** : Le numéro du VLAN (ex: 11)
- **Name** : Format `V_{DC}_{PERIMETRE}_{GATEWAY}_{VLAN}` (ex: V_DC1_EXT_THC_11)
- **Group** : Le VLAN Group correspondant au fabric
- **Tenant** : Le tenant THS / {GATEWAY}
- **Status** : Active
- **Custom Field VNI** : Le VNI calculé (ex: 010211)

## ✅ Vérification de la Configuration

Avant d'utiliser l'import, vérifiez que vous avez :

- [ ] Créé le Tenant Group "THS"
- [ ] Créé le Custom Field "VNI" pour les VLANs
- [ ] Créé les VLAN Groups nécessaires (au moins ceux que vous comptez utiliser)
- [ ] Créé les Tenants dans le groupe THS (au moins ceux que vous comptez utiliser)

## 🧪 Test de la Configuration

1. Allez dans **Plugins** → **Générateur CSV**
2. Remplissez le formulaire :
   - Datacenter : DC1
   - Périmètre : EXT
   - Gateway : THC (assurez-vous que ce tenant existe !)
   - VLANs : 999 (un VLAN de test)
3. Cliquez sur **Valider et Importer dans Netbox**

Si la configuration est correcte, vous devriez voir :
- ✅ "Le VLAN Group 'FABRIC_DC1_EXT' existe"
- ✅ "Le Tenant Group 'THS' existe"
- ✅ "Le Tenant 'THC' existe dans le groupe THS"
- ✅ "Le Custom Field 'VNI' existe"

Si une erreur apparaît, elle vous indiquera quel élément manque.

## 🔍 Vérification Post-Import

Après un import réussi, vérifiez dans Netbox :

1. **IPAM → VLANs** : Les nouveaux VLANs apparaissent
2. Cliquez sur un VLAN créé et vérifiez :
   - Le **VLAN Group** est correct
   - Le **Tenant** est `THS / {GATEWAY}`
   - Le **Custom Field VNI** contient la bonne valeur

## 🛠️ Script de Vérification Automatique

Vous pouvez utiliser ce script Python pour vérifier votre configuration :

```python
#!/usr/bin/env python3
"""
Script de vérification de la configuration Netbox
"""

from tenancy.models import TenantGroup
from ipam.models import VLANGroup
from extras.models import CustomField

def check_configuration():
    print("=== Vérification de la Configuration Netbox ===\n")
    
    # Check Tenant Group
    try:
        tg = TenantGroup.objects.get(name='THS')
        print("✅ Tenant Group 'THS' existe")
    except TenantGroup.DoesNotExist:
        print("❌ Tenant Group 'THS' n'existe pas - À CRÉER")
    
    # Check Custom Field
    try:
        cf = CustomField.objects.get(name='VNI')
        if 'ipam.vlan' in [ct.model for ct in cf.content_types.all()]:
            print("✅ Custom Field 'VNI' existe et est configuré pour les VLANs")
        else:
            print("⚠️  Custom Field 'VNI' existe mais n'est pas configuré pour les VLANs")
    except CustomField.DoesNotExist:
        print("❌ Custom Field 'VNI' n'existe pas - À CRÉER")
    
    # Check VLAN Groups
    required_groups = [
        'FABRIC_DC1_RAH',
        'FABRIC_DC1_EXT',
        'FABRIC_DC1_MUT',
        'FABRIC_DC2_EXT',
        'FABRIC_DC2_MUT',
        'FABRIC_DC2_RAH',
    ]
    
    print("\nVLAN Groups :")
    for group_name in required_groups:
        if VLANGroup.objects.filter(name=group_name).exists():
            print(f"✅ {group_name}")
        else:
            print(f"❌ {group_name} - À CRÉER")

if __name__ == '__main__':
    check_configuration()
```

Exécutez ce script depuis le shell Netbox :
```bash
cd /opt/netbox/netbox
source /opt/netbox/venv/bin/activate
python3 manage.py shell < check_config.py
```

## 📝 Notes Importantes

### Custom Field Type

Le Custom Field VNI peut être de type **Text** ou **Integer** :
- **Text** : Recommandé, plus flexible, conserve les zéros initiaux (ex: "010211")
- **Integer** : Possible mais supprimera les zéros initiaux (010211 devient 10211)

### VLAN Groups Scope

Si vous utilisez des **sites** dans Netbox, vous pouvez assigner les VLAN Groups à des sites spécifiques.

### Permissions

L'utilisateur qui importe doit avoir les permissions suivantes :
- **VLAN** : Add, Change, View
- **Tenant** : Add, Change, View
- **Custom Field** : View

## 🆘 Dépannage

### Erreur : "Le VLAN Group 'FABRIC_DC1_EXT' n'existe pas"
→ Créez le VLAN Group avec exactement ce nom

### Erreur : "Le Tenant Group 'THS' n'existe pas"
→ Créez le Tenant Group avec exactement ce nom

### Erreur : "Le Custom Field 'VNI' n'existe pas"
→ Créez le Custom Field VNI et assignez-le aux VLANs

### VNI non visible sur le VLAN
→ Vérifiez que le Custom Field est bien assigné au content type "IPAM > VLAN"

### Import bloqué
→ Vérifiez les permissions de l'utilisateur
→ Consultez les logs Netbox : `sudo journalctl -u netbox -n 100`
