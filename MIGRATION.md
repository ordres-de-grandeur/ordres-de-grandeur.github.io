# Migration Hostinger -> GitHub Pages

Situation au 3 décembre 2026 :
- domaine `ordres-de-grandeur.com` enregistré chez Namebay (via Hostinger), expiration le 20/03/2027
- DNS gérés par Hostinger (`ns1/ns2.dns-parking.com`)
- site actuel : Hostinger Website Builder
- e-mails : des enregistrements MX pointent vers Hostinger (`mx1/mx2.hostinger.com`)

> Note : `ordres-de-grandeur` est un compte utilisateur GitHub (créé le 03/12/2026), pas une organisation.
> Pour Baptiste et Arthur : dépôt -> Settings -> Collaborators.

## 1. Créer l'organisation et le dépôt (sur github.com)

1. github.com -> **+** -> **New organization** -> plan Free -> nom `ordres-de-grandeur`
   (si le nom est pris, choisir une variante ; adapter les noms ci-dessous).
2. Inviter Baptiste et Arthur si besoin (People -> Invite member).
3. Dans l'organisation : **New repository** -> nom **`ordres-de-grandeur.github.io`**, public, sans README.

## 2. Envoyer le site

Dans un terminal :

```bash
cd ~/Documents/ODG/ordres-de-grandeur
git config user.name "Niels Dutrievoz"
git config user.email "<ton e-mail GitHub ou l'adresse noreply>"
git commit -m "Site Ordres de grandeur (migration depuis Hostinger)"
git remote add origin https://github.com/ordres-de-grandeur/ordres-de-grandeur.github.io.git
git push -u origin main
```

Au `git push`, GitHub demande une authentification : utiliser un *personal access token*
(Settings -> Developer settings -> Personal access tokens) comme mot de passe, ou installer GitHub Desktop.

## 3. Activer GitHub Pages et vérifier

1. Dépôt -> **Settings -> Pages** -> Source : *Deploy from a branch* -> `main` / `/ (root)` -> Save.
2. Après 1-2 minutes, le site est en ligne sur https://ordres-de-grandeur.github.io/ : tout vérifier.

## 4. Vérifier le domaine (protection contre le détournement)

Organisation -> **Settings -> Pages -> Add a domain** -> `ordres-de-grandeur.com`.
GitHub donne un enregistrement TXT (`_github-pages-challenge-ordres-de-grandeur`) à ajouter
dans les DNS Hostinger, puis cliquer sur **Verify**.

## 5. Basculer les DNS (panneau Hostinger -> Domaines -> DNS / Nameservers)

Supprimer les enregistrements A, AAAA et CNAME `www` actuels du site, puis ajouter :

| Type  | Nom | Valeur |
|-------|-----|--------|
| A     | @   | 185.199.108.153 |
| A     | @   | 185.199.109.153 |
| A     | @   | 185.199.110.153 |
| A     | @   | 185.199.111.153 |
| AAAA  | @   | 2606:50c0:8000::153 |
| AAAA  | @   | 2606:50c0:8001::153 |
| AAAA  | @   | 2606:50c0:8002::153 |
| AAAA  | @   | 2606:50c0:8003::153 |
| CNAME | www | ordres-de-grandeur.github.io |

**Ne pas toucher** aux enregistrements MX et TXT (SPF) si vous utilisez une adresse e-mail en
`@ordres-de-grandeur.com`. Attention : Hostinger peut refuser de modifier ces enregistrements tant que
le domaine est rattaché au Website Builder ; dans ce cas, d'abord détacher le domaine du site dans hPanel.

## 6. Brancher le domaine sur le dépôt

Dépôt -> **Settings -> Pages -> Custom domain** -> `ordres-de-grandeur.com` -> Save
(GitHub ajoute un fichier `CNAME` au dépôt). Quand la vérification DNS est verte,
cocher **Enforce HTTPS** (le certificat peut prendre jusqu'à 24 h).

## 7. Quitter Hostinger

- Résilier l'abonnement **Website Builder / hébergement** seulement une fois le nouveau site en ligne.
- **Garder le domaine** : il doit être renouvelé avant le 20/03/2027 (chez Hostinger, ou en le transférant
  plus tard vers un autre registrar).
- Si une boîte mail en `@ordres-de-grandeur.com` est hébergée chez Hostinger, la résilier la coupera :
  vérifier avant.
