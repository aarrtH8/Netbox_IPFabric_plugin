# Guide de Mise à Jour v1 → v2

## 🆕 Nouveautés de la Version 2

### Fonctionnalités Ajoutées

✅ **Import direct dans Netbox** avec validation préalable  
✅ **Création automatique des Tenants** (format: THS / {GATEWAY})  
✅ **Assignment automatique du VNI** en Custom Field  
✅ **Détection des conflits** (VLANs déjà existants)  
✅ **Interface améliorée** avec deux boutons d'action  

### Compatibilité

- ✅ Compatible avec Netbox 3.5.0+
- ✅ Rétrocompatible : la génération CSV fonctionne toujours
- ✅ Le template utilise maintenant `base/layout.html` au lieu de `base.html`

## 📦 Installation de la Mise à Jour

### Option 1 : Mise à Jour Propre (Recommandée)

```bash
# 1. Arrêter Netbox
sudo systemctl stop netbox netbox-rq

# 2. Sauvegarder l'ancienne version (optionnel)
sudo mv /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator \
        /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator.old

# 3. Extraire la nouvelle version
tar -xzf netbox_ipfabric_generator_v2.tar.gz
sudo cp -r netbox_ipfabric_generator /opt/netbox/netbox/netbox/plugins/

# 4. Donner les permissions
sudo chown -R netbox:netbox /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator

# 5. Redémarrer Netbox
sudo systemctl start netbox netbox-rq
```

### Option 2 : Mise à Jour In-Place

```bash
# 1. Extraire dans un dossier temporaire
tar -xzf netbox_ipfabric_generator_v2.tar.gz -C /tmp/

# 2. Copier uniquement les fichiers modifiés
sudo cp /tmp/netbox_ipfabric_generator/views.py \
        /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator/

sudo cp /tmp/netbox_ipfabric_generator/urls.py \
        /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator/

sudo cp /tmp/netbox_ipfabric_generator/templates/netbox_ipfabric_generator/generator.html \
        /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator/templates/netbox_ipfabric_generator/

# 3. Permissions
sudo chown -R netbox:netbox /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator

# 4. Redémarrer
sudo systemctl restart netbox netbox-rq
```

## ⚙️ Configuration Requise (NOUVEAU)

Pour utiliser la fonctionnalité d'import, vous devez configurer les éléments suivants dans Netbox :

### 1. Créer le Tenant Group "THS"

**Navigation** : Organization → Tenant Groups

1. Cliquez sur **Add**
2. **Name** : `THS`
3. **Slug** : `ths` (auto)
4. **Create**

### 2. Créer le Custom Field "VNI"

**Navigation** : Customization → Custom Fields

1. Cliquez sur **Add**
2. **Name** : `VNI`
3. **Type** : **Text**
4. **Content types** : Cochez **IPAM > VLAN**
5. **Create**

### 3. Créer/Vérifier les VLAN Groups

**Navigation** : IPAM → VLAN Groups

Assurez-vous d'avoir les VLAN Groups correspondant à vos fabrics :
- `FABRIC_DC1_RAH`
- `FABRIC_DC1_EXT`
- `FABRIC_DC1_MUT`
- `FABRIC_DC2_EXT`
- `FABRIC_DC2_MUT`
- `FABRIC_DC2_RAH`

📖 **Guide complet** : Voir [NETBOX_SETUP.md](NETBOX_SETUP.md)

## ✅ Vérification de la Mise à Jour

1. Connectez-vous à Netbox
2. Allez dans **Plugins** → **Générateur CSV**
3. Vérifiez que vous voyez **deux boutons** :
   - "Valider et Importer dans Netbox" (nouveau)
   - "Télécharger le CSV" (existant)

## 🧪 Test de la Nouvelle Fonctionnalité

### Test 1 : Validation Simple

1. Remplissez le formulaire avec un VLAN de test (ex: 999)
2. Cliquez sur **"Valider et Importer dans Netbox"**
3. Vous devriez voir :
   - ✅ Résumé de validation
   - ✅ Liste des VLANs à créer
   - ✅ Bouton "Confirmer l'Import"

### Test 2 : Import Réel

1. Utilisez un VLAN que vous voulez vraiment créer
2. Validez et confirmez l'import
3. Vérifiez dans **IPAM** → **VLANs** que le VLAN est créé avec :
   - Le bon VLAN Group
   - Le Tenant "THS / {GATEWAY}"
   - Le Custom Field VNI rempli

## 📝 Changelog Détaillé

### Fichiers Modifiés

| Fichier | Changements |
|---------|-------------|
| `views.py` | Ajout de 2 nouvelles fonctions : `validate_import()`, `import_vlans()` |
| `urls.py` | Ajout de 2 nouvelles routes : `/validate/`, `/import/` |
| `generator.html` | Refonte complète avec AJAX pour validation/import |
| `README.md` | Documentation de la fonctionnalité d'import |

### Nouveaux Fichiers

| Fichier | Description |
|---------|-------------|
| `NETBOX_SETUP.md` | Guide de configuration Netbox |
| `UPGRADE.md` | Ce fichier |

### Fichiers Inchangés

| Fichier | Note |
|---------|------|
| `utils.py` | Fonctions utilitaires identiques |
| `__init__.py` | Configuration du plugin identique |
| `navigation.py` | Menu identique |
| `setup.py` | Installation identique |

## 🔄 Retour en Arrière (Rollback)

Si vous rencontrez des problèmes, vous pouvez revenir à la v1 :

```bash
# 1. Arrêter Netbox
sudo systemctl stop netbox netbox-rq

# 2. Restaurer l'ancienne version
sudo rm -rf /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator
sudo mv /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator.old \
        /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator

# 3. Redémarrer
sudo systemctl start netbox netbox-rq
```

## 🆘 Problèmes Courants

### Erreur : "Le Tenant Group 'THS' n'existe pas"
→ Créez le Tenant Group comme indiqué dans la section Configuration

### Erreur : "Le Custom Field 'VNI' n'existe pas"
→ Créez le Custom Field comme indiqué dans la section Configuration

### Les boutons ne s'affichent pas
→ Videz le cache de votre navigateur (Ctrl+F5)
→ Vérifiez les logs : `sudo journalctl -u netbox -n 50`

### Erreur 500 lors de la validation
→ Vérifiez les permissions du user Netbox
→ Consultez les logs détaillés

## 📞 Support

Si vous rencontrez des problèmes :
1. Consultez [NETBOX_SETUP.md](NETBOX_SETUP.md)
2. Vérifiez les logs Netbox
3. Testez avec la fonction CSV uniquement (doit toujours fonctionner)

## ✨ Améliorations Futures

Suggestions pour les prochaines versions :
- [ ] Support des sites Netbox
- [ ] Export/Import de configurations complètes
- [ ] Historique des imports
- [ ] Bulk delete de VLANs

---

**Version actuelle** : 2.0.0  
**Date de release** : Décembre 2024  
**Compatibilité** : Netbox 3.5.0+
