# Rapport de projet : Jeu Awale (P7)

## Résumé
Ce projet consiste à développer une version numérique du jeu traditionnel africain Awalé en Python avec une interface graphique Tkinter. L’application propose plusieurs modes de jeu (deux joueurs, contre machine, entraînement), un suivi des scores, des animations de distribution des graines, un système de niveaux et un enregistrement de la progression.

## Objectifs du projet
- Implémenter fidèlement les règles de l’Awalé (distribution, captures, fin de partie).
- Fournir une interface graphique claire et réactive.
- Proposer un mode contre machine et un mode entraînement avec astuces.
- Enregistrer la progression et les préférences (thème, mode).

## Fonctionnalités principales
- Plateau interactif avec animation de semis.
- Affichage en temps réel des scores, du tour et du timer.
- Modes de jeu :
  - Deux joueurs
  - Contre machine
  - Entraînement (coach/astuces)
- Système de niveaux, progression et déblocage.
- Personnalisation de thèmes (palette).
- Journal des événements (historique des coups).

## Architecture et modules
L’application est organisée en modules dédiés :
- `awale/app.py` : composition de l’interface et logique de jeu principale.
- `awale/rules.py` : règles, validation des coups, captures, fin de partie.
- `awale/state.py` : état de la partie (scores, graines, joueur courant).
- `awale/ai.py` : décisions du robot.
- `awale/levels.py` : gestion des niveaux et difficultés.
- `awale/components.py` : composants UI (plateau, panneaux, barre de statut).
- `awale/storage.py` : persistance dans `awale_progress.db`.

## Règles de l’Awalé (rappel)
Le joueur choisit un trou de son camp et distribue les graines dans le sens antihoraire. Une capture se produit lorsque la dernière graine tombe dans un trou adverse contenant 2 ou 3 graines (après dépôt). Les captures peuvent se chaîner en remontant tant que la condition est respectée.

## Astuces de lancement
### Lancer en mode graphique
Depuis la racine du projet :
```powershell
python -m awale
```

Ou bien :
```powershell
python AwalePython.py
```

Ou encore :
```powershell
python cli.py
```

### Activer l’environnement virtuel (si nécessaire)
```powershell
.\.venv\Scripts\Activate.ps1
```

### Dépendance optionnelle pour les images
L’image des graines (`graine.png`) utilise Pillow si disponible :
```powershell
python -m pip install pillow
```
Sans Pillow, l’application fonctionne, mais l’icône de graine peut être absente.

### Lancement rapide depuis Windows
Astuce : tu peux créer un raccourci vers `pythonw.exe` en passant `-m awale` comme argument pour lancer sans console.

## Utilisation rapide
1. Ouvrir l’application et choisir un mode (deux joueurs / contre machine / entraînement).
2. Cliquer sur **Commencer**.
3. Jouer en cliquant sur un trou de son camp.
4. Utiliser le bouton d’astuce en mode entraînement.

## Persistance et données
La progression est stockée dans `awale_progress.db` à la racine du projet.  
Cette base conserve le niveau débloqué, le mode et le thème sélectionné.

## Tests et validation
Des tests manuels ont été effectués :
- Validation de la distribution et des captures.
- Détection de fin de partie.
- Comportement du mode contre machine.
- Stabilité de l’interface sur différentes tailles d’écran.

## Limites connues et améliorations possibles
- Intelligence artificielle perfectible (stratégies plus avancées).
- Ajout d’un mode réseau ou d’un mode tournoi.
- Export/import de la progression.
- Statistiques de parties et relecture des coups.

## Conclusion
Le projet Awalé atteint ses objectifs : une version graphique, jouable et complète des règles, avec modes variés et progression. La structure modulaire facilite les évolutions futures.
