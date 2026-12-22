# Lancé à chaque démarrage. Le firmware Orphée d'origine contient un main.py
# figé qui passerait avant un main.py copié ici : on démarre donc l'appli
# depuis boot.py. Après un redémarrage logiciel (Ctrl-D, mpremote), l'appli
# n'est pas lancée pour laisser la console libre.
import machine

if machine.reset_cause() != machine.SOFT_RESET:
    import time
    time.sleep(2)  # fenêtre pour un Ctrl-C
    import orphee
