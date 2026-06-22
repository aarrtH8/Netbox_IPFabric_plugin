# Interface Utilisateur - Captures d'écran

## 🖥️ Vue Principale du Générateur

L'interface du plugin se présente comme suit :

```
╔══════════════════════════════════════════════════════════════════╗
║  🔌 Générateur CSV IP Fabric                                     ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Remplissez le formulaire ci-dessous pour générer un fichier    ║
║  CSV prêt à importer dans IP Fabric.                            ║
║                                                                  ║
║  ┌────────────────────────────────────────────────────────────┐ ║
║  │ 1. Datacenter                                              │ ║
║  │ [DC1 ▼]                                                    │ ║
║  └────────────────────────────────────────────────────────────┘ ║
║                                                                  ║
║  ┌────────────────────────────────────────────────────────────┐ ║
║  │ 2. Périmètre                                               │ ║
║  │ [EXT ▼]                                                    │ ║
║  └────────────────────────────────────────────────────────────┘ ║
║                                                                  ║
║  ┌────────────────────────────────────────────────────────────┐ ║
║  │ 3. Gateway / Environnement                                 │ ║
║  │ [THC - Firewall ▼]                                         │ ║
║  └────────────────────────────────────────────────────────────┘ ║
║                                                                  ║
║  ┌────────────────────────────────────────────────────────────┐ ║
║  │ 4. VLAN IDs                                                │ ║
║  │ [10-15,20,25_______________________________________]       │ ║
║  │ Ex: 10-15,20,25 (range ou valeurs séparées par virgules)  │ ║
║  └────────────────────────────────────────────────────────────┘ ║
║                                                                  ║
║  ──────────────────────────────────────────────────────────────  ║
║                                                                  ║
║  ┌────────────────────────────────────────────────────────────┐ ║
║  │         📥 Générer et Télécharger le CSV                   │ ║
║  └────────────────────────────────────────────────────────────┘ ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
```

## 📋 Section Aide

En dessous du formulaire, une carte d'aide affiche :

```
╔══════════════════════════════════════════════════════════════════╗
║  ℹ️ Aide                                                         ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  Format des VLANs :                                             ║
║  • Range : 10-15 (génère les VLANs 10, 11, 12, 13, 14, 15)     ║
║  • Liste : 10,20,30 (génère les VLANs 10, 20, 30)              ║
║  • Mixte : 10-15,20,25-27 (combinaison de ranges et valeurs)   ║
║                                                                  ║
║  Structure du VNI :                                             ║
║  Le VNI (networkId) est calculé automatiquement selon :         ║
║  Fabric ID + Gateway ID + VLAN ID                               ║
║                                                                  ║
║  Exemple : DC1_EXT + THC + VLAN 11 = 010211                     ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
```

## 🎨 Couleurs et Style

- **Fond du formulaire** : Blanc (#FFFFFF)
- **En-tête** : Bleu Netbox (#0d6efd)
- **Bouton de génération** : Vert (#28a745)
- **Texte d'aide** : Gris clair (#6c757d)
- **Champs de formulaire** : Bordures grises arrondies

## 📊 Résultat Après Génération

Après avoir cliqué sur le bouton, le navigateur télécharge automatiquement un fichier :

```
Nom du fichier : ipfabric_DC1_EXT_THC_vlans_10-25.csv
Type : text/csv
Taille : ~2 KB (selon le nombre de VLANs)
```

## 🔄 Flux Utilisateur

1. **Accès** : Plugins → Générateur CSV
2. **Saisie** : Remplir les 4 champs du formulaire
3. **Validation** : Clic sur "Générer et Télécharger le CSV"
4. **Téléchargement** : Fichier CSV téléchargé automatiquement
5. **Import** : Fichier prêt pour IP Fabric

## 📱 Responsive Design

L'interface s'adapte aux différentes tailles d'écran :

- **Desktop** (> 768px) : Largeur de 8 colonnes centrées
- **Tablette** (768px) : Largeur complète avec marges
- **Mobile** (< 576px) : Largeur complète, boutons empilés

## ⚠️ Messages d'Erreur

En cas d'erreur, un message s'affiche :

```
╔══════════════════════════════════════════════════════════════════╗
║  ❌ Erreur                                                        ║
╠══════════════════════════════════════════════════════════════════╣
║  Les VLANs doivent être entre 1 et 4094                          ║
╚══════════════════════════════════════════════════════════════════╝
```

Ou :

```
╔══════════════════════════════════════════════════════════════════╗
║  ❌ Erreur dans le format des VLANs                               ║
╠══════════════════════════════════════════════════════════════════╣
║  Format invalide. Utilisez: 10-15,20,25                          ║
╚══════════════════════════════════════════════════════════════════╝
```
