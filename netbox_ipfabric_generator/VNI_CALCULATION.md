# Documentation - Calcul des VNI (Network ID)

## 🔢 Formule de Calcul

Le VNI (Virtual Network Identifier) est calculé selon la formule suivante :

```
VNI = Fabric_ID + Gateway_ID + VLAN_ID
```

**Attention :** Tous les composants sont concaténés sans séparateur et sans zéros de padding.

## 📊 Tables de Référence

### Table 1 : Fabric IDs

| Index | Datacenter | Périmètre | Clé Fabric | Fabric ID |
|-------|------------|-----------|------------|-----------|
| 0 | DC1 | RAH | DC1_RAH | **00** |
| 1 | DC1 | EXT | DC1_EXT | **01** |
| 2 | DC1 | MUT | DC1_MUT | **02** |
| 3 | DC2 | EXT | DC2_EXT | **03** |
| 4 | DC2 | MUT | DC2_MUT | **04** |
| 5 | DC2 | RAH | DC2_RAH | **05** |

### Table 2 : Gateway IDs

| Gateway | Type | Gateway ID |
|---------|------|------------|
| (vide) | - | **00** |
| RTZ | Router | **01** |
| THC | Firewall | **02** |
| INO | Firewall | **03** |
| ALC | Firewall | **04** |
| EXT | Firewall | **05** |
| WFG | Firewall | **06** |
| AGE | Firewall | **07** |
| AGI | Firewall | **08** |
| SOR | Router | **09** |
| BBF | Router | **10** |
| EMO | Load Balancer | **11** |
| MNA | Firewall | **12** |
| RAH | Firewall | **13** |
| CLB | Firewall | **14** |

**Note :** Les gateways USR et INT partagent les IDs 03 et 04 respectivement dans certains contextes.

## 📝 Exemples de Calcul

### Exemple 1 : DC1_EXT + THC + VLAN 11

```
Fabric ID  : 01  (DC1_EXT)
Gateway ID : 02  (THC)
VLAN ID    : 11
────────────────────────────
VNI        : 010211
```

**Résultat :** `010211`

### Exemple 2 : DC1_MUT + INT + VLAN 20

```
Fabric ID  : 02  (DC1_MUT)
Gateway ID : 04  (INT)
VLAN ID    : 20
────────────────────────────
VNI        : 020420
```

**Résultat :** `020420`

### Exemple 3 : DC2_EXT + AGI + VLAN 5

```
Fabric ID  : 03  (DC2_EXT)
Gateway ID : 08  (AGI)
VLAN ID    : 5
────────────────────────────
VNI        : 0308 5
```

**Résultat :** `03085`

### Exemple 4 : DC2_RAH + EMO + VLAN 100

```
Fabric ID  : 05  (DC2_RAH)
Gateway ID : 11  (EMO)
VLAN ID    : 100
────────────────────────────
VNI        : 0511100
```

**Résultat :** `0511100`

## 🎯 Règles Importantes

### Format du VNI

1. **Pas de zéros de padding** : Le VLAN ID n'a pas de zéros devant
   - VLAN 5 → `5` (pas `05` ou `005`)
   - VLAN 100 → `100` (pas `0100`)

2. **Concaténation directe** : Tous les éléments sont collés ensemble
   - Pas de tirets : ~~`01-02-11`~~
   - Pas de points : ~~`01.02.11`~~
   - Format correct : `010211`

3. **Longueur variable** : Le VNI peut avoir une longueur différente selon le VLAN
   - VLAN 5 → VNI sur 5 chiffres : `01025`
   - VLAN 100 → VNI sur 7 chiffres : `0102100`
   - VLAN 4094 → VNI sur 8 chiffres : `01024094`

## 📋 Tableau Récapitulatif

| DC | Périmètre | Gateway | VLAN | Fabric ID | Gw ID | VNI |
|----|-----------|---------|------|-----------|-------|-----------|
| DC1 | EXT | THC | 11 | 01 | 02 | 010211 |
| DC1 | MUT | INT | 20 | 02 | 04 | 020420 |
| DC1 | MUT | INT | 11 | 02 | 04 | 020411 |
| DC2 | EXT | AGI | 50 | 03 | 08 | 030850 |
| DC2 | MUT | THC | 100 | 04 | 02 | 0402100 |
| DC1 | RAH | BBF | 5 | 00 | 10 | 00105 |

## 🔍 Validation

Pour valider un VNI :

1. **Longueur minimale** : 5 caractères (00 + 00 + 1)
2. **Longueur maximale** : 8 caractères (05 + 14 + 4094)
3. **Format** : Uniquement des chiffres
4. **Décomposition** :
   - 2 premiers chiffres : Fabric ID (00-05)
   - 2 chiffres suivants : Gateway ID (00-14)
   - Reste : VLAN ID (1-4094)

## 🧮 Calcul Inverse (depuis un VNI)

Pour retrouver les composants depuis un VNI :

```python
vni = "010211"

fabric_id = vni[0:2]    # "01"
gateway_id = vni[2:4]   # "02"
vlan_id = vni[4:]       # "11"

# Recherche dans les tables de mapping
# Fabric ID "01" → DC1_EXT
# Gateway ID "02" → THC
# VLAN ID "11" → VLAN 11
```

## 💡 Notes Techniques

- Le VNI est unique pour chaque combinaison Datacenter/Périmètre/Gateway/VLAN
- Il est utilisé comme identifiant réseau dans IP Fabric
- Le format garantit l'unicité et permet une identification rapide
- Les VNI sont ordonnés logiquement (même datacenter → VNI proches)
