"""Spanish. English string -> translation; see the package's docstring for what belongs here.

Every entry is unreviewed: none has been checked by a native speaker yet (issue #2).
"""

TRANSLATIONS = {
    # The panel
    "Import Options": "Opciones de importación",
    "Pillow is required. Install it with the buttons below.": "Se necesita Pillow. Instálalo desde el panel de KKBP.",
    "Import Export Bundle": "Importar paquete de exportación",
    "No Step or Hook declares an option yet.": "Ningún paso o hook declara opciones todavía.",
    "No hook scripts loaded": "No hay scripts de hooks cargados",
    "no Hooks": "sin hooks",
    "not loaded": "no cargado",
    "Blender's glTF importer isn't available. Enable the \"glTF 2.0 format\" add-on in Preferences.":
        "El importador glTF de Blender no está disponible. Activa el complemento «glTF 2.0 format» en Preferencias.",

    # Preferences
    "Run this Hook after each import": "Ejecutar este hook después de cada importación",
    "Override linked Characters": "Hacer override de personajes vinculados",
    "When a Character's Collection is linked into a file, by dropping its asset or with File > Link, make it a library override that can be edited, as Library Override > Make > Selected & Content does":
        "Cuando la colección de un personaje se vincula a un archivo, al soltar su asset o con Archivo > Vincular, se convierte en un override de biblioteca editable, como hace Library Override > Make > Selected & Content",
    "Hooks folder": "Carpeta de hooks",
    "Every .py file in this folder is loaded as a Hook script. There is no default folder":
        "Cada archivo .py de esta carpeta se carga como script de hook. No hay carpeta predeterminada",
    "User Hooks run after the built-in Hooks, in this order:":
        "Los hooks de usuario se ejecutan después de los integrados, en este orden:",
    "Import Option defaults": "Valores predeterminados de las opciones de importación",
    "Import Option defaults: the built-in ones":
        "Valores predeterminados de las opciones de importación: los integrados",
    "Move Hook": "Mover hook",
    "Move the selected Hook up or down the running order":
        "Mueve el hook seleccionado hacia arriba o hacia abajo en el orden de ejecución",
    "Forget Hook": "Quitar hook de la lista",
    "Remove the selected Hook from the list. It comes back, at the end, if it is loaded again":
        "Quita el hook seleccionado de la lista. Si se vuelve a cargar, reaparece al final",
    "Use the built-in defaults": "Usar los valores integrados",
    "Forget the saved Import Option defaults":
        "Olvida los valores predeterminados guardados de las opciones de importación",

    # Importing
    "Import manifest.json": "Importar manifest.json",
    "Import a Character from an Export Bundle: choose its manifest.json, or open its folder and import with no file chosen":
        "Importa un personaje desde un paquete de exportación: elige su manifest.json, o abre su carpeta e importa sin elegir ningún archivo",
    "Download Pillow": "Instalar Pillow",
    "Download Pillow {version} from PyPI with Blender's pip and install it into KKBP":
        "Descarga Pillow {version} de PyPI con el pip de Blender y lo instala en KKBP",
    "Online access is turned off in Blender's Preferences. Download Pillow anyway?":
        "El acceso en línea está desactivado en las Preferencias de Blender. ¿Descargar Pillow de todos modos?",
    "Install Pillow from local file": "Instalar Pillow desde archivo",
    "Install a Pillow wheel (.whl) you downloaded yourself, for this Blender's Python and platform":
        "Instala un wheel de Pillow (.whl) que hayas descargado tú, para el Python y la plataforma de este Blender",
    "Reload Hooks": "Recargar hooks",
    "Load the scripts in the hooks folder again": "Vuelve a cargar los scripts de la carpeta de hooks",
    "Open KKBP Log": "Abrir registro de KKBP",
    "Open the last import's log (kkbp_cache/log/log.txt in the Export Bundle) in your text editor":
        "Abre el registro de la última importación (kkbp_cache/log/log.txt en el paquete de exportación) en tu editor de texto",
    "Save as Defaults": "Guardar como predeterminados",
    "Use this scene's Import Options as the defaults for new scenes and scripted imports":
        "Usa las opciones de importación de esta escena como valores predeterminados para escenas nuevas e importaciones por script",

    # Import Options
    "Delete default scene": "Eliminar escena predeterminada",
    "Deletes the cube, camera and light of Blender's startup file, if the file holds nothing else but imported Characters":
        "Elimina el cubo, la cámara y la luz del archivo de inicio de Blender, si el archivo no contiene nada más que personajes importados",
    "Which shaders the Character's materials use": "Qué shaders usan los materiales del personaje",
    "Keeps the Eevee shaders": "Mantiene los shaders de Eevee",
    "Uses a modified shader setup for Eevee": "Usa una configuración de shaders modificada para Eevee",
    "Cycles (toon)": "Cycles (toon)",
    "Toon shaders for Cycles": "Shaders toon para Cycles",
    "Cycles (classic)": "Cycles (clásico)",
    "The classic shaders for Cycles": "Los shaders clásicos para Cycles",
    "A very simple material setup": "Una configuración de material muy simple",
    "Separate clothing": "Separar ropa",
    "Each piece of clothing is its own object, named by its material":
        "Cada prenda es un objeto propio, con el nombre de su material",
    "Use outlines": "Usar contornos",
    "Gives the body, hair and clothes an outline material for each of their materials":
        "Da al cuerpo, al pelo y a la ropa un material de contorno por cada uno de sus materiales",
    "Face cards": "Tarjetas de cara",
    "Adds 2D eye and mouth cards in front of the face, with the Character's eye textures. Their Collection starts hidden":
        "Añade tarjetas 2D de ojos y boca delante de la cara, con las texturas de ojos del personaje. Su colección empieza oculta",
    "SFW mode": "Modo SFW",
    "Attempts to cover up some NSFW things": "Intenta ocultar algunas cosas NSFW",
    "Import for": "Importar para",
    "Blender (Rigify)": "Blender (Rigify)",
    "What the Character is for: animating in Blender, or another program":
        "Para qué es el personaje: animar en Blender u otro programa",
    "A Rigify control rig, for animating in Blender": "Un rig de control Rigify, para animar en Blender",
    "FBX export": "Exportar a FBX",
    "FBX options": "Opciones de FBX",
    "The game's skeleton, named and simplified for another program, with an atlas and an FBX exporter on its Collection":
        "El esqueleto del juego, renombrado y simplificado para otro programa, con un atlas y un exportador FBX en su colección",
    "Blender (FK armature)": "Blender (esqueleto FK)",
    "The game's skeleton as a plain armature": "El esqueleto del juego como un esqueleto simple",
    "Low poly clothes and hair": "Ropa y pelo low poly",
    "Sun": "Sol",
    "Gives the character a sun lamp of its own, which lights only this character": "Da al personaje una lámpara de sol propia, que ilumina solo a este personaje",
    "Adds a copy of each Outfit's clothes and hair with fewer faces and no outline, in a hidden Collection beside the Outfit's, for smoother playback":
        "Añade una copia de la ropa y el pelo de cada atuendo con menos caras y sin contorno, en una colección oculta junto a la del atuendo, para una reproducción más fluida",
    "No low poly copies": "Sin copias low poly",
    "Light (50%)": "Ligero (50 %)",
    "Medium (25%)": "Medio (25 %)",
    "Strong (10%)": "Fuerte (10 %)",
    "The copies keep half of the faces": "Las copias conservan la mitad de las caras",
    "The copies keep a quarter of the faces": "Las copias conservan una cuarta parte de las caras",
    "The copies keep a tenth of the faces": "Las copias conservan una décima parte de las caras",
    "Separate eyes": "Separar ojos",
    "Moves the eyes and eyebrows out of Body into their own objects, with their shape keys following Body's, so they can show through the hair with the compositor":
        "Mueve los ojos y las cejas de Body a objetos propios, con sus formas clave siguiendo las de Body, para que puedan verse a través del pelo con el compositor",

    # The built-in Hooks' names, as the panel lists them
    "Outlines": "Contornos",
    "Low poly": "Low poly",
    "Separate Eyes": "Separar ojos",
    "Separate Clothing": "Separar ropa",
    "Convert shaders": "Convertir shaders",

    # Tools
    "Merge Weights": "Fusionar pesos",
    "Gives the selected bones' weights to their parents and deletes the bones":
        "Da los pesos de los huesos seleccionados a sus padres y elimina esos huesos",
    "Export Prep": "Preparar exportación",
    "Readies a Character imported with the FK armature for another program, in place: bone names, a simpler skeleton, an atlas, and an FBX exporter on its Collection":
        "Prepara en el sitio un personaje importado con el esqueleto FK para otro programa: nombres de huesos, un esqueleto más simple, un atlas y un exportador FBX en su colección",
    "Names and arranges the bones for this program": "Nombra y ordena los huesos para este programa",
    "Make Atlas": "Crear atlas",
    "Save FBX file": "Guardar archivo FBX",
    "Saves the Character's FBX with the exporters on its Collection (Export All), then opens the folder it is saved in":
        "Guarda el FBX del personaje con los exportadores de su colección (Exportar todo) y luego abre la carpeta donde se guarda",
    "Makes an Export-ready Character's materials for export: atlases, or a plain material each. The KK shaders are then gone, so colours can no longer be changed with Edit Material":
        "Prepara los materiales de un personaje listo para exportar: atlas, o un material simple para cada uno. Los shaders de KK desaparecen, así que los colores ya no se pueden cambiar con Editar material",
    "Atlas": "Atlas",
    "Largest atlas": "Atlas más grande",
    "An object whose atlas would be wider than this gets several atlases. Nothing is scaled down":
        "Un objeto cuyo atlas sería más ancho que esto recibe varios atlas. No se reduce nada",
    "Koikatsu": "Koikatsu",
    "No change": "Sin cambios",
    "Very simple": "Muy simple",
    "Merges the deform details, the face and the tongue into their parents":
        "Fusiona los detalles de deformación, la cara y la lengua con sus padres",
    "Merges the helper bones only": "Fusiona solo los huesos auxiliares",
    "Keeps every bone": "Conserva todos los huesos",
    "One atlas each for the light, dark and normal textures":
        "Un atlas para cada una de las texturas clara, oscura y de normales",
    "Atlas without the eyes": "Atlas sin los ojos",
    "As Atlas, with the eyes keeping their own textures": "Como Atlas, pero los ojos conservan sus propias texturas",
    "Atlas of every texture": "Atlas de todas las texturas",
    "As Atlas, with the detail, alpha and colour masks too":
        "Como Atlas, también con las máscaras de detalle, alfa y color",
    "No atlas": "Sin atlas",
    "Each material gets a plain material with its own light and normal textures. Make Atlas can still make an atlas later":
        "Cada material recibe un material simple con sus propias texturas de luz y normales. Crear atlas aún puede crear un atlas más tarde",
    "Later": "Más tarde",
    "Keeps the KK shaders, so colours can still be changed; Make Atlas in the Tools panel makes the materials for export":
        "Conserva los shaders de KK, para poder seguir cambiando colores; Crear atlas, en el panel de herramientas, prepara los materiales para exportar",
    "Body mask": "Máscara del cuerpo",
    "Shown outfit": "Atuendo visible",
    "The body atlas hides the skin under the shown outfit's clothes":
        "El atlas del cuerpo oculta la piel bajo la ropa del atuendo visible",
    "The body atlas shows the skin everywhere": "El atlas del cuerpo muestra la piel en todas partes",
    "Every outfit": "Todos los atuendos",
    "As Shown outfit, and a body atlas for each outfit is saved as a picture beside the FBX, to swap in":
        "Como Atuendo visible, y se guarda junto al FBX una imagen del atlas del cuerpo para cada atuendo, para cambiarla",
    "Run Hook": "Ejecutar hook",
    "Runs a Hook, such as Rigify, on a Character imported without it":
        "Ejecuta un hook, como Rigify, en un personaje importado sin él",
    "Built in": "Integrado",
    "Bulk Import": "Importación por lotes",
    "Imports every Export Bundle in a folder, each in its own Blender in the background, and saves a .blend beside each bundle folder":
        "Importa todos los paquetes de exportación de una carpeta, cada uno en su propio Blender en segundo plano, y guarda un .blend junto a la carpeta de cada paquete",
    "Puts a Koikatsu .fbx animation on the Character's Rigify rig as a new action":
        "Pone una animación .fbx de Koikatsu en el rig Rigify del personaje como una acción nueva",
    "Lengthen arms": "Alargar brazos",
    "Makes the arms 5% longer, which looks closer to the game in some poses":
        "Hace los brazos un 5% más largos, lo que se parece más al juego en algunas poses",
    "Snap IKs": "Ajustar IK",
    "Snaps the rig's IK controls to their FK pose and switches the limbs to IK":
        "Ajusta los controles IK del rig a su pose FK y cambia las extremidades a IK",

    # Edit Material
    "Saturate": "Saturar",
    "What Edit Material does with the colours: Shown colours for a material that follows the game's shaders, Saturate for one from a modded shader":
        "Qué hace Editar material con los colores: Colores mostrados para un material que sigue los shaders del juego, Saturar para uno de un shader modificado",
    "Shown colours": "Colores mostrados",
    "Each colour is the colour as it shows, so the eyedropper can pick it":
        "Cada color es el color tal como se ve, para que el cuentagotas pueda tomarlo",
    "Each colour is the game's own value, which shows graded and stronger":
        "Cada color es el valor propio del juego, que se ve corregido y más intenso",
    "Don't saturate": "No saturar",
    "Edit Material": "Editar material",
    "Swaps the active material for an editable one that rebuilds the game's colouring, so its colours can be changed and saved":
        "Cambia el material activo por uno editable que reconstruye el coloreado del juego, para poder cambiar y guardar sus colores",
    "Cancel": "Cancelar",
    "Puts the original material back and drops the changes":
        "Vuelve a poner el material original y descarta los cambios",
    "Starts the edit again from the Export Bundle": "Empieza la edición de nuevo desde el paquete de exportación",
    "Bakes the edited colours into the original material's light and dark textures":
        "Hornea los colores editados en las texturas clara y oscura del material original",
    "Link Hair": "Vincular pelo",
    "Puts every hair material into edit with the active hair material's settings":
        "Pone todos los materiales de pelo en edición con los ajustes del material de pelo activo",
    # The Face panel (the Rigify Hook's face rig)
    "Face Preset": "Preset facial",
    "Poses the face as this emotion. Shift-click adds it on top of the face as it is": "Pone la cara con esta emoción. Mayús+clic la añade sobre la cara actual",
    "Add": "Añadir",
    "Adds the preset on top of the face as it is": "Añade el preset sobre la cara actual",
    "Reset Face": "Restablecer cara",
    "Puts every face control back and every face slider to 0": "Devuelve todos los controles de la cara a su sitio y todos los deslizadores a 0",
    "Key Face": "Insertar clave de cara",
    "Keys every face control and face slider at the current frame": "Inserta claves de todos los controles y deslizadores de la cara en el fotograma actual",
    "Emotions": "Emociones",
    "Eyes": "Ojos",
    "More Expressions": "Más expresiones",
    "Strength": "Intensidad",
    "Shift-click adds on top": "Mayús+clic añade encima",
    "Target follows head": "El objetivo sigue a la cabeza",
    "Lids follow gaze": "Los párpados siguen la mirada",
    "Iris size": "Tamaño del iris",
    "Neutral": "Neutral",
    "Happy": "Feliz",
    "Laugh": "Risa",
    "Gentle smile": "Sonrisa suave",
    "Sad": "Triste",
    "Crying": "Llorando",
    "Angry": "Enfadada",
    "Surprised": "Sorprendida",
    "Embarrassed": "Avergonzada",
    "Smug": "Presumida",
    "Sleepy": "Somnolienta",
    "Pained": "Dolorida",
    "Brows": "Cejas",
    "Mouth": "Boca",
    "Tears": "Lágrimas",
}

# In the "KKBP" translation context, where Blender's own word means something else.
IN_CONTEXT = {
    "Face": "Cara",
    "Hooks": "Hooks",
    "Hook": "Hook",
}
