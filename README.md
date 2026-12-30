# Orphée

Outils pour l'**Orphée**, un réveil pour enfant à écran e-ink basé sur un ESP32 (relié au PC par un pont USB-série CP210x).

Le dépôt contient deux choses :

- **`firmware/`** : une nouvelle application MicroPython pour le réveil ;
- **`main.py`** : le programmateur Windows (Tkinter) qui remet en place le firmware d'origine.

## Ce qu'affiche le réveil

L'écran est pensé pour un enfant de 5 ans, sans chiffres :

- une horloge ronde sur 24 h avec une seule aiguille (midi en haut, minuit en bas) ;
- la nuit en noir, le jour en blanc, et des zones grises avant le coucher et avant le réveil ;
- un ourson dont l'humeur suit la journée, et qui dort dans son lit la nuit ;
- les pictos de la routine du matin et du soir ;
- un conseil météo : parapluie, bonnet ou lunettes de soleil ;
- un chapeau de fête les jours d'anniversaire ;
- une veilleuse de couleur différente selon le moment.

![Aperçu des écrans](firmware/apercu_ecrans.png)

## Installer le nouveau firmware

Le réveil doit déjà tourner avec son firmware d'origine (MicroPython 1.19.1).

1. Brancher le réveil en USB et repérer son port série (`COM4` dans l'exemple).
2. Installer `pyserial` :

   ```powershell
   pip install pyserial
   ```

3. Copier l'application et redémarrer le réveil :

   ```powershell
   python firmware\deploy.py COM4
   ```

Pour revenir à l'application d'origine, supprimer `boot.py` et `orphee.py` du réveil.

## Réglages

- **Première configuration :** sans Wi-Fi enregistré, le réveil crée le réseau `Orphee-XXXX` (mot de passe `orphee123`). La page de réglage est à l'adresse http://192.168.4.1.
- **Ensuite :** une fois connecté au Wi-Fi de la maison, la page est à http://orphee.local ou à l'adresse IP affichée sur l'écran pendant la première minute après le branchement.

On y règle le prénom, les anniversaires, les horaires (semaine, week-end, sieste), la durée des zones grises, les routines, la veilleuse, le Wi-Fi et la ville (qui sert à la météo et au fuseau horaire).

**Éteindre :** l'écran e-ink garde sa dernière image quand on coupe le courant. Avant de débrancher, appuyer sur « Éteindre » en bas de la page de réglage, attendre que l'écran soit tout blanc, puis débrancher. Le réveil redémarre au rebranchement.

Les seuils des conseils météo (20 °C et 28 °C) sont dans `firmware/weather.py`. La météo et la recherche de ville utilisent [Open-Meteo](https://open-meteo.com/).

## Programmateur du firmware d'origine

`main.py` efface la mémoire du réveil puis y écrit `ress/firmware-prod.bin`.

**Attention :** ce dépôt ne contient pas les fichiers binaires (`firmware-prod.bin`, pilote CP210x, installeur Python). Le programmateur ne fonctionne donc pas à partir d'un simple clone.

Ces fichiers se trouvent dans `Orphee_programmateur.zip`, joint à la release [Programmateur d'origine](https://github.com/peterwolf71/orphee/releases/tag/programmateur-origine). Télécharger l'archive, puis copier son dossier `ress/` à la racine du dépôt, en conservant les fichiers déjà présents.

Source initiale : le [dossier Google Drive du développeur du programmateur](https://drive.google.com/drive/folders/1M-ijn13JYfuVbNxrSFp9TQY5qRpGZrRw), qui contient aussi un `Orphee_programmateur.zip` (mars 2024).

`esptool.py` est une copie d'[esptool](https://github.com/espressif/esptool), sous licence GPL v2 ou ultérieure.

## Contact

contact@mon-orphee.fr
