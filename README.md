# 📚 Brightspace Agenda — Devoirs & Live Sessions

Suivi des devoirs, live sessions et ateliers de groupe pour tout établissement utilisant **Brightspace by D2L**.
Un seul fichier HTML + un backend PHP léger, hébergeable sur ton propre serveur ou en statique (mode invité uniquement).

🔗 **[github.com/nidobyte-fr/Brightspace_agenda](https://github.com/nidobyte-fr/Brightspace_agenda)**
📄 **Licence MIT** — libre d'utilisation, modification et redistribution.

---

## 📁 Fichiers

| Fichier | Rôle |
|---|---|
| `index.html` | Dashboard principal — toute l'interface |
| `proxy.php` | Proxy ICS pour le mode invité (contourne le CORS Brightspace) |
| `api.php` | Backend du mode connecté (auth, état, URL ICS, partage) |
| `setup.php` | Configuration initiale — mot de passe, token de partage |
| `test-proxy.php` | Diagnostic réseau/PHP — **à supprimer après usage** |
| `manifest.json` | Manifest PWA — installation sur Android/iOS/Desktop |
| `sw.js` | Service Worker — cache offline + notifications + sync périodique |
| `icon-192.png` / `icon-512.png` | Icônes PWA |
| `apple-touch-icon.png` | Icône iOS |
| `data/` | Dossier créé automatiquement — `config.json`, `state.json` |

---

## 🔐 Modes de fonctionnement

### Mode invité (aucune configuration requise)
- URL ICS et état stockés dans le `localStorage` du navigateur
- Utilise `proxy.php` pour récupérer le calendrier Brightspace (proxies publics en cascade)
- Tous les onglets disponibles, y compris **Ateliers** (URL ICS privée optionnelle, stockée localement)

### Mode connecté (1 compte, persistance serveur)
- Login par mot de passe (bcrypt PHP)
- URL ICS Brightspace + URL ICS privée stockées dans `data/config.json` — jamais exposées au navigateur
- État (rendus, attributions, notes) stocké dans `data/state.json`, synchronisé sur tous les appareils
- **Nom personnalisé** du dashboard configurable dans les paramètres
- Notifications en arrière-plan via Periodic Background Sync (app fermée, Chrome/Edge installés)
- **Exporter l'agenda** (paramètres → « Exporter l'agenda ») : 2 liens `?action=export_ics&token=…`
  à ajouter comme calendrier par abonnement (Google/Outlook/Apple). Chaque flux est régénéré à la
  volée à chaque requête depuis les calendriers sources, donc ajouts/suppressions/modifications
  suivent automatiquement au fil des rafraîchissements périodiques du client abonné :
  - **Lien abonnement privé** : toujours tout inclus (devoirs, live sessions, ateliers/groupe),
    y compris les liens Teams/virtual-room — usage perso
  - **Lien abonnement public** : mêmes événements filtrés par type (case à cocher indépendante par
    type — Devoirs / Live sessions / Ateliers), sans aucun lien ni corps de description (infos de
    connexion, codes, etc. entièrement retirés) — pensé pour être partagé à des proches
  - Chaque lien a son propre token, régénérable/désactivable indépendamment
  - Les événements masqués/ignorés (onglet Ateliers) sont exclus des deux flux

