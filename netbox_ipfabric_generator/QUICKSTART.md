# 🚀 Guide Rapide - Plugin Netbox IP Fabric CSV Generator

## Installation Express (5 minutes)

```bash
# 1. Extraire le plugin
tar -xzf netbox_ipfabric_generator.tar.gz
sudo cp -r netbox_ipfabric_generator /opt/netbox/netbox/netbox/plugins/
sudo chown -R netbox:netbox /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator

# 2. Activer le plugin
sudo nano /opt/netbox/netbox/netbox/configuration.py
# Ajouter 'netbox_ipfabric_generator' dans PLUGINS = []

# 3. Redémarrer Netbox
sudo systemctl restart netbox netbox-rq
```

## Utilisation

1. **Menu** : Plugins → Générateur CSV
2. **Remplir** :
   - Datacenter: DC1/DC2
   - Périmètre: EXT/MUT/RAH
   - Gateway: THC/INT/AGI/etc.
   - VLANs: 10-15,20,25
3. **Télécharger** : Clic sur "Générer et Télécharger le CSV"
4. **Import** : Fichier prêt pour IP Fabric !

## Format VLANs

| Entrée | Génère |
|--------|--------|
| `10-15` | VLANs 10, 11, 12, 13, 14, 15 |
| `10,20,30` | VLANs 10, 20, 30 |
| `10-12,20` | VLANs 10, 11, 12, 20 |

## Calcul VNI

```
VNI = Fabric_ID + Gateway_ID + VLAN_ID
```

### Exemples
- DC1_EXT + THC + VLAN 11 = **010211**
- DC1_MUT + INT + VLAN 20 = **020420**
- DC2_EXT + AGI + VLAN 50 = **030850**

## Tables de Référence

### Fabric IDs
| Datacenter | Périmètre | ID |
|------------|-----------|-----|
| DC1 | RAH | 00 |
| DC1 | EXT | 01 |
| DC1 | MUT | 02 |
| DC2 | EXT | 03 |
| DC2 | MUT | 04 |
| DC2 | RAH | 05 |

### Gateway IDs (extrait)
| Gateway | Type | ID |
|---------|------|-----|
| RTZ | Router | 01 |
| THC | Firewall | 02 |
| INO | Firewall | 03 |
| INT | Firewall | 04 |
| AGI | Firewall | 08 |
| EMO | Load Balancer | 11 |

*Liste complète dans VNI_CALCULATION.md*

## Test Sans Installation

```bash
# Extraire
tar -xzf netbox_ipfabric_generator.tar.gz
cd netbox_ipfabric_generator

# Lancer le test
python3 test_generator.py

# Ou tests unitaires
python3 tests.py
```

## Structure du CSV Généré

```csv
fabric,vrf,displayName,networkId,...
FABRIC_DC1_EXT,NA,V_DC1_EXT_THC_11,010211,...
```

Champs principaux :
- **fabric** : FABRIC_DC1_EXT
- **networkId** : VNI calculé (010211)
- **vlanId** : ID du VLAN (11)
- **displayName** : V_DC1_EXT_THC_11
- **networkName** : V_DC1_EXT_THC_11

## Fichiers Inclus

```
netbox_ipfabric_generator/
├── __init__.py               Plugin config
├── views.py                  Logique principale
├── utils.py                  Fonctions utilitaires
├── urls.py                   Routes
├── navigation.py             Menu Netbox
├── templates/                Interface web
├── setup.py                  Installation
├── test_generator.py         Test standalone
├── tests.py                  Tests unitaires
├── README.md                 Documentation complète
├── INSTALLATION.md           Guide d'installation détaillé
├── VNI_CALCULATION.md        Documentation VNI
├── INTERFACE.md              Description interface
└── QUICKSTART.md             Ce fichier
```

## Support

📖 **Documentation complète** : Voir README.md
🔧 **Installation détaillée** : Voir INSTALLATION.md
🔢 **Calcul VNI** : Voir VNI_CALCULATION.md
🖥️ **Interface** : Voir INTERFACE.md

## Dépannage Express

**Plugin non visible ?**
```bash
# Vérifier la config
grep netbox_ipfabric_generator /opt/netbox/netbox/netbox/configuration.py

# Vérifier les logs
sudo journalctl -u netbox -n 50
```

**Erreur de génération ?**
- Vérifier format VLANs (1-4094, pas d'espaces)
- Vérifier permissions fichiers
- Redémarrer Netbox

## Exemples Rapides

### Exemple 1 : Range simple
```
Entrée : DC1, EXT, THC, 10-12
Résultat : 3 lignes CSV pour VLANs 10, 11, 12
VNIs : 010210, 010211, 010212
```

### Exemple 2 : Liste mixte
```
Entrée : DC2, MUT, INT, 5,10-12,20
Résultat : 5 lignes CSV
VNIs : 04045, 040410, 040411, 040412, 040420
```

### Exemple 3 : VLAN unique
```
Entrée : DC1, MUT, AGI, 100
Résultat : 1 ligne CSV
VNI : 0208100
```

---

**Besoin d'aide ?** Consultez la documentation complète dans le dossier !
