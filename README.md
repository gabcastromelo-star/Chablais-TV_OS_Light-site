# Site de Chablais TV OS Light

Site de présentation en 8 langues (anglais, français, allemand, italien, espagnol, portugais, néerlandais, chinois), avec une
copie automatique du projet [Chablais TV OS Light](https://github.com/gabcastromelo-star/Chablais-TV_OS_Light).

## Lancer le site

Il faut Docker, et environ 2 Go libres pour l'image ISO.

```sh
docker compose up -d --build
```

Le site répond sur `http://localhost:8088`, seulement sur cet ordinateur. La page **Code** se remplit en quelques secondes ; l'image ISO
arrive ensuite (environ 800 Mo). Le bouton de téléchargement s'active quand elle est prête.

## Réglages

Copiez `.env.exemple` sous le nom `.env`, modifiez-le, puis relancez la commande.

| Réglage | Effet | Par défaut |
|---|---|---|
| `PORT` | port du site sur le serveur | `8088` |
| `SITE_ADRESSE` | `127.0.0.1` : cet ordinateur seulement ; `0.0.0.0` : aussi les appareils du réseau | `127.0.0.1` |
| `SITE_MEMOIRE`, `COPIE_MEMOIRE`, `CONTACT_MEMOIRE` | mémoire que chaque partie peut prendre | `256m`, `512m`, `128m` |
| `ADRESSE` | adresse publique (ex. `https://chablais-os.ch`) : plan du site pour les moteurs de recherche, image et titre quand on partage un lien | vide |
| `CONTACT` | e-mail affiché en bas de page, visible par tous | aucun |
| `RESPONSABLE` | nom affiché dans la politique de confidentialité | Gabriel Castro Melo |
| `EMAIL_DONNEES` | e-mail affiché dans la politique de confidentialité, visible par tous | gabrielcastromelo@etik.com |
| `TV_PLACES` | TV virtuelles allumées en même temps sur la page Démo | `2` |
| `TV_MINUTES` | durée d'un essai, en minutes | `10` |
| `TV_INACTIF` | extinction après … minutes sans action ; une vidéo ou une radio en cours compte comme une action | `2` |
| `TV_FILE` | visiteurs acceptés dans la file d'attente | `20` |
| `TV_MEMOIRE`, `TV_PROCESSEURS` | mémoire et processeurs que la démo peut prendre | `1500m`, `2` |
| `MINUTES` | temps entre deux vérifications de GitHub | `15` |

## Mettre le site en ligne

Le site n'impose aucun proxy. Il faut seulement que celui-ci apporte le HTTPS, garde le nom de domaine (`Host`), envoie
`X-Forwarded-Proto: https` et laisse passer les WebSockets.

- **Proxy ou tunnel installé sur le même ordinateur** : dirigez-le vers `http://localhost:8088`.
- **Proxy dans Docker** (Traefik, Caddy, Nginx Proxy Manager, tunnel…) : dans `.env`, écrivez le nom de son réseau Docker
  dans `RESEAU_PROXY` et votre nom de domaine dans `DOMAINE`, puis lancez :

  ```sh
  docker compose -f docker-compose.yml -f docker-compose.proxy.yml up -d --build
  ```

  Traefik trouve le site tout seul. Les autres le joignent sur `http://chablais-site:8080`.

Avant d'ouvrir le site : choisissez un long mot de passe pour `MESSAGES_MOTDEPASSE`, et ne reliez jamais la page privée
(port 8089) au proxy.

## Mises à jour de sécurité

Une fois par mois, refaites les images avec les dernières corrections :

```sh
docker compose build --pull --no-cache
docker compose up -d
```

Avec un proxy dans Docker, ajoutez les deux mêmes `-f` à chaque commande.

## Version du site

Le fichier `VERSION` contient le numéro affiché en bas des pages et sur la page des messages. Changez-le à chaque
nouvelle version du site ; il ne dépend pas de la version de Chablais TV OS Light.

## Messages et gestion du site

Une page privée, à part du site, s'ouvre sur `http://localhost:8089`. L'onglet **Messages** montre ceux de la page Contact.
L'onglet **Traductions** montre les corrections proposées sur la page Contribution et les réunit dans un rapport à
télécharger, pour les reporter dans les langues du système. Rien n'est publié tout seul.
L'onglet **Site** montre la version et l'image ISO copiées, lance une vérification de GitHub, et ouvre ou ferme les pages
Démo, Contact et Contribution. Choisissez d'abord un mot de passe
d'au moins 10 caractères (`MESSAGES_MOTDEPASSE` dans `.env`), puis relancez `docker compose up -d`.

Par défaut, cette page ne s'ouvre que sur l'ordinateur où tourne le site. Pour y accéder depuis un autre appareil de votre
réseau, mettez `MESSAGES_ADRESSE=0.0.0.0`. Depuis Internet, passez toujours par un proxy en HTTPS : sinon, le mot de passe
circule en clair.

En ligne de commande :

```sh
docker compose exec contact python3 /app/contact/messages.py lire
docker compose exec contact python3 /app/contact/messages.py effacer NUMÉRO
```

Pour les recevoir par e-mail, remplissez `DESTINATAIRE` et les réglages `SMTP_…` dans `.env`. Le message n'est alors plus
gardé sur le serveur, sauf si la messagerie le refuse. Ils sont effacés du serveur après `CONTACT_JOURS` jours (180) ;
**dans votre messagerie, c'est à vous de les effacer dans ce délai**, car la politique de confidentialité l'annonce.

## Ce que fait la copie

- Elle vérifie GitHub toutes les 15 minutes : fichiers, historique, code source en zip, notes de
  version, dernières modifications et image ISO.
- L'image ISO est contrôlée avec son empreinte SHA-256 avant d'être proposée. Seule la dernière est gardée.
- Les visiteurs téléchargent toujours l'image depuis ce serveur, jamais depuis GitHub : comptez environ 780 Mo de trafic
  par téléchargement.
- Si GitHub ne répond plus, la dernière copie reste en ligne.
- Les adresses e-mail de l'historique ne sont pas affichées.

## La page Démo

Chaque visiteur reçoit sa propre TV : le vrai programme de Chablais TV OS Light, dans la dernière version publiée, lancé
dans le conteneur `tv`. Quand toutes les places sont prises, les suivants attendent dans une file. À la fin de l'essai,
ou dès que la page est fermée, le programme est arrêté et sa mémoire effacée.

- Une TV ne peut joindre qu'Internet, par le conteneur `sortie`, jamais le réseau du serveur ni les messages. Mises à jour, installation, réseau et envoi de
  fichiers sont bloqués.
- Les vidéos YouTube vont directement de YouTube au visiteur, dans son lecteur officiel. La recherche passe par le serveur :
  YouTube peut la refuser à certains serveurs.
- Pour un site sans démo : `docker compose up -d web copie`.

## Vie privée

Pas de statistiques, et les adresses IP des visiteurs ne sont pas enregistrées. Un cookie retient la place pendant un
essai de la TV ; la TV charge alors des images et des sons chez YouTube, les radios, etc. Attention : un proxy ou un service comme Cloudflare placé devant le site peut, lui, les enregistrer. La
politique de confidentialité (`site/confidentialite/`) et la phrase `prive` (`site/textes/`) parlent de Cloudflare : corrigez-les
si vous utilisez un autre service, ou aucun.

## Modifier

- Textes : `site/textes/<langue>.json`, guide : `site/guide/<langue>.md`
- Pages : `site/pages/`, cadre commun : `site/base.html`, style : `site/static/site.css` puis `site/styles/normal.css`
- Images et vidéo : `site/static/`. Une copie de 800 pixels de large nommée `<nom>-800.webp` est donnée aux téléphones

Relancez ensuite `docker compose up -d --build`.

Licence [GPL-3.0](LICENSE). Les marques et logos visibles sur les captures appartiennent à leurs propriétaires.

## Traduire les notes d'une version

Les notes viennent de GitHub, en français. Pour les autres langues, ajoutez un fichier par langue dans `site/notes/`,
par exemple `1.1.0.de.md`, puis relancez `docker compose up -d --build`. Sans ce fichier, la page montre le texte français
et le signale. Les titres de l'activité se traduisent dans `site/notes/activite.json`.

Pour illustrer une version : `site/static/img/version-<numéro>.webp`, de 2000 × 900 pixels, par exemple `version-1.1.0.webp`. Sans image, la version s'affiche normalement.

Pour mettre la photo de votre ordinateur sur l'accueil : `site/static/img/photo-imac.webp`.