### Mode lecture seule — lien de partage
- URL : `https://ton-domaine/index.html?share=TOKEN`
- Accès en lecture seule à tous les onglets, dont **Ateliers** (attributions visibles, sans édition)
- URLs privées Brightspace et groupe jamais exposées
- ⚙ Paramètres accessible pour configurer les **notifications** (réglages propres à l'appareil)
- Bouton "Installer l'app" masqué (le start_url du manifest ne contient pas le token)

---

## 🚀 Installation sur serveur auto-hébergé

### Prérequis PHP
```bash
sudo apt install php8.2-curl
sudo systemctl restart apache2
```

### Déploiement
1. Upload tous les fichiers dans le dossier servi (Apache/Nginx)
2. Visite `https://ton-domaine/setup.php` → définis ton mot de passe
3. Le dossier `data/` est créé automatiquement avec `.htaccess` bloquant l'accès direct
4. Supprime `setup.php` et `test-proxy.php` après configuration

### Mises à jour
À chaque modification de `index.html` ou `sw.js`, incrémenter `SHELL_VER` dans `sw.js` pour invalider le cache PWA.

---

## 📱 PWA — Installation en app

- **Android** : Chrome → ⋮ → "Ajouter à l'écran d'accueil" ou bouton **↓ Installer l'app**
- **iOS** : Safari → bouton partage → "Sur l'écran d'accueil"
- **Desktop** : Chrome → icône d'installation dans la barre d'adresse

Mode offline : Service Worker cache le dernier ICS et l'état des rendus.

---

## ✨ Fonctionnalités

### Interface globale
- **Bouton ℹ️ "À propos"** : description de l'app, notice d'utilisation, lien GitHub
- **Entête sticky compacte** au scroll (titre + badge mode toujours visibles), barre d'onglets et filtres sticky
- **Chip "Prochain événement"** : prochaine live session OU atelier groupe, selon l'échéance la plus proche ; compte à rebours `"Dans X min"` quand < 60 min
- **Navigation par swipe** gauche/droite entre les onglets (mobile) ; changement d'onglet revient au début du contenu
- **Bouton ↑ retour en haut** (flottant, apparaît après 300 px)
- **Badges semaine/total** sur les onglets Devoirs et Ateliers (ex. `3/12`) : le premier nombre exclut les éléments de la semaine déjà rendus ou passés
- Thème clair / sombre / système · Design responsive mobile et desktop

### Onglet Agenda *(premier onglet, toujours visible)*
- **Vue semaine** combinée : devoirs, live sessions et ateliers sur la même grille ou liste
  - Mode **Grille** : créneaux horaires (08h–20h) + ligne dédiée "tout-le-jour" pour les devoirs
  - Mode **Liste** : chronologique par jour, devoirs en tête
  - Légende : Live (teal) · Atelier (vert) · Sous-groupe (orange) · Devoir (violet)
  - Navigation semaine ← → · bouton retour à la semaine courante
- **Charge par semaine** : histogramme des échéances sur 8 semaines, tooltip détaillant chaque devoir
- **Planning des cours** (Gantt) : durées des live sessions par matière, ligne "Aujourd'hui", charge hebdomadaire

### Onglet Devoirs
- Détection automatique : `Assessment`, `Co-construction`, `à échéance`
- Nettoyage des titres (séparateurs résiduels, suffixe `à échéance`)
- Compte à rebours coloré : rouge ≤ 3j · orange ≤ 7j · vert ≥ 15j
- Filtres **Passés**, **Rendus** et **Notés** alignés à droite, persistants entre sessions
- **Case "Noté"** sur chaque devoir → chip `—/—` ou `12/20` cliquable → formulaire inline de saisie de note (pts / total) avec prévisualisation en temps réel ramenée sur 20
- Boutons Copier tâche / Google Cal. / Outlook masqués quand le devoir est rendu
- **Atelier lié** affiché sur tous les devoirs (individuels et collectifs), uniquement si lié explicitement via l'onglet Ateliers
- Filtres par type (Individuel/Collectif) et discipline, avec chips de discipline sticky

### Onglet Live Sessions
- Détection : `Cours distanciel`, `virtual-room`, URLs Teams
- **Sous-groupes** (depuis le calendrier privé) affichés avec badge orange, filtrables via chip "Sous-groupes"
- Boutons Rejoindre / Google Cal. / Outlook masqués pour les sessions passées
- Filtres : Toutes / Live Sessions / Sous-groupes · Passées

### Onglet Ateliers *(tous modes)*
- **Source** : calendrier ICS privé (Outlook 365, Google Calendar...)
  - Mode connecté : URL stockée côté serveur, jamais exposée
  - Mode invité : URL + attributions en `localStorage`
  - Mode partage : attributions visibles en lecture seule
- Liste avec filtres **Tous / Non lié** et **Passés / Masqués** (persistants), pagination
- **Attribution** : lier un événement à une matière + devoir précis, ou désigner formellement "Sous-groupe live session"
- **Masquer** : exclut un événement non pertinent de tous les calculs et affichages
- Lien de réunion extrait automatiquement (Teams, virtual-room) → bouton **Rejoindre** + Google Cal. / Outlook

### Onglet Notes *(visible dès qu'un devoir est coché "Noté")*
- Synthèse en lecture seule — la saisie des notes se fait depuis l'onglet **Devoirs**
- Regroupement par **matière** (header sticky avec moyenne globale de la matière)
- Sections **Individuels** / **Collectifs** avec moyenne par type
- Badge `N/X` : devoirs avec note saisie / total cochés "Noté"
- Formulaire inline cliquable depuis le badge coloré de chaque card
- Filtres : type (Tous / Individuels / Collectifs) · matière · **En attente** (devoirs sans note saisie)
- Codes couleur : vert ≥ 70 % · bleu ≥ 50 % · orange ≥ 30 % · rouge < 30 %

### Onglet Progression
- Cartes par matière : barre de progression, répartition individuel/collectif
- **Moyennes de notes** par matière (individuels et collectifs) si des notes sont saisies
- Ateliers et sous-groupes comptés par matière (si attribués)
- **Ateliers par matière** : tableau récapitulatif (ateliers, sous-groupes, prochaine échéance)

### 🔔 Notifications *(tous modes, réglages par appareil)*
Section dans ⚙ Paramètres.

| Déclencheur | Condition |
|---|---|
| Devoir non rendu approchant | J−3 et J−1, groupées si plusieurs devoirs |
| Devoir collectif sans atelier | Échéance ≤ 7j, aucun atelier lié |
| Programme du jour | Sessions + ateliers du jour avec horaires (une fois/jour) |
| Événement imminent | 15 min avant, avec bouton Rejoindre si lien de réunion |

- Réglages en `localStorage` (indépendants entre appareils)
- Anti-doublon avec purge automatique après 3 jours
- **Periodic Background Sync** (Chrome/Edge, PWA installée) : notifications même app fermée
- PWA Android : notifications via Service Worker avec actions (Rejoindre, Voir)
- ⚠️ Mode invité : fonctionne uniquement tant qu'un onglet de l'app est ouvert

---

## 🆕 Notes de version

### v27-v28 · 10 juillet 2026 · Correction du pont widgets
- Pont de données widgets réparé : mauvais nom de plugin (`CapacitorWidgetBridge` au lieu de `WidgetBridgePlugin`) et méthode inexistante (`sendWidgetData`), erreurs jusque-là masquées par un `catch` vide
- Ajout de `setRegisteredWidgets()` (une fois par session) puis de `reloadAllTimelines()` après l'écriture des données
- Ajout des clés `week_fixed`, `week_sliding` et `charge_weeks` au payload : absentes depuis l'introduction des widgets semaine/charge, ce qui les laissait vides

### v33-v35 · 11 juillet 2026 · Refonte des 7 widgets
- Taille par défaut standardisée à 3×1 pour les sept widgets (Prochain événement, Agenda du jour, À rendre, Progression, Semaine fixe, Semaine glissante, Charge par semaine)
- Le widget « Cette semaine » affiche 7 jours au lieu de 5
- Code matière visible sur tous les widgets, y compris les ateliers (résolu via l'attribution de matière `getGroupTag(uid)?.subject`, le champ code n'existant pas directement sur les événements de groupe)
- Widgets « Prochain événement » et « Agenda du jour » repensés : icônes par type d'événement, badge d'urgence coloré, bouton « Rejoindre » séparé
- Correctifs : nombre de lignes fixe sur Progression/Charge (l'ancien calcul adaptatif était trop conservateur et gaspillait l'espace), suppression d'un point d'indicateur en double sur Agenda du jour, colonne horaire élargie pour éviter le retour à la ligne sur les widgets semaine, exclusion des matières archivées du widget Progression
- Payload widgets en v3 : ajout des champs code, intervenant, lien de réunion et statut « en cours »
- Sept nouvelles ressources drawable pour les icônes de type d'événement

### 3.1 · 24 décembre 2026 · Lien de partage reconnu au premier lancement
- **Correctif** : en mode Serveur, coller le lien de partage complet suffit ; l'adresse du serveur et le token sont détectés automatiquement, quel que soit le champ utilisé
- Le lien est accepté sans `https://` et avec un sous-dossier ; une adresse de serveur terminée par `/index.html` fonctionne aussi avec un mot de passe

### Hérité du dépôt web (fichier `index.html` partagé)
- Archivage des matières terminées, tableau « Moyennes par matière », correctif de semaine ISO. Détail dans le README du dépôt web (`E:\GIT\Brightspace_agenda`)

> ⚠️ Connu : `WidgetUpdateReceiver` et l'action `com.brightspaceagenda.WIDGET_UPDATE` restent orphelins, rien ne les déclenche encore

---

## 🏗 Build Android automatique

Le workflow [`Android`](.github/workflows/android.yml) construit l'application sur GitHub, sans poste de développement :

- chaque pull request et chaque push sur `master` compile un **APK de debug** pour vérifier que l'application se construit ; il n'est pas conservé, car les artefacts d'un dépôt public sont téléchargeables par tout compte GitHub ;
- sur `master` (ou lancé à la main depuis l'onglet *Actions*), si la clé d'importation est dans les secrets du dépôt, il produit l'**AAB et l'APK signés** pour le Play Store, après avoir vérifié que le certificat est bien celui déclaré dans la Play Console.

Sur `master`, chaque nouveau `versionName` crée aussi une **Release GitHub en brouillon** `vX.Y` avec l'AAB et l'APK signés. Un brouillon n'est visible que des membres du dépôt : l'application est payante, ne publie pas ces releases.

La même nouvelle version est ensuite **envoyée sur la piste de test du Play Store** (test fermé `alpha` par défaut, variable `PLAY_TRACK` ; statut `completed` ou `draft`, variable `PLAY_RELEASE_STATUS`), avec les notes de `android/release-notes/fr-FR.txt` si le fichier existe. La production n'est jamais publiée automatiquement : elle se valide dans la Play Console.

Secrets attendus : `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD` et, pour le Play Store, `PLAY_SERVICE_ACCOUNT_JSON`. Variable : `ANDROID_UPLOAD_CERT_SHA256`. Le détail est en tête du workflow.

## 🔒 Sécurité

| Élément | Protection |
|---|---|
| Token ICS Brightspace | Jamais exposé au navigateur |
| URL ICS privée | Auth ou share token requis |
| Mot de passe | bcrypt |
| Dossier `data/` | `.htaccess` Deny all |
| Token de partage | 32 caractères aléatoires, révocable |
| Anti-brute-force | Délai 1s |
| SSRF Brightspace | Domaine `brightspace.com` uniquement |
| ICS privée | HTTPS requis, tout domaine |

---

## 🗂 Structures de données

### `data/config.json`
```json
{
  "password_hash": "$2y$...",
  "share_token": "abc123...",
  "ics_url": "https://[school].brightspace.com/...",
  "private_ics_url": "https://outlook.office365.com/...",
  "dashboard_name": "Master Management 2026"
}
```

### `data/state.json`
```json
{
  "rendus": { "uid-devoir": true },
  "group_tags": {
    "uid-atelier": { "subject": "PGMC05", "subjectName": "...", "devoirUid": "uid" },
    "uid-sous-groupe-manuel": { "subject": "PGMC09", "subjectName": "...", "devoirUid": "__subgroup__" },
    "uid-ignoré": { "ignored": true }
  },
  "grades": {
    "uid-devoir": { "pts": "12", "total": "20" }
  }
}
```

### `localStorage` (par appareil)

| Clé | Contenu |
|---|---|
| `bsa_ics_url_v2` | URL ICS Brightspace (invité) |
| `bsa_rendu_v1` | Rendus (invité) |
| `bsa_private_ics_url_v1` | URL ICS privée (invité) |
| `bsa_group_tags_v1` | Attributions + exclusions (invité) |
| `bsa_grades_v1` | Notes des devoirs (invité) |
| `bsa_theme` | Thème |
| `bsa_notif_settings_v1` | Préférences notifications |
| `bsa_notif_sent_v1` | Anti-doublon notifications |
| `bsa_filter_prefs_v1` | État des checkboxes (Passés/Rendus/Notés/Masqués) |
| `bsa_guest_share_token_v1` | Token de partage (mode invité) |
| `bsa_guest_share_server_v1` | URL serveur (mode invité connecté à distance) |
| `bsa_remote_cfg_v1` | Configuration distante |

### IndexedDB `brightspace-pbs` (partagée app ↔ Service Worker)

| Clé | Contenu |
|---|---|
| `pbs-config` | Mode (connecté/partage/invité) + token de partage |
| `notif-prefs` | Copie des préférences de notification pour la sync en arrière-plan |
| `notif-sent` | Anti-doublon partagé entre `setInterval` (app) et `periodicsync` (SW) |

---

## 📄 Licence

MIT License — Copyright (c) 2025 Nidobyte

Compatible avec tout établissement utilisant Brightspace by D2L.
