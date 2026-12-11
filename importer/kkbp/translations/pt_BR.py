"""Portuguese. English string -> translation; see the package's docstring for what belongs here.

Every entry is unreviewed: none has been checked by a native speaker yet (issue #2).
"""

TRANSLATIONS = {
    # The panel
    "Import Options": "Opções de importação",
    "Pillow is required. Install it with the buttons below.": "O Pillow é necessário. Instale-o pelo painel do KKBP.",
    "Import Export Bundle": "Importar pacote de exportação",
    "No Step or Hook declares an option yet.": "Nenhum passo ou hook declara opções ainda.",
    "No hook scripts loaded": "Nenhum script de hook carregado",
    "no Hooks": "sem hooks",
    "not loaded": "não carregado",
    "Blender's glTF importer isn't available. Enable the \"glTF 2.0 format\" add-on in Preferences.":
        "O importador glTF do Blender não está disponível. Ative o complemento \"glTF 2.0 format\" nas Preferências.",

    # Preferences
    "Run this Hook after each import": "Executar este hook após cada importação",
    "Override linked Characters": "Fazer override de personagens vinculados",
    "When a Character's Collection is linked into a file, by dropping its asset or with File > Link, make it a library override that can be edited, as Library Override > Make > Selected & Content does":
        "Quando a coleção de um personagem é vinculada a um arquivo, ao soltar seu asset ou com Arquivo > Vincular, ela vira um override de biblioteca editável, como faz Library Override > Make > Selected & Content",
    "Hooks folder": "Pasta de hooks",
    "Every .py file in this folder is loaded as a Hook script. There is no default folder":
        "Cada arquivo .py nesta pasta é carregado como script de hook. Não há pasta padrão",
    "User Hooks run after the built-in Hooks, in this order:":
        "Os hooks do usuário são executados depois dos hooks integrados, nesta ordem:",
    "Import Option defaults": "Padrões das opções de importação",
    "Import Option defaults: the built-in ones": "Padrões das opções de importação: os integrados",
    "Move Hook": "Mover hook",
    "Move the selected Hook up or down the running order":
        "Move o hook selecionado para cima ou para baixo na ordem de execução",
    "Forget Hook": "Remover hook da lista",
    "Remove the selected Hook from the list. It comes back, at the end, if it is loaded again":
        "Remove o hook selecionado da lista. Ele volta, no final, se for carregado de novo",
    "Use the built-in defaults": "Usar os padrões integrados",
    "Forget the saved Import Option defaults": "Esquece os padrões salvos das opções de importação",

    # Importing
    "Import manifest.json": "Importar manifest.json",
    "Import a Character from an Export Bundle: choose its manifest.json, or open its folder and import with no file chosen":
        "Importa um personagem de um pacote de exportação: escolha o manifest.json dele, ou abra a pasta dele e importe sem escolher nenhum arquivo",
    "Download Pillow": "Instalar Pillow",
    "Download Pillow {version} from PyPI with Blender's pip and install it into KKBP":
        "Baixa o Pillow {version} do PyPI com o pip do Blender e o instala no KKBP",
    "Online access is turned off in Blender's Preferences. Download Pillow anyway?":
        "O acesso online está desativado nas Preferências do Blender. Baixar o Pillow mesmo assim?",
    "Install Pillow from local file": "Instalar Pillow de um arquivo",
    "Install a Pillow wheel (.whl) you downloaded yourself, for this Blender's Python and platform":
        "Instala um wheel do Pillow (.whl) que você mesmo baixou, para o Python e a plataforma deste Blender",
    "Reload Hooks": "Recarregar hooks",
    "Load the scripts in the hooks folder again": "Carrega de novo os scripts da pasta de hooks",
    "Open KKBP Log": "Abrir log do KKBP",
    "Open the last import's log (kkbp_cache/log/log.txt in the Export Bundle) in your text editor":
        "Abre o log da última importação (kkbp_cache/log/log.txt no pacote de exportação) no seu editor de texto",
    "Save as Defaults": "Salvar como padrões",
    "Use this scene's Import Options as the defaults for new scenes and scripted imports":
        "Usa as opções de importação desta cena como padrões para cenas novas e importações por script",

    # Import Options
    "Delete default scene": "Excluir cena padrão",
    "Deletes the cube, camera and light of Blender's startup file, if the file holds nothing else but imported Characters":
        "Exclui o cubo, a câmera e a luz do arquivo inicial do Blender, se o arquivo não tiver nada além de personagens importados",
    "Which shaders the Character's materials use": "Quais shaders os materiais do personagem usam",
    "Keeps the Eevee shaders": "Mantém os shaders do Eevee",
    "Uses a modified shader setup for Eevee": "Usa uma configuração de shaders modificada para o Eevee",
    "Cycles (toon)": "Cycles (toon)",
    "Toon shaders for Cycles": "Shaders toon para o Cycles",
    "Cycles (classic)": "Cycles (clássico)",
    "The classic shaders for Cycles": "Os shaders clássicos para o Cycles",
    "A very simple material setup": "Uma configuração de material bem simples",
    "Separate clothing": "Separar roupas",
    "Each piece of clothing is its own object, named by its material":
        "Cada peça de roupa é um objeto próprio, com o nome do seu material",
    "Use outlines": "Usar contornos",
    "Gives the body, hair and clothes an outline material for each of their materials":
        "Dá ao corpo, ao cabelo e às roupas um material de contorno para cada um dos seus materiais",
    "Face cards": "Cartões de rosto",
    "Adds 2D eye and mouth cards in front of the face, with the Character's eye textures. Their Collection starts hidden":
        "Adiciona cartões 2D de olhos e boca na frente do rosto, com as texturas dos olhos do personagem. A coleção deles começa oculta",
    "SFW mode": "Modo SFW",
    "Attempts to cover up some NSFW things": "Tenta cobrir algumas coisas NSFW",
    "Import for": "Importar para",
    "Blender (Rigify)": "Blender (Rigify)",
    "What the Character is for: animating in Blender, or another program":
        "Para que serve o personagem: animar no Blender ou outro programa",
    "A Rigify control rig, for animating in Blender": "Um rig de controle Rigify, para animar no Blender",
    "FBX export": "Exportar em FBX",
    "FBX options": "Opções de FBX",
    "The game's skeleton, named and simplified for another program, with an atlas and an FBX exporter on its Collection":
        "O esqueleto do jogo, renomeado e simplificado para outro programa, com um atlas e um exportador FBX na sua coleção",
    "Blender (FK armature)": "Blender (armature FK)",
    "The game's skeleton as a plain armature": "O esqueleto do jogo como uma armature simples",
    "Low poly clothes and hair": "Roupas e cabelo low poly",
    "Sun": "Sol",
    "Gives the character a sun lamp of its own, which lights only this character": "Dá ao personagem uma lâmpada de sol própria, que ilumina apenas este personagem",
    "Adds a copy of each Outfit's clothes and hair with fewer faces and no outline, in a hidden Collection beside the Outfit's, for smoother playback":
        "Adiciona uma cópia das roupas e do cabelo de cada traje com menos faces e sem contorno, numa coleção oculta ao lado da do traje, para uma reprodução mais fluida",
    "No low poly copies": "Sem cópias low poly",
    "Light (50%)": "Leve (50%)",
    "Medium (25%)": "Médio (25%)",
    "Strong (10%)": "Forte (10%)",
    "The copies keep half of the faces": "As cópias mantêm metade das faces",
    "The copies keep a quarter of the faces": "As cópias mantêm um quarto das faces",
    "The copies keep a tenth of the faces": "As cópias mantêm um décimo das faces",
    "Separate eyes": "Separar olhos",
    "Moves the eyes and eyebrows out of Body into their own objects, with their shape keys following Body's, so they can show through the hair with the compositor":
        "Move os olhos e as sobrancelhas de Body para objetos próprios, com as chaves de formato seguindo as de Body, para que possam aparecer através do cabelo com o compositor",

    # The built-in Hooks' names, as the panel lists them
    "Outlines": "Contornos",
    "Low poly": "Low poly",
    "Separate Eyes": "Separar olhos",
    "Separate Clothing": "Separar roupas",
    "Convert shaders": "Converter shaders",

    # Tools
    "Merge Weights": "Mesclar pesos",
    "Gives the selected bones' weights to their parents and deletes the bones":
        "Passa os pesos dos ossos selecionados para os pais deles e exclui esses ossos",
    "Export Prep": "Preparar exportação",
    "Readies a Character imported with the FK armature for another program, in place: bone names, a simpler skeleton, an atlas, and an FBX exporter on its Collection":
        "Prepara no lugar um personagem importado com a armature FK para outro programa: nomes dos ossos, um esqueleto mais simples, um atlas e um exportador FBX na sua coleção",
    "Names and arranges the bones for this program": "Nomeia e organiza os ossos para este programa",
    "Make Atlas": "Criar atlas",
    "Save FBX file": "Salvar arquivo FBX",
    "Saves the Character's FBX with the exporters on its Collection (Export All), then opens the folder it is saved in":
        "Salva o FBX do personagem com os exportadores da sua coleção (Exportar tudo) e depois abre a pasta onde ele foi salvo",
    "Makes an Export-ready Character's materials for export: atlases, or a plain material each. The KK shaders are then gone, so colours can no longer be changed with Edit Material":
        "Prepara os materiais de um personagem pronto para exportar: atlas, ou um material simples para cada um. Os shaders do KK somem, então as cores não podem mais ser mudadas com Editar material",
    "Atlas": "Atlas",
    "Largest atlas": "Maior atlas",
    "An object whose atlas would be wider than this gets several atlases. Nothing is scaled down":
        "Um objeto cujo atlas ficaria mais largo que isto recebe vários atlas. Nada é reduzido",
    "Koikatsu": "Koikatsu",
    "No change": "Sem alteração",
    "Very simple": "Muito simples",
    "Merges the deform details, the face and the tongue into their parents":
        "Mescla os detalhes de deformação, o rosto e a língua com os pais deles",
    "Merges the helper bones only": "Mescla apenas os ossos auxiliares",
    "Keeps every bone": "Mantém todos os ossos",
    "One atlas each for the light, dark and normal textures":
        "Um atlas para cada uma das texturas clara, escura e de normais",
    "Atlas without the eyes": "Atlas sem os olhos",
    "As Atlas, with the eyes keeping their own textures": "Como Atlas, mas os olhos mantêm as próprias texturas",
    "Atlas of every texture": "Atlas de todas as texturas",
    "As Atlas, with the detail, alpha and colour masks too":
        "Como Atlas, também com as máscaras de detalhe, alfa e cor",
    "No atlas": "Sem atlas",
    "Each material gets a plain material with its own light and normal textures. Make Atlas can still make an atlas later":
        "Cada material recebe um material simples com suas próprias texturas de luz e normais. Criar atlas ainda pode criar um atlas depois",
    "Later": "Depois",
    "Keeps the KK shaders, so colours can still be changed; Make Atlas in the Tools panel makes the materials for export":
        "Mantém os shaders do KK, para que as cores ainda possam ser mudadas; Criar atlas, no painel Ferramentas, prepara os materiais para exportar",
    "Body mask": "Máscara do corpo",
    "Shown outfit": "Roupa visível",
    "The body atlas hides the skin under the shown outfit's clothes":
        "O atlas do corpo esconde a pele sob as roupas da roupa visível",
    "The body atlas shows the skin everywhere": "O atlas do corpo mostra a pele em todo lugar",
    "Every outfit": "Todas as roupas",
    "As Shown outfit, and a body atlas for each outfit is saved as a picture beside the FBX, to swap in":
        "Como Roupa visível, e um atlas do corpo para cada roupa é salvo como imagem ao lado do FBX, para trocar",
    "Run Hook": "Executar hook",
    "Runs a Hook, such as Rigify, on a Character imported without it":
        "Executa um hook, como o Rigify, em um personagem importado sem ele",
    "Built in": "Integrado",
    "Bulk Import": "Importação em lote",
    "Imports every Export Bundle in a folder, each in its own Blender in the background, and saves a .blend beside each bundle folder":
        "Importa todos os pacotes de exportação de uma pasta, cada um em seu próprio Blender em segundo plano, e salva um .blend ao lado da pasta de cada pacote",
    "Puts a Koikatsu .fbx animation on the Character's Rigify rig as a new action":
        "Coloca uma animação .fbx do Koikatsu no rig Rigify do personagem como uma nova ação",
    "Lengthen arms": "Alongar braços",
    "Makes the arms 5% longer, which looks closer to the game in some poses":
        "Deixa os braços 5% mais longos, o que fica mais parecido com o jogo em algumas poses",
    "Snap IKs": "Ajustar IKs",
    "Snaps the rig's IK controls to their FK pose and switches the limbs to IK":
        "Ajusta os controles IK do rig à pose FK e muda os membros para IK",

    # Edit Material
    "Saturate": "Saturar",
    "What Edit Material does with the colours: Shown colours for a material that follows the game's shaders, Saturate for one from a modded shader":
        "O que Editar material faz com as cores: Cores exibidas para um material que segue os shaders do jogo, Saturar para um de um shader modificado",
    "Shown colours": "Cores exibidas",
    "Each colour is the colour as it shows, so the eyedropper can pick it":
        "Cada cor é a cor como aparece, para que o conta-gotas possa capturá-la",
    "Each colour is the game's own value, which shows graded and stronger":
        "Cada cor é o valor próprio do jogo, que aparece corrigido e mais forte",
    "Don't saturate": "Não saturar",
    "Edit Material": "Editar material",
    "Swaps the active material for an editable one that rebuilds the game's colouring, so its colours can be changed and saved":
        "Troca o material ativo por um editável que reconstrói a coloração do jogo, para que as cores possam ser alteradas e salvas",
    "Cancel": "Cancelar",
    "Puts the original material back and drops the changes":
        "Coloca o material original de volta e descarta as alterações",
    "Starts the edit again from the Export Bundle": "Recomeça a edição a partir do pacote de exportação",
    "Bakes the edited colours into the original material's light and dark textures":
        "Faz o bake das cores editadas nas texturas clara e escura do material original",
    "Link Hair": "Vincular cabelo",
    "Puts every hair material into edit with the active hair material's settings":
        "Coloca todos os materiais de cabelo em edição com as configurações do material de cabelo ativo",
    # The Face panel (the Rigify Hook's face rig)
    "Face Preset": "Predefinição de rosto",
    "Poses the face as this emotion. Shift-click adds it on top of the face as it is": "Coloca o rosto nesta emoção. Shift+clique a adiciona sobre o rosto atual",
    "Add": "Adicionar",
    "Adds the preset on top of the face as it is": "Adiciona a predefinição sobre o rosto atual",
    "Reset Face": "Redefinir rosto",
    "Puts every face control back and every face slider to 0": "Volta todos os controles do rosto e zera todos os controles deslizantes do rosto",
    "Key Face": "Inserir chave do rosto",
    "Keys every face control and face slider at the current frame": "Insere chaves em todos os controles e controles deslizantes do rosto no quadro atual",
    "Emotions": "Emoções",
    "Eyes": "Olhos",
    "More Expressions": "Mais expressões",
    "Strength": "Intensidade",
    "Shift-click adds on top": "Shift+clique adiciona por cima",
    "Target follows head": "O alvo segue a cabeça",
    "Lids follow gaze": "As pálpebras seguem o olhar",
    "Iris size": "Tamanho da íris",
    "Neutral": "Neutro",
    "Happy": "Feliz",
    "Laugh": "Risada",
    "Gentle smile": "Sorriso suave",
    "Sad": "Triste",
    "Crying": "Chorando",
    "Angry": "Com raiva",
    "Surprised": "Surpreso",
    "Embarrassed": "Envergonhado",
    "Smug": "Convencido",
    "Sleepy": "Sonolento",
    "Pained": "Com dor",
    "Brows": "Sobrancelhas",
    "Mouth": "Boca",
    "Tears": "Lágrimas",
}

# In the "KKBP" translation context, where Blender's own word means something else.
IN_CONTEXT = {
    "Face": "Rosto",
    "Hooks": "Hooks",
    "Hook": "Hook",
}
