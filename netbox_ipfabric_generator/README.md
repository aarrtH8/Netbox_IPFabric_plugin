# Netbox IP Fabric CSV Generator

Plugin Netbox pour générer des fichiers CSV d'import IP Fabric avec VNI automatique **ET importer directement les VLANs dans Netbox**.

## 🚀 Fonctionnalités

- ✅ Interface web simple avec formulaire de 4 questions
- ✅ Support des ranges de VLANs (ex: `10-15,20,25`)
- ✅ Calcul automatique du VNI basé sur Fabric ID + Gateway ID + VLAN ID
- ✅ Génération CSV prête pour l'import direct dans IP Fabric
- ✅ **NOUVEAU** : Import direct dans Netbox avec validation préalable
- ✅ **NOUVEAU** : Création automatique des Tenants (format: THS / {GATEWAY})
- ✅ **NOUVEAU** : Assignment automatique du VNI en Custom Field
- ✅ Validation des entrées (VLANs 1-4094)
- ✅ Détection des conflits (VLANs déjà existants)

## 📦 Installation

### 1. Installation du plugin

```bash
# Copier le dossier du plugin dans le répertoire des plugins Netbox
cp -r netbox_ipfabric_generator /opt/netbox/netbox/netbox/plugins/

# Ou via pip (si packagé)
pip install netbox-ipfabric-generator
```

### 2. Configuration de Netbox

Éditez le fichier `/opt/netbox/netbox/netbox/configuration.py` et ajoutez :

```python
PLUGINS = [
    'netbox_ipfabric_generator',
]

PLUGINS_CONFIG = {
    'netbox_ipfabric_generator': {
        # Configuration optionnelle ici si besoin
    }
}
```

### 3. Redémarrage de Netbox

```bash
sudo systemctl restart netbox netbox-rq
```

## 🎯 Utilisation

1. Connectez-vous à Netbox
2. Dans le menu, allez dans **Plugins** → **Générateur CSV**
3. Remplissez le formulaire :
   - **Datacenter** : DC1 ou DC2
   - **Périmètre** : EXT, MUT ou RAH
   - **Gateway** : THC, INT, AGI, etc.
   - **VLAN IDs** : 10-15,20,25 (ranges ou valeurs séparées)
4. Choisissez votre action :
   - **Télécharger le CSV** : Génère le fichier pour import dans IP Fabric
   - **Valider et Importer dans Netbox** : Import direct avec validation préalable

### Import dans Netbox

#### Configuration Prérequise

Avant d'utiliser l'import, assurez-vous d'avoir configuré dans Netbox :

1. **Tenant Group** : "THS"
2. **Custom Field** : "VNI" (type Text, assigné aux VLANs)
3. **VLAN Groups** : Un pour chaque fabric (ex: FABRIC_DC1_EXT, FABRIC_DC1_MUT, etc.)

📖 **Guide complet** : Voir [NETBOX_SETUP.md](NETBOX_SETUP.md)

#### Processus d'Import

1. Remplissez le formulaire
2. Cliquez sur **"Valider et Importer dans Netbox"**
3. Consultez le résumé de validation :
   - Nouveaux VLANs qui seront créés
   - Conflits (VLANs déjà existants)
   - Tenant qui sera utilisé/créé
4. Cliquez sur **"Confirmer l'Import"**
5. Les VLANs sont créés avec :
   - **VLAN Group** : Le fabric correspondant
   - **Tenant** : THS / {GATEWAY} (créé automatiquement si nécessaire)
   - **Status** : Active
   - **Custom Field VNI** : VNI calculé automatiquement

## 📋 Exemples de VLANs

| Entrée | Résultat |
|--------|----------|
| `10-15` | VLANs 10, 11, 12, 13, 14, 15 |
| `10,20,30` | VLANs 10, 20, 30 |
| `10-15,20,25-27` | VLANs 10, 11, 12, 13, 14, 15, 20, 25, 26, 27 |

## 🔢 Calcul du VNI

Le VNI (networkId) est calculé selon cette formule :

```
VNI = Fabric_ID + Gateway_ID + VLAN_ID
```

### Table des Fabric IDs

| Datacenter | Périmètre | Fabric ID |
|------------|-----------|-----------|
| DC1 | RAH | 00 |
| DC1 | EXT | 01 |
| DC1 | MUT | 02 |
| DC2 | EXT | 03 |
| DC2 | MUT | 04 |
| DC2 | RAH | 05 |

### Table des Gateway IDs

| Gateway | Type | Gateway ID |
|---------|------|------------|
| RTZ | Router | 01 |
| THC | Firewall | 02 |
| INO | Firewall | 03 |
| ALC | Firewall | 04 |
| EXT | Firewall | 05 |
| WFG | Firewall | 06 |
| AGE | Firewall | 07 |
| AGI | Firewall | 08 |
| SOR | Router | 09 |
| BBF | Router | 10 |
| EMO | Load Balancer | 11 |
| MNA | Firewall | 12 |
| RAH | Firewall | 13 |
| CLB | Firewall | 14 |
| USR | Firewall | 03 |
| INT | Firewall | 04 |

### Exemple de calcul

Pour **DC1_EXT** + **THC** + **VLAN 11** :
- Fabric ID : 01 (DC1_EXT)
- Gateway ID : 02 (THC)
- VLAN : 11
- **VNI = 010211**

## 📄 Format CSV généré

Le CSV contient tous les champs requis par IP Fabric :

```csv
fabric,vrf,displayName,networkId,networkTemplate,networkExtensionTemplate,networkName,...
FABRIC_DC1_EXT,NA,V_DC1_EXT_THC_11,010211,Default_Network_Universal,...
```

## 🛠️ Structure du plugin

```
netbox_ipfabric_generator/
├── __init__.py              # Configuration du plugin
├── views.py                 # Logique de génération CSV
├── urls.py                  # Routes
├── navigation.py            # Menu Netbox
├── setup.py                 # Installation
├── templates/
│   └── netbox_ipfabric_generator/
│       └── generator.html   # Interface web
└── README.md
```

## 🤝 Contribution

N'hésitez pas à proposer des améliorations ou signaler des bugs !

## 📝 License

MIT License
