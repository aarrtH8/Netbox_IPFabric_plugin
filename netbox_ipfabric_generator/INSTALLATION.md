# Guide d'Installation - Plugin Netbox IP Fabric CSV Generator

## 📋 Prérequis

- Netbox 3.5.0 ou supérieur
- Accès SSH au serveur Netbox
- Droits d'administration

## 🔧 Installation

### Méthode 1 : Installation directe (recommandée)

```bash
# 1. Se connecter au serveur Netbox
ssh user@votre-serveur-netbox

# 2. Copier le dossier du plugin
sudo cp -r netbox_ipfabric_generator /opt/netbox/netbox/netbox/plugins/

# 3. Donner les bonnes permissions
sudo chown -R netbox:netbox /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator
```

### Méthode 2 : Installation via pip (si packagé)

```bash
# Activer l'environnement virtuel de Netbox
source /opt/netbox/venv/bin/activate

# Installer le plugin
pip install netbox-ipfabric-generator
```

## ⚙️ Configuration

### 1. Éditer la configuration Netbox

```bash
sudo nano /opt/netbox/netbox/netbox/configuration.py
```

### 2. Ajouter le plugin dans PLUGINS

```python
# Dans configuration.py, trouver la section PLUGINS et ajouter :

PLUGINS = [
    'netbox_ipfabric_generator',
    # ... autres plugins
]

# Optionnel : configuration spécifique
PLUGINS_CONFIG = {
    'netbox_ipfabric_generator': {
        # Ajouter des options ici si nécessaire
    }
}
```

### 3. Collecter les fichiers statiques (si nécessaire)

```bash
source /opt/netbox/venv/bin/activate
cd /opt/netbox/netbox
python3 manage.py collectstatic --no-input
```

### 4. Redémarrer Netbox

```bash
sudo systemctl restart netbox netbox-rq
```

## ✅ Vérification de l'installation

1. Connectez-vous à votre interface Netbox
2. Vérifiez que le menu **"Plugins"** contient une entrée **"Générateur CSV"**
3. Cliquez dessus pour accéder à l'interface

## 🎯 Utilisation

### Interface Web

1. Allez dans **Plugins** → **Générateur CSV**
2. Remplissez le formulaire :
   - **Datacenter** : DC1 ou DC2
   - **Périmètre** : EXT, MUT ou RAH
   - **Gateway** : THC, INT, AGI, etc.
   - **VLAN IDs** : Format : `10-15,20,25`
3. Cliquez sur **"Générer et Télécharger le CSV"**

### Format des VLANs acceptés

| Format | Exemple | Résultat |
|--------|---------|----------|
| Range | `10-15` | VLANs 10, 11, 12, 13, 14, 15 |
| Liste | `10,20,30` | VLANs 10, 20, 30 |
| Mixte | `10-15,20,25-27` | VLANs 10-15, 20, 25-27 |

## 🧪 Test sans Netbox

Un script de test est fourni pour vérifier le fonctionnement sans avoir à installer le plugin :

```bash
cd netbox_ipfabric_generator
python3 test_generator.py
```

Suivez les instructions à l'écran pour générer un fichier CSV de test.

## 🔍 Dépannage

### Le plugin n'apparaît pas dans le menu

1. Vérifiez que le plugin est bien dans `/opt/netbox/netbox/netbox/plugins/`
2. Vérifiez la configuration dans `configuration.py`
3. Consultez les logs Netbox :
   ```bash
   sudo journalctl -u netbox -n 50
   ```

### Erreur 500 lors de l'accès

1. Vérifiez les permissions des fichiers :
   ```bash
   sudo chown -R netbox:netbox /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator
   ```

2. Redémarrez les services :
   ```bash
   sudo systemctl restart netbox netbox-rq
   ```

### Les VLANs ne se génèrent pas correctement

- Vérifiez le format des VLANs (1-4094)
- Assurez-vous d'utiliser le bon format : `10-15,20` (pas d'espaces)

## 📞 Support

Pour toute question ou problème :
1. Vérifiez la documentation
2. Consultez les logs Netbox
3. Contactez l'équipe de support

## 🔄 Mise à jour

Pour mettre à jour le plugin :

```bash
# 1. Arrêter Netbox
sudo systemctl stop netbox netbox-rq

# 2. Remplacer les fichiers
sudo cp -r netbox_ipfabric_generator /opt/netbox/netbox/netbox/plugins/

# 3. Redémarrer
sudo systemctl start netbox netbox-rq
```

## 🗑️ Désinstallation

```bash
# 1. Retirer de configuration.py
sudo nano /opt/netbox/netbox/netbox/configuration.py
# Supprimer 'netbox_ipfabric_generator' de PLUGINS

# 2. Supprimer le dossier
sudo rm -rf /opt/netbox/netbox/netbox/plugins/netbox_ipfabric_generator

# 3. Redémarrer
sudo systemctl restart netbox netbox-rq
```
