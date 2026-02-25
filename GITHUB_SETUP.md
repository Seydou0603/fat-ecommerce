# Mettre le projet sur GitHub

Exécutez ces commandes **dans PowerShell ou CMD**, en étant dans le dossier du projet (ex: `cd "C:\Users\Seydou Diabaté\OneDrive\Bureau\FAT"`).

## 1. (Si besoin) Réinitialiser Git

Si un premier `git init` a échoué et qu’il reste un dossier `.git` incomplet :

```powershell
Remove-Item -Recurse -Force .git -ErrorAction SilentlyContinue
```

Puis :

```powershell
git init
```

## 2. Premier commit

```powershell
git add .
git status
git commit -m "Initial commit - Projet FAT e-commerce Django"
```

## 3. Créer le dépôt sur GitHub

1. Allez sur [github.com](https://github.com) → **New repository**.
2. Nom du dépôt : par ex. `FAT` ou `fat-ecommerce`.
3. Ne cochez **pas** « Add a README » (le projet en a déjà un).
4. Créez le dépôt.

## 4. Branche principale et premier push

Remplacez `VOTRE_UTILISATEUR` et `FAT` par votre nom d’utilisateur GitHub et le nom du dépôt.

```powershell
git branch -M main
git remote add origin https://github.com/VOTRE_UTILISATEUR/FAT.git
git push -u origin main
```

Si GitHub vous demande de vous connecter, utilisez un **Personal Access Token** (Settings → Developer settings → Personal access tokens) comme mot de passe.

---

**Exemple** si votre compte GitHub est `sey dou` et le dépôt `FAT` :

```powershell
git remote add origin https://github.com/sey dou/FAT.git
git push -u origin main
```

(En pratique, le nom d’utilisateur GitHub ne contient pas d’espace ; utilisez le vrai identifiant.)
