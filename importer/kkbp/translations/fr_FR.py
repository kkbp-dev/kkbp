"""French. English string -> translation; see the package's docstring for what belongs here.

Every entry is unreviewed: none has been checked by a native speaker yet (issue #2).
"""

TRANSLATIONS = {
    # The panel
    "Import Options": "Options d'import",
    "Pillow is required. Install it with the buttons below.": "Pillow est requis. Installez-le depuis le panneau KKBP.",
    "Import Export Bundle": "Importer un paquet d'export",
    "No Step or Hook declares an option yet.": "Aucune étape ni aucun hook ne déclare encore d'option.",
    "No hook scripts loaded": "Aucun script de hook chargé",
    "no Hooks": "aucun hook",
    "not loaded": "non chargé",
    "Blender's glTF importer isn't available. Enable the \"glTF 2.0 format\" add-on in Preferences.":
        "L'importeur glTF de Blender n'est pas disponible. Activez l'add-on « glTF 2.0 format » dans les Préférences.",

    # Preferences
    "Run this Hook after each import": "Exécuter ce hook après chaque import",
    "Override linked Characters": "Surcharger les personnages liés",
    "When a Character's Collection is linked into a file, by dropping its asset or with File > Link, make it a library override that can be edited, as Library Override > Make > Selected & Content does":
        "Quand la collection d'un personnage est liée dans un fichier, en déposant son asset ou avec Fichier > Lier, elle devient une surcharge de bibliothèque modifiable, comme le fait Library Override > Make > Selected & Content",
    "Hooks folder": "Dossier des hooks",
    "Every .py file in this folder is loaded as a Hook script. There is no default folder":
        "Chaque fichier .py de ce dossier est chargé comme script de hook. Il n'y a pas de dossier par défaut",
    "User Hooks run after the built-in Hooks, in this order:":
        "Les hooks utilisateur s'exécutent après les hooks intégrés, dans cet ordre :",
    "Import Option defaults": "Valeurs par défaut des options d'import",
    "Import Option defaults: the built-in ones": "Valeurs par défaut des options d'import : celles intégrées",
    "Move Hook": "Déplacer le hook",
    "Move the selected Hook up or down the running order":
        "Déplace le hook sélectionné vers le haut ou le bas dans l'ordre d'exécution",
    "Forget Hook": "Retirer le hook de la liste",
    "Remove the selected Hook from the list. It comes back, at the end, if it is loaded again":
        "Retire le hook sélectionné de la liste. S'il est chargé à nouveau, il revient à la fin",
    "Use the built-in defaults": "Utiliser les valeurs intégrées",
    "Forget the saved Import Option defaults": "Oublie les valeurs par défaut enregistrées des options d'import",

    # Importing
    "Import manifest.json": "Importer manifest.json",
    "Import a Character from an Export Bundle: choose its manifest.json, or open its folder and import with no file chosen":
        "Importe un personnage depuis un paquet d'export : choisissez son manifest.json, ou ouvrez son dossier et importez sans choisir de fichier",
    "Download Pillow": "Installer Pillow",
    "Download Pillow {version} from PyPI with Blender's pip and install it into KKBP":
        "Télécharge Pillow {version} depuis PyPI avec le pip de Blender et l'installe dans KKBP",
    "Online access is turned off in Blender's Preferences. Download Pillow anyway?":
        "L'accès en ligne est désactivé dans les Préférences de Blender. Télécharger Pillow quand même ?",
    "Install Pillow from local file": "Installer Pillow depuis un fichier",
    "Install a Pillow wheel (.whl) you downloaded yourself, for this Blender's Python and platform":
        "Installe un wheel Pillow (.whl) que vous avez téléchargé vous-même, pour le Python et la plateforme de ce Blender",
    "Reload Hooks": "Recharger les hooks",
    "Load the scripts in the hooks folder again": "Charge à nouveau les scripts du dossier des hooks",
    "Open KKBP Log": "Ouvrir le journal KKBP",
    "Open the last import's log (kkbp_cache/log/log.txt in the Export Bundle) in your text editor":
        "Ouvre le journal du dernier import (kkbp_cache/log/log.txt dans le paquet d'export) dans votre éditeur de texte",
    "Save as Defaults": "Enregistrer comme valeurs par défaut",
    "Use this scene's Import Options as the defaults for new scenes and scripted imports":
        "Utilise les options d'import de cette scène comme valeurs par défaut pour les nouvelles scènes et les imports par script",

    # Import Options
    "Delete default scene": "Supprimer la scène par défaut",
    "Deletes the cube, camera and light of Blender's startup file, if the file holds nothing else but imported Characters":
        "Supprime le cube, la caméra et la lumière du fichier de démarrage de Blender, si le fichier ne contient rien d'autre que des personnages importés",
    "Which shaders the Character's materials use": "Les shaders utilisés par les matériaux du personnage",
    "Keeps the Eevee shaders": "Conserve les shaders Eevee",
    "Uses a modified shader setup for Eevee": "Utilise une configuration de shaders modifiée pour Eevee",
    "Cycles (toon)": "Cycles (toon)",
    "Toon shaders for Cycles": "Shaders toon pour Cycles",
    "Cycles (classic)": "Cycles (classique)",
    "The classic shaders for Cycles": "Les shaders classiques pour Cycles",
    "A very simple material setup": "Une configuration de matériau très simple",
    "Separate clothing": "Séparer les vêtements",
    "Each piece of clothing is its own object, named by its material":
        "Chaque vêtement est un objet à part, nommé d'après son matériau",
    "Use outlines": "Utiliser les contours",
    "Gives the body, hair and clothes an outline material for each of their materials":
        "Donne au corps, aux cheveux et aux vêtements un matériau de contour pour chacun de leurs matériaux",
    "Face cards": "Cartes de visage",
    "Adds 2D eye and mouth cards in front of the face, with the Character's eye textures. Their Collection starts hidden":
        "Ajoute des cartes 2D d'yeux et de bouche devant le visage, avec les textures d'yeux du personnage. Leur collection est masquée au départ",
    "SFW mode": "Mode SFW",
    "Attempts to cover up some NSFW things": "Tente de masquer certains éléments NSFW",
    "Import for": "Importer pour",
    "Blender (Rigify)": "Blender (Rigify)",
    "What the Character is for: animating in Blender, or another program":
        "À quoi sert le personnage : animer dans Blender, ou un autre programme",
    "A Rigify control rig, for animating in Blender": "Un rig de contrôle Rigify, pour animer dans Blender",
    "FBX export": "Export FBX",
    "FBX options": "Options FBX",
    "The game's skeleton, named and simplified for another program, with an atlas and an FBX exporter on its Collection":
        "Le squelette du jeu, renommé et simplifié pour un autre programme, avec un atlas et un exportateur FBX sur sa collection",
    "Blender (FK armature)": "Blender (armature FK)",
    "The game's skeleton as a plain armature": "Le squelette du jeu en armature simple",
    "Low poly clothes and hair": "Vêtements et cheveux low poly",
    "Sun": "Soleil",
    "Gives the character a sun lamp of its own, which lights only this character": "Donne au personnage sa propre lampe soleil, qui n'éclaire que ce personnage",
    "Adds a copy of each Outfit's clothes and hair with fewer faces and no outline, in a hidden Collection beside the Outfit's, for smoother playback":
        "Ajoute une copie des vêtements et des cheveux de chaque tenue avec moins de faces et sans contour, dans une collection masquée à côté de celle de la tenue, pour une lecture plus fluide",
    "No low poly copies": "Pas de copies low poly",
    "Light (50%)": "Léger (50 %)",
    "Medium (25%)": "Moyen (25 %)",
    "Strong (10%)": "Fort (10 %)",
    "The copies keep half of the faces": "Les copies gardent la moitié des faces",
    "The copies keep a quarter of the faces": "Les copies gardent un quart des faces",
    "The copies keep a tenth of the faces": "Les copies gardent un dixième des faces",
    "Separate eyes": "Séparer les yeux",
    "Moves the eyes and eyebrows out of Body into their own objects, with their shape keys following Body's, so they can show through the hair with the compositor":
        "Déplace les yeux et les sourcils hors de Body vers leurs propres objets, leurs clés de forme suivant celles de Body, pour qu'ils puissent apparaître à travers les cheveux avec le compositeur",

    # The built-in Hooks' names, as the panel lists them
    "Outlines": "Contours",
    "Low poly": "Low poly",
    "Separate Eyes": "Séparer les yeux",
    "Separate Clothing": "Séparer les vêtements",
    "Convert shaders": "Convertir les shaders",

    # Tools
    "Merge Weights": "Fusionner les poids",
    "Gives the selected bones' weights to their parents and deletes the bones":
        "Donne les poids des os sélectionnés à leurs parents et supprime ces os",
    "Export Prep": "Préparer l'export",
    "Readies a Character imported with the FK armature for another program, in place: bone names, a simpler skeleton, an atlas, and an FBX exporter on its Collection":
        "Prépare sur place un personnage importé avec l'armature FK pour un autre programme : noms des os, un squelette plus simple, un atlas et un exportateur FBX sur sa collection",
    "Names and arranges the bones for this program": "Nomme et organise les os pour ce programme",
    "Make Atlas": "Créer l'atlas",
    "Save FBX file": "Enregistrer le fichier FBX",
    "Saves the Character's FBX with the exporters on its Collection (Export All), then opens the folder it is saved in":
        "Enregistre le FBX du personnage avec les exportateurs de sa collection (Tout exporter), puis ouvre le dossier où il est enregistré",
    "Makes an Export-ready Character's materials for export: atlases, or a plain material each. The KK shaders are then gone, so colours can no longer be changed with Edit Material":
        "Prépare les matériaux d'un personnage prêt à exporter : des atlas, ou un matériau simple chacun. Les shaders KK disparaissent alors : les couleurs ne peuvent plus être changées avec Modifier le matériau",
    "Atlas": "Atlas",
    "Largest atlas": "Atlas le plus grand",
    "An object whose atlas would be wider than this gets several atlases. Nothing is scaled down":
        "Un objet dont l'atlas serait plus large que cela reçoit plusieurs atlas. Rien n'est réduit",
    "Koikatsu": "Koikatsu",
    "No change": "Aucun changement",
    "Very simple": "Très simple",
    "Merges the deform details, the face and the tongue into their parents":
        "Fusionne les détails de déformation, le visage et la langue avec leurs parents",
    "Merges the helper bones only": "Fusionne uniquement les os auxiliaires",
    "Keeps every bone": "Conserve tous les os",
    "One atlas each for the light, dark and normal textures":
        "Un atlas pour chacune des textures claire, sombre et de normales",
    "Atlas without the eyes": "Atlas sans les yeux",
    "As Atlas, with the eyes keeping their own textures": "Comme Atlas, mais les yeux gardent leurs propres textures",
    "Atlas of every texture": "Atlas de toutes les textures",
    "As Atlas, with the detail, alpha and colour masks too":
        "Comme Atlas, avec aussi les masques de détail, d'alpha et de couleur",
    "No atlas": "Pas d'atlas",
    "Each material gets a plain material with its own light and normal textures. Make Atlas can still make an atlas later":
        "Chaque matériau reçoit un matériau simple avec ses propres textures claires et normales. Créer l'atlas peut encore en créer un plus tard",
    "Later": "Plus tard",
    "Keeps the KK shaders, so colours can still be changed; Make Atlas in the Tools panel makes the materials for export":
        "Garde les shaders KK, pour pouvoir encore changer les couleurs ; Créer l'atlas, dans le panneau Outils, prépare les matériaux pour l'export",
    "Body mask": "Masque du corps",
    "Shown outfit": "Tenue affichée",
    "The body atlas hides the skin under the shown outfit's clothes":
        "L'atlas du corps cache la peau sous les vêtements de la tenue affichée",
    "The body atlas shows the skin everywhere": "L'atlas du corps montre la peau partout",
    "Every outfit": "Chaque tenue",
    "As Shown outfit, and a body atlas for each outfit is saved as a picture beside the FBX, to swap in":
        "Comme Tenue affichée, et un atlas du corps pour chaque tenue est enregistré en image à côté du FBX, à échanger",
    "Run Hook": "Exécuter un hook",
    "Runs a Hook, such as Rigify, on a Character imported without it":
        "Exécute un hook, comme Rigify, sur un personnage importé sans lui",
    "Built in": "Intégré",
    "Bulk Import": "Import par lot",
    "Imports every Export Bundle in a folder, each in its own Blender in the background, and saves a .blend beside each bundle folder":
        "Importe tous les paquets d'export d'un dossier, chacun dans son propre Blender en arrière-plan, et enregistre un .blend à côté de chaque dossier de paquet",
    "Puts a Koikatsu .fbx animation on the Character's Rigify rig as a new action":
        "Applique une animation .fbx de Koikatsu au rig Rigify du personnage comme nouvelle action",
    "Lengthen arms": "Allonger les bras",
    "Makes the arms 5% longer, which looks closer to the game in some poses":
        "Allonge les bras de 5 %, ce qui se rapproche du jeu dans certaines poses",
    "Snap IKs": "Aligner les IK",
    "Snaps the rig's IK controls to their FK pose and switches the limbs to IK":
        "Aligne les contrôles IK du rig sur leur pose FK et bascule les membres en IK",

    # Edit Material
    "Saturate": "Saturer",
    "What Edit Material does with the colours: Shown colours for a material that follows the game's shaders, Saturate for one from a modded shader":
        "Ce que Modifier le matériau fait des couleurs : Couleurs affichées pour un matériau qui suit les shaders du jeu, Saturer pour un matériau d'un shader moddé",
    "Shown colours": "Couleurs affichées",
    "Each colour is the colour as it shows, so the eyedropper can pick it":
        "Chaque couleur est la couleur telle qu'elle s'affiche, pour que la pipette puisse la prélever",
    "Each colour is the game's own value, which shows graded and stronger":
        "Chaque couleur est la valeur propre du jeu, qui s'affiche étalonnée et plus intense",
    "Don't saturate": "Ne pas saturer",
    "Edit Material": "Modifier le matériau",
    "Swaps the active material for an editable one that rebuilds the game's colouring, so its colours can be changed and saved":
        "Remplace le matériau actif par un matériau modifiable qui reconstruit la colorisation du jeu, afin de pouvoir changer et enregistrer ses couleurs",
    "Cancel": "Annuler",
    "Puts the original material back and drops the changes":
        "Remet le matériau d'origine et abandonne les modifications",
    "Starts the edit again from the Export Bundle": "Recommence la modification à partir du paquet d'export",
    "Bakes the edited colours into the original material's light and dark textures":
        "Bake les couleurs modifiées dans les textures claire et sombre du matériau d'origine",
    "Link Hair": "Lier les cheveux",
    "Puts every hair material into edit with the active hair material's settings":
        "Met tous les matériaux de cheveux en modification avec les réglages du matériau de cheveux actif",
    # The Face panel (the Rigify Hook's face rig)
    "Face Preset": "Préréglage du visage",
    "Poses the face as this emotion. Shift-click adds it on top of the face as it is": "Donne au visage cette émotion. Maj+clic l'ajoute au visage tel qu'il est",
    "Add": "Ajouter",
    "Adds the preset on top of the face as it is": "Ajoute le préréglage au visage tel qu'il est",
    "Reset Face": "Réinitialiser le visage",
    "Puts every face control back and every face slider to 0": "Remet tous les contrôles du visage en place et tous ses curseurs à 0",
    "Key Face": "Insérer une clé du visage",
    "Keys every face control and face slider at the current frame": "Insère une clé pour tous les contrôles et curseurs du visage à l'image actuelle",
    "Emotions": "Émotions",
    "Eyes": "Yeux",
    "More Expressions": "Autres expressions",
    "Strength": "Intensité",
    "Shift-click adds on top": "Maj+clic ajoute par-dessus",
    "Target follows head": "La cible suit la tête",
    "Lids follow gaze": "Les paupières suivent le regard",
    "Iris size": "Taille de l'iris",
    "Neutral": "Neutre",
    "Happy": "Joyeux",
    "Laugh": "Rire",
    "Gentle smile": "Doux sourire",
    "Sad": "Triste",
    "Crying": "En pleurs",
    "Angry": "En colère",
    "Surprised": "Surpris",
    "Embarrassed": "Gêné",
    "Smug": "Suffisant",
    "Sleepy": "Endormi",
    "Pained": "Peiné",
    "Brows": "Sourcils",
    "Mouth": "Bouche",
    "Tears": "Larmes",
}

# In the "KKBP" translation context, where Blender's own word means something else.
IN_CONTEXT = {
    "Face": "Visage",
    "Hooks": "Hooks",
    "Hook": "Hook",
}
